"""Government contracts: allocations backed by commitments, and cumulative payment certificates."""

from collections import defaultdict

import frappe
from frappe import _

from eqac.eqac.doctype.eqac_budget_event.eqac_budget_event import history, minor, replay


def contract_allocations(filters, lock=False):
	"""Allocation rows of submitted contracts matching `filters` on the contract."""
	row = frappe.qb.DocType("EQAC Contract Allocation")
	parent = frappe.qb.DocType("EQAC Government Contract")
	query = (
		frappe.qb.from_(row)
		.join(parent)
		.on(parent.name == row.parent)
		.select(parent.name.as_("contract"), row.fiscal_year, row.commitment, row.amount)
		.where((row.parenttype == "EQAC Government Contract") & (parent.docstatus == 1))
	)
	for key, value in filters.items():
		query = query.where(parent[key] == value)
	return (query.for_update() if lock else query).run(as_dict=True)


def project_contract_years(project, lock=False):
	usage = defaultdict(int)
	for row in contract_allocations({"project": project}, lock=lock):
		usage[row.fiscal_year] += minor(row.amount)
	return usage


def assert_no_contract(commitment):
	"""A commitment held by a submitted contract cannot be released or reversed."""
	row = frappe.qb.DocType("EQAC Contract Allocation")
	parent = frappe.qb.DocType("EQAC Government Contract")
	held = (
		frappe.qb.from_(row)
		.join(parent)
		.on(parent.name == row.parent)
		.select(parent.name)
		.where((row.commitment == commitment) & (parent.docstatus == 1))
		.for_update()
		.run()
	)
	if held:
		frappe.throw(_("A submitted contract holds this commitment."))


def commitment_flows(commitments, as_of):
	"""Invoiced and paid amounts in minor units drawn from each commitment up to `as_of`."""
	events = frappe.get_all(
		"EQAC Budget Event",
		filters={"name": ["in", list(commitments) or [""]], "docstatus": 1, "event_type": "Commit"},
		fields=["name", "appropriation", "code"],
	)
	flows = {}
	for appropriation, code in {(e.appropriation, e.code) for e in events}:
		doc = frappe.get_doc("EQAC Appropriation", appropriation)
		doc.check_permission("read")
		# Events are never backdated, so a date prefix is a valid history.
		items = [e for e in history(appropriation, code) if e.event_date <= as_of]
		state = replay(doc, code, items)
		live = {
			name: value
			for name, value in state.history.items()
			if name not in state.reversed_names and value[0] != "Reverse"
		}
		for event in events:
			if (event.appropriation, event.code) != (appropriation, code):
				continue
			invoices = {
				n for n, (kind, _a, src) in live.items() if kind == "Recognize Invoice" and src == event.name
			}
			orders = {n for n, (kind, _a, src) in live.items() if kind == "Payment Order" and src in invoices}
			flows[event.name] = (
				sum(live[n][1] for n in invoices),
				sum(a for kind, a, src in live.values() if kind == "Disburse" and src in orders),
			)
	return flows
