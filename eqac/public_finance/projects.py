"""Multi-year project authority: annual appropriations may not outrun the approved schedule."""

from collections import defaultdict

import frappe
from frappe import _

from eqac.eqac.doctype.eqac_budget_event.eqac_budget_event import history, minor, replay


def annual_usage(project):
	"""Revised project appropriation per fiscal year in minor units, read with locks.

	Original plus net supplementary. Transfers keep the project inside one appropriation,
	so they cannot move authority between years.
	"""
	line = frappe.qb.DocType("EQAC Appropriation Line")
	parent = frappe.qb.DocType("EQAC Appropriation")
	rows = (
		frappe.qb.from_(line)
		.join(parent)
		.on(parent.name == line.parent)
		.select(parent.name, parent.fiscal_year)
		.where(
			(line.project == project)
			& (line.parenttype == "EQAC Appropriation")
			& (line.parentfield == "lines")
			& (parent.docstatus == 1)
		)
		.distinct()
		.for_update()
		.run(as_dict=True)
	)
	usage = defaultdict(int)
	# ponytail: replays each project line in full; add a cached projection if projects reach hundreds of lines.
	for row in rows:
		doc = frappe.get_doc("EQAC Appropriation", row.name)
		for item in doc.lines:
			if item.project == project:
				balance = replay(doc, item.code, history(doc.name, item.code, lock=True)).balance
				usage[row.fiscal_year] += balance.original + balance.supplementary
	return usage


def check_schedule(schedule, usage):
	for year, amount in usage.items():
		if amount > schedule.get(year, 0):
			frappe.throw(
				_(
					"Annual project appropriations for {0} would exceed the approved multi-year schedule."
				).format(year)
			)


def project_schedule(project):
	"""Annual ceilings of the submitted project budget in minor units, or None."""
	budget = frappe.db.get_value("EQAC Project Budget", {"project": project, "docstatus": 1}, "name")
	if budget:
		return {
			row.fiscal_year: minor(row.planned)
			for row in frappe.get_doc("EQAC Project Budget", budget).schedule
		}


def lock_project(project):
	# Every path that changes project authority takes this row lock before reading usage.
	# ponytail: event paths lock the appropriation first, so a budget submit racing a
	# supplementary can deadlock; InnoDB aborts one side and nothing is written.
	frappe.db.get_value("Project", project, "name", for_update=True)


def check_project_authority(project, fiscal_year, extra):
	"""Raise when adding `extra` minor units in `fiscal_year` exceeds a submitted project budget."""
	lock_project(project)
	schedule = project_schedule(project)
	if schedule is None:
		return
	usage = annual_usage(project)
	usage[fiscal_year] += extra
	check_schedule(schedule, usage)
