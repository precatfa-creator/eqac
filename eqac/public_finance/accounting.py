"""Server-derived entries for linked native vouchers in the same DB transaction."""

import frappe
from frappe import _

from eqac.eqac.doctype.eqac_budget_event.eqac_budget_event import _POSTING_TOKEN, minor

EVENT = "EQAC Budget Event"


def _post(voucher, row, kind, source, amount):
	event = frappe.get_doc(
		{
			"doctype": EVENT,
			"event_type": kind,
			"source_event": source.name,
			"appropriation": source.appropriation,
			"code": source.code,
			"amount": amount,
			"event_date": voucher.posting_date,
			"company": voucher.company,
			"reference": f"{voucher.doctype}:{voucher.name}:{row}:{kind}",
			"reason": kind,
			"voucher_type": voucher.doctype,
			"voucher_name": voucher.name,
			"voucher_row": row,
		}
	)
	# The authenticated native voucher lifecycle supplies all values. Callers cannot
	# submit these event types directly, even if they have the budget reviewer role.
	event.flags.posting_token = _POSTING_TOKEN
	event.insert(ignore_permissions=True)
	event.submit()


def recognize_invoice(doc, method=None):
	if frappe.conf.get("eqac_native_posting") != 1:
		return
	required = doc.company in (frappe.conf.get("eqac_purchase_companies") or [])
	details = [row.po_detail for row in doc.items if row.po_detail]
	links = {}
	if details and frappe.get_meta("Purchase Order Item").has_field("custom_eqac_commitment"):
		links = {
			row.name: row
			for row in frappe.get_all(
				"Purchase Order Item",
				filters={"name": ["in", details], "docstatus": 1, "custom_eqac_commitment": ["is", "set"]},
				fields=["name", "parent", "custom_eqac_commitment", "item_code", "project"],
			)
		}
	if not links and not required:
		return
	if (
		len(links) != len(doc.items)
		or doc.currency != "LYD"
		or doc.taxes
		or doc.discount_amount
		or doc.is_return
		or doc.is_paid
		or doc.advances
		or doc.write_off_amount
		or doc.update_stock
		or minor(doc.base_grand_total) != sum(minor(row.base_net_amount) for row in doc.items)
	):
		frappe.throw(_("Only simple unpaid LYD invoices with linked order lines are supported."))
	sources = {
		row.name: row
		for row in frappe.get_all(
			EVENT,
			filters={
				"name": ["in", [v.custom_eqac_commitment for v in links.values()]],
				"company": doc.company,
				"docstatus": 1,
				"event_type": "Commit",
			},
			fields=["name", "appropriation", "code"],
		)
	}
	authorities = {
		row.name: row
		for row in frappe.get_all(
			"EQAC Appropriation",
			filters={
				"name": ["in", list({source.appropriation for source in sources.values()})],
				"company": doc.company,
				"docstatus": 1,
			},
			fields=["name", "profile", "department"],
		)
	}
	profiles = list({row.profile for row in authorities.values()})
	defaults = {
		(r.parent, r.code): r.account
		for r in frappe.get_all(
			"EQAC Budget Classification Line",
			filters={"parent": ["in", profiles], "parenttype": "EQAC Finance Profile", "is_group": 0},
			fields=["parent", "code", "account"],
		)
	}
	overrides = {
		(r.parent, r.code, r.department): r.account
		for r in frappe.get_all(
			"EQAC Department Mapping",
			filters={"parent": ["in", profiles], "parenttype": "EQAC Finance Profile"},
			fields=["parent", "code", "department", "account"],
		)
	}
	entries = []
	for row in doc.items:
		link = links.get(row.po_detail)
		if not link or row.purchase_order != link.parent or row.item_code != link.item_code:
			frappe.throw(_("Invoice line does not match the purchase order."))
		if (row.project or "") != (link.project or ""):
			frappe.throw(_("Invoice project differs from the purchase order."))
		source = sources.get(link.custom_eqac_commitment)
		if not source:
			frappe.throw(_("Missing submitted commitment."))
		authority = authorities.get(source.appropriation)
		if not authority:
			frappe.throw(_("Select a submitted appropriation for this company."))
		expected = overrides.get(
			(authority.profile, source.code, authority.department),
			defaults.get((authority.profile, source.code)),
		)
		if not expected or row.expense_account != expected:
			frappe.throw(_("Invoice expense account differs from the approved budget mapping."))
		entries.append((source.appropriation, row.name, source, row.base_net_amount))
	for _allocation, row_name, source, amount in sorted(entries):
		_post(doc, row_name, "Recognize Invoice", source, amount)


