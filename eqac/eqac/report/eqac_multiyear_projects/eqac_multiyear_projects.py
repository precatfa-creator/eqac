"""Approved project cost against appropriations and spending across every scheduled year."""

from collections import defaultdict
from decimal import Decimal

import frappe
from frappe import _

from eqac.eqac.report.eqac_budget_position.eqac_budget_position import positions


def execute(filters=None):
	filters = frappe._dict(filters or {})
	frappe.only_for(["EQAC Budget Reviewer", "Accounts Manager"])
	for key in ("company", "fiscal_year", "as_of"):
		if not isinstance(filters.get(key), str) or not filters[key].strip():
			frappe.throw(_("Select a company, fiscal year and cutoff date."))
	if filters.get("project") is not None and not isinstance(filters.project, str):
		frappe.throw(_("Invalid project or funding filter."))
	scope = {"company": filters.company, "docstatus": 1}
	if filters.project:
		scope["project"] = filters.project
	budgets = frappe.get_list(
		"EQAC Project Budget", filters=scope, fields=["name", "project", "total_cost"], limit_page_length=0
	)
	schedules = defaultdict(dict)
	for row in frappe.get_all(
		"EQAC Project Budget Year",
		filters={"parent": ["in", [b.name for b in budgets] or [""]], "parenttype": "EQAC Project Budget"},
		fields=["parent", "fiscal_year", "planned"],
	):
		schedules[row.parent][row.fiscal_year] = row.planned
	years = {y for s in schedules.values() for y in s} | {filters.fiscal_year}
	starts = dict(
		frappe.get_all(
			"Fiscal Year",
			filters={"name": ["in", list(years)]},
			fields=["name", "year_start_date"],
			as_list=1,
		)
	)
	current = starts.get(filters.fiscal_year)
	if not current:
		frappe.throw(_("Select a company, fiscal year and cutoff date."))
	keys = ("revised", "committed", "unpaid", "disbursed")
	every = defaultdict(lambda: defaultdict(Decimal))
	this_year = defaultdict(Decimal)
	for year in years:
		if starts[year] > current:
			continue  # Future years have no appropriation yet.
		for line in positions(dict(filters, fiscal_year=year, funding_source=None))[1]:
			if line["project"]:
				for key in keys:
					every[line["project"]][key] += line[key]
				if year == filters.fiscal_year:
					this_year[line["project"]] += line["revised"]
	# Completion comes through Project permissions; unreadable projects show blank.
	physical = dict(
		frappe.get_list(
			"Project",
			filters={"name": ["in", [b.project for b in budgets] or [""]]},
			fields=["name", "percent_complete"],
			as_list=1,
		)
	)
	data = []
	for budget in budgets:
		used = every[budget.project]
		cost = Decimal(str(budget.total_cost))
		data.append(
			dict(
				project=budget.project,
				project_budget=budget.name,
				currency="LYD",
				total_cost=cost,
				physical=physical.get(budget.project),
				appropriated=used["revised"],
				current_year=this_year[budget.project],
				committed=used["committed"],
				invoiced=used["unpaid"] + used["disbursed"],
				paid=used["disbursed"],
				future=sum(
					(Decimal(str(v)) for y, v in schedules[budget.name].items() if starts[y] > current),
					Decimal(),
				),
				unappropriated=cost - used["revised"],
				financial=float(used["disbursed"] / cost * 100),
			)
		)
	return columns(), data


def columns():
	money = (
		("total_cost", _("Approved Total Cost")),
		("appropriated", _("Appropriated to Date")),
		("current_year", _("Current Year Allocation")),
		("committed", _("Outstanding Commitments")),
		("invoiced", _("Invoiced Amount")),
		("paid", _("Disbursed Amount")),
		("future", _("Future Year Requirements")),
		("unappropriated", _("Unappropriated Project Cost")),
	)
	return [
		dict(
			label=_("Development Project"),
			fieldname="project",
			fieldtype="Link",
			options="Project",
			width=170,
		),
		dict(
			label=_("EQAC Project Budget"),
			fieldname="project_budget",
			fieldtype="Link",
			options="EQAC Project Budget",
			width=150,
		),
		dict(label=_("Currency"), fieldname="currency", fieldtype="Data", hidden=1),
		*(
			dict(label=label, fieldname=key, fieldtype="Currency", options="currency", precision=3, width=150)
			for key, label in money
		),
		dict(label=_("Physical Completion %"), fieldname="physical", fieldtype="Percent", width=120),
		dict(label=_("Financial Completion %"), fieldname="financial", fieldtype="Percent", width=120),
	]
