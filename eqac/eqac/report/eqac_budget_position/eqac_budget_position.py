"""Current approved allocations and their posted usage through a cutoff date."""

from collections import defaultdict
from decimal import Decimal

import frappe
from frappe import _
from frappe.utils import getdate

from eqac.eqac.doctype.eqac_budget_event.eqac_budget_event import projections, replay


def execute(filters=None):
	return positions(filters)


def positions(filters, *, with_profile=False):
	filters = frappe._dict(filters or {})
	frappe.only_for(["EQAC Budget Reviewer", "Accounts Manager"])
	for key in ("company", "fiscal_year", "as_of"):
		if not isinstance(filters.get(key), str) or not filters[key].strip():
			frappe.throw(_("Select a company, fiscal year and cutoff date."))
	for key in ("project", "funding_source"):
		if filters.get(key) is not None and not isinstance(filters.get(key), str):
			frappe.throw(_("Invalid project or funding filter."))
		filters[key] = (filters.get(key) or "").strip()
	date = getdate(filters.as_of)
	scope = {
		"company": filters.company,
		"fiscal_year": filters.fiscal_year,
		"docstatus": 1,
		"effective_date": ["<=", date],
	}
	if filters.department:
		if not isinstance(filters.department, str):
			frappe.throw(_("Invalid department."))
		scope["department"] = filters.department
	columns = [
		dict(
			label=_("EQAC Appropriation"),
			fieldname="appropriation",
			fieldtype="Link",
			options="EQAC Appropriation",
			width=170,
		),
		dict(
			label=_("Department"), fieldname="department", fieldtype="Link", options="Department", width=170
		),
		dict(label=_("Classification Code"), fieldname="code", fieldtype="Data", width=130),
		dict(label=_("Currency"), fieldname="currency", fieldtype="Data", hidden=1),
	]
	for key, label in (
		("original", _("Approved Amount")),
		("supplementary", _("Supplementary Appropriation")),
		("transfers_in", _("Transfer In")),
		("transfers_out", _("Transfer Out")),
		("revised", _("Revised Appropriation")),
		("authorized", _("Authorized Amount")),
		("released", _("Notified Funding")),
		("reserved", _("Open Reservations")),
		("committed", _("Outstanding Commitments")),
		("ordered", _("Open Payment Orders")),
		("unpaid", _("Recognized Unpaid")),
		("disbursed", _("Disbursed Amount")),
		("available", _("Available Appropriation")),
	):
		columns.append(
			dict(label=label, fieldname=key, fieldtype="Currency", options="currency", precision=3, width=160)
		)

	columns.extend(
		[
			dict(
				label=_("Development Project"),
				fieldname="project",
				fieldtype="Link",
				options="Project",
				width=160,
			),
			dict(label=_("Funding Source"), fieldname="funding_source", fieldtype="Data", width=180),
		]
	)
	data = []
	docs = frappe.get_list(
		"EQAC Appropriation",
		filters=scope,
		fields=["name", "department", "currency", "profile"],
		order_by="name",
		limit_page_length=0,
	)
	for start in range(0, len(docs), 200):
		batch = {doc.name: doc for doc in docs[start : start + 200]}
		# Children inherit the permissions of their already filtered parents.
		lines = frappe.get_all(
			"EQAC Appropriation Line",
			filters={
				"parent": ["in", list(batch)],
				"parenttype": "EQAC Appropriation",
				"parentfield": "lines",
			},
			fields=["parent", "code", "approved", "project", "funding_source"],
			order_by="parent, idx",
		)
		event_filter = {"appropriation": ["in", list(batch)], "docstatus": 1, "event_date": ["<=", date]}
		events = frappe.get_list(
			"EQAC Budget Event",
			filters=event_filter,
			fields=[
				"name",
				"appropriation",
				"code",
				"sequence",
				"amount",
				"source_event",
				"event_type",
				"target_code",
				"target_sequence",
			],
			order_by="sequence",
			limit_page_length=0,
		)
		if len(events) != frappe.db.count("EQAC Budget Event", event_filter):
			frappe.throw(_("Incomplete access to budget events."), frappe.PermissionError)
		grouped = defaultdict(list)
		for event in events:
			for item in projections(event):
				grouped[item.appropriation, item.code].append(item)
		for items in grouped.values():
			items.sort(key=lambda item: item.sequence)
		for line in lines:
			doc = batch[line.parent]
			doc.lines = [line]
			movements = grouped.pop((line.parent, line.code), [])
			if filters.project and filters.project != line.project:
				continue
			if filters.funding_source and filters.funding_source != line.funding_source:
				continue
			state = replay(doc, line.code, movements)
			row = dict(
				appropriation=doc.name,
				department=doc.department,
				code=line.code,
				currency=doc.currency,
				project=line.project,
				funding_source=line.funding_source,
			)
			for key in (
				"original",
				"supplementary",
				"transfers_in",
				"transfers_out",
				"revised",
				"authorized",
				"released",
				"reserved",
				"committed",
				"ordered",
				"unpaid",
				"disbursed",
				"available",
			):
				row[key] = Decimal(getattr(state.balance, key)) / 1000
			if with_profile:
				row["profile"] = doc.profile
			data.append(row)
		if grouped:
			frappe.throw(_("Inconsistent budget history. Review the allocation."))
	return columns, data