def reverse_voucher(doc, method=None):
	if frappe.conf.get("eqac_native_posting") != 1:
		return
	rows = frappe.get_all(
		EVENT,
		filters={
			"voucher_type": doc.doctype,
			"voucher_name": doc.name,
			"company": doc.company,
			"docstatus": 1,
			"event_type": ["in", ["Recognize Invoice", "Disburse"]],
		},
		fields=["name", "code", "amount", "appropriation", "voucher_row"],
		order_by="appropriation, sequence desc",
	)
	for row in rows:
		_post(doc, row.voucher_row, "Reverse", row, row.amount)


def post_payment(doc, method=None):
	if frappe.conf.get("eqac_native_posting") != 1:
		return
	invoices = {row.reference_name for row in doc.references if row.reference_doctype == "Purchase Invoice"}
	orders = {row.get("custom_eqac_order") for row in doc.references if row.get("custom_eqac_order")}
	controlled = doc.company in (frappe.conf.get("eqac_purchase_companies") or [])
	if not orders and not (controlled and doc.party_type == "Supplier"):
		if not invoices or not frappe.db.exists(
			EVENT,
			{
				"voucher_type": "Purchase Invoice",
				"voucher_name": ["in", list(invoices)],
				"event_type": "Recognize Invoice",
				"docstatus": 1,
			},
		):
			return
	if (
		not orders
		or doc.payment_type != "Pay"
		or doc.party_type != "Supplier"
		or doc.paid_from_account_currency != "LYD"
		or doc.paid_to_account_currency != "LYD"
		or doc.deductions
		or doc.taxes
		or doc.unallocated_amount
		or minor(doc.paid_amount) != sum(minor(row.allocated_amount) for row in doc.references)
	):
		frappe.throw(_("Provide approved payment orders for fully allocated LYD supplier payments."))
	approved = {
		row.name: row
		for row in frappe.get_all(
			EVENT,
			filters={
				"name": ["in", list(orders)],
				"docstatus": 1,
				"event_type": "Payment Order",
				"company": doc.company,
			},
			fields=["name", "appropriation", "code", "source_event", "owner", "posted_by"],
		)
	}
	recognitions = {
		row.name: row.voucher_name
		for row in frappe.get_all(
			EVENT,
			filters={
				"voucher_type": "Purchase Invoice",
				"voucher_name": ["in", list(invoices)],
				"company": doc.company,
				"docstatus": 1,
				"event_type": "Recognize Invoice",
			},
			fields=["name", "voucher_name"],
		)
	}
	entries = []
	for row in doc.references:
		order = approved.get(row.get("custom_eqac_order"))
		if (
			not order
			or row.reference_doctype != "Purchase Invoice"
			or recognitions.get(order.source_event) != row.reference_name
		):
			frappe.throw(_("The payment order must match the supplier invoice."))
		if frappe.session.user in (order.owner, order.posted_by):
			frappe.throw(
				_("The payment executor must be independent of the order creator and reviewer."),
				frappe.PermissionError,
			)
		entries.append((order.appropriation, row.name, order, row.allocated_amount))
	for _allocation, row_name, order, amount in sorted(entries):
		_post(doc, row_name, "Disburse", order, amount)


def protect_allocations(doc, method=None):
	"""Disallow allocation-changing Desk edits until controlled reposting exists."""
	if frappe.conf.get("eqac_native_posting") != 1:
		return
	if not frappe.db.exists(EVENT, {"voucher_type": doc.doctype, "voucher_name": doc.name, "docstatus": 1}):
		return
	previous = doc.get_doc_before_save()
	if doc.doctype == "Payment Entry":
		table = "references"
		keys = ("name", "reference_doctype", "reference_name", "allocated_amount", "custom_eqac_order")
	else:
		table = "items"
		keys = ("name", "expense_account", "base_net_amount", "po_detail", "cost_center", "project")

	def allocations(record):
		return [tuple(row.get(key) for key in keys) for row in record.get(table)]

	if not previous or allocations(previous) != allocations(doc):
		frappe.throw(_("Cancel and amend the voucher to change budget allocations."))
