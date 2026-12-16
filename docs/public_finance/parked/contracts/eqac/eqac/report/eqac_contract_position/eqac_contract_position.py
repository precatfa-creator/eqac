"""Contract value against commitments, certificates, invoices and payments at a cutoff."""

from collections import defaultdict
from decimal import Decimal

import frappe
from frappe import _
from frappe.utils import getdate

from eqac.public_finance.contracts import commitment_flows


def execute(filters=None):
	filters = frappe._dict(filters or {})
	frappe.only_for(["EQAC Budget Reviewer", "Accounts Manager"])
	for key in ("company", "as_of"):
		if not isinstance(filters.get(key), str) or not filters[key].strip():
			frappe.throw(_("Select a company and cutoff date."))
	date = getdate(filters.as_of)
	scope = {"company": filters.company, "docstatus": 1, "signing_date": ["<=", date]}
	for key in ("project", "supplier"):
		if filters.get(key):
			if not isinstance(filters[key], str):
				frappe.throw(_("Invalid filter."))
			scope[key] = filters[key]
	contracts = frappe.get_list(
		"EQAC Government Contract",
		filters=scope,
		fields=["name", "contract_number", "supplier", "project", "contract_value"],
		order_by="name",
		limit_page_length=0,
	)
	names = [c.name for c in contracts] or [""]
	# Children inherit the permissions of their already filtered parents.
	allocations = frappe.get_all(
		"EQAC Contract Allocation",
		filters={"parent": ["in", names], "parenttype": "EQAC Government Contract"},
		fields=["parent", "commitment", "amount"],
	)
	certificates = frappe.get_list(
		"EQAC Payment Certificate",
		filters={"contract": ["in", names], "docstatus": 1, "certificate_date": ["<=", date]},
		fields=["contract", "cumulative_value", "retention_amount", "retention_released", "net_amount"],
		order_by="sequence asc",
		limit_page_length=0,
	)
	flows = commitment_flows({a.commitment for a in allocations if a.commitment}, date)
	money = defaultdict(lambda: defaultdict(Decimal))
	for row in allocations:
		bucket = money[row.parent]
		bucket["committed" if row.commitment else "future"] += Decimal(str(row.amount))
		invoiced, paid = flows.get(row.commitment, (0, 0))
		bucket["invoiced"] += Decimal(invoiced) / 1000
		bucket["paid"] += Decimal(paid) / 1000
	for row in certificates:
		bucket = money[row.contract]
		bucket["certified"] = Decimal(str(row.cumulative_value))
		bucket["retention"] += Decimal(str(row.retention_amount)) - Decimal(str(row.retention_released))
		bucket["net"] += Decimal(str(row.net_amount))
	data = []
	for contract in contracts:
		bucket = money[contract.name]
		value = Decimal(str(contract.contract_value))
		data.append(
			dict(
				contract=contract.name,
				contract_number=contract.contract_number,
				supplier=contract.supplier,
				project=contract.project,
				currency="LYD",
				contract_value=value,
				remaining=value - bucket["certified"],
				**{
					key: bucket[key]
					for key in ("committed", "future", "certified", "retention", "net", "invoiced", "paid")
				},
			)
		)
	return columns(), data


def columns():
	money = (
		("contract_value", _("Contract Value")),
		("committed", _("Committed Allocations")),
		("future", _("Future Year Obligations")),
		("certified", _("Certified Work to Date")),
		("retention", _("Retention Held")),
		("net", _("Net Certified")),
		("invoiced", _("Invoiced Amount")),
		("paid", _("Disbursed Amount")),
		("remaining", _("Uncertified Contract Value")),
	)
	return [
		dict(
			label=_("EQAC Government Contract"),
			fieldname="contract",
			fieldtype="Link",
			options="EQAC Government Contract",
			width=140,
		),
		dict(label=_("Contract Number"), fieldname="contract_number", fieldtype="Data", width=130),
		dict(label=_("Contractor"), fieldname="supplier", fieldtype="Link", options="Supplier", width=160),
		dict(
			label=_("Development Project"),
			fieldname="project",
			fieldtype="Link",
			options="Project",
			width=150,
		),
		dict(label=_("Currency"), fieldname="currency", fieldtype="Data", hidden=1),
		*(
			dict(label=label, fieldname=key, fieldtype="Currency", options="currency", precision=3, width=150)
			for key, label in money
		),
	]
