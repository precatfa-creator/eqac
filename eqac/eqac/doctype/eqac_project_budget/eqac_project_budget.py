import frappe
from frappe import _
from frappe.model.document import Document

from eqac.eqac.doctype.eqac_budget_event.eqac_budget_event import minor
from eqac.public_finance.planning import positive_amount, validate_projects
from eqac.public_finance.projects import annual_usage, check_schedule, lock_project


class EQACProjectBudget(Document):
	"""Legally approved total cost of a development project and its annual ceilings."""

	def validate(self):
		self.submitted_project = None
		validate_projects(self.company, [self])
		self.currency = frappe.db.get_value("Company", self.company, "default_currency")
		if self.currency != "LYD":
			frappe.throw(_("Budget planning currently supports LYD only."))
		if not (self.authority or "").strip() or not (self.legal_reference or "").strip():
			frappe.throw(_("Record the issuing authority and approval reference."))
		total = positive_amount(self.total_cost)
		years = set()
		for row in self.schedule:
			if row.fiscal_year in years:
				frappe.throw(_("Enter each fiscal year once."))
			years.add(row.fiscal_year)
			row.currency = self.currency
		if not years:
			frappe.throw(_("Add at least one annual ceiling."))
		self.total_scheduled = sum(positive_amount(row.planned) for row in self.schedule)
		if self.total_scheduled > total:
			frappe.throw(_("Annual ceilings exceed the approved total project cost."))

	def before_submit(self):
		if self.owner == frappe.session.user:
			frappe.throw(_("A different reviewer must submit this document."), frappe.PermissionError)
		if not frappe.db.exists(
			"File",
			{
				"attached_to_doctype": self.doctype,
				"attached_to_name": self.name,
				"file_url": self.evidence,
				"is_private": 1,
			},
		):
			frappe.throw(_("Attach the private approval document to this project budget."))
		lock_project(self.project)
		# Existing appropriations must already fit the schedule being approved.
		check_schedule(
			{row.fiscal_year: minor(row.planned) for row in self.schedule}, annual_usage(self.project)
		)
		# Database uniqueness keeps one submitted budget per project.
		self.submitted_project = self.project

	def before_cancel(self):
		lock_project(self.project)
		if annual_usage(self.project):
			# ponytail: no cost revision yet; add a variation record with contract variations.
			frappe.throw(
				_("Submitted appropriations use this project budget. Cost revisions are not supported yet.")
			)
		self.submitted_project = None
