"""Opt-in matching of plain LYD purchase order lines to submitted commitments."""

import frappe
from frappe import _
from frappe.utils import getdate

from eqac.eqac.doctype.eqac_budget_event.eqac_budget_event import history, minor, replay


def assert_unassigned(commitment, current_order=None):
	if not frappe.get_meta("Purchase Order Item").has_field("custom_eqac_commitment"):
		return
	item = frappe.qb.DocType("Purchase Order Item")
	query = frappe.qb.from_(item)
	if frappe.db.db_type == "mariadb":
		query = query.force_index("eqac_po_commitment")
	query = query.select(item.parent).where(
		(item.custom_eqac_commitment == commitment) & (item.docstatus == 1)
	)
	if current_order:
		query = query.where(item.parent != current_order)
	if query.for_update().run():
		frappe.throw(_("A submitted purchase order already uses this commitment."))


def check_order(doc, method=None):
	if frappe.conf.get("eqac_native_posting") != 1:
		return
	links = [item.get("custom_eqac_commitment") for item in doc.items]
	if not any(links) and doc.company not in (frappe.conf.get("eqac_purchase_companies") or []):
		return
	if not links or not all(links) or len(set(links)) != len(links):
		frappe.throw(_("Assign a distinct commitment to every order line."))
	if doc.currency != "LYD" or doc.taxes or doc.discount_amount or doc.is_subcontracted:
		frappe.throw(_("Only simple LYD orders without taxes, discounts or subcontracting are supported."))
	if sum(minor(r.base_net_amount) for r in doc.items) != minor(doc.base_grand_total):
		frappe.throw(_("Order lines do not reconcile with the total."))
	events = frappe.get_list(
		"EQAC Budget Event",
		filters={
			"name": ["in", links],
			"company": doc.company,
			"docstatus": 1,
			"event_type": "Commit",
		},
		fields=["name", "code", "event_date", "appropriation"],
		limit_page_length=0,
	)
	if {e.name for e in events} != set(links):
		frappe.throw(_("Select accessible submitted commitments for this company."))
	projects = {item.custom_eqac_commitment: item.project for item in doc.items}
	amounts = dict(zip(links, [minor(r.base_net_amount) for r in doc.items], strict=True))
	# Use the same allocation locks as budget event submissions, in a stable order.
	for name in sorted({e.appropriation for e in events}):
		if frappe.db.get_value("EQAC Appropriation", name, "docstatus", for_update=True) != 1:
			frappe.throw(_("Select a submitted appropriation for this company."))
		authority = frappe.get_doc("EQAC Appropriation", name)
		authority.check_permission("read")
		until = frappe.db.get_value("EQAC Finance Profile", authority.profile, "effective_to")
		approved_projects = {line.code: line.project for line in authority.lines}
		states = {}
		for event in events:
			if event.appropriation != name:
				continue
			if not event.event_date <= getdate(doc.transaction_date) <= until:
				frappe.throw(_("Order date falls outside the commitment period."))
			if approved_projects.get(event.code) and projects[event.name] != approved_projects[event.code]:
				frappe.throw(_("Order project differs from the approved line."))
			if event.code not in states:
				states[event.code] = replay(authority, event.code, history(name, event.code, lock=True))
			if states[event.code].open_amounts.get(event.name) != amounts[event.name]:
				frappe.throw(_("The remaining commitment must match the order line amount."))
			assert_unassigned(event.name, doc.name)
