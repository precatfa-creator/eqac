"""Planning documents are records of review, never direct GL posting instructions."""

from decimal import Decimal, InvalidOperation

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate


def positive_amount(value):
	try:
		amount = Decimal(str(value))
	except InvalidOperation:
		amount = Decimal(0)
	if not amount.is_finite() or not 0 < amount < 10**12 or amount != amount.quantize(Decimal("0.001")):
		frappe.throw(_("Enter a positive amount below one trillion with up to three decimal places."))
	return amount


class PlanningDocument(Document):
	def validate_scope(self):
		profile = frappe.get_doc("EQAC Finance Profile", self.profile)
		profile.check_permission("read")
		date = getdate(self.effective_date) if self.effective_date else None
		if (
			profile.docstatus != 1
			or profile.company != self.company
			or profile.fiscal_year != self.fiscal_year
			or not date
			or not profile.effective_from <= date <= profile.effective_to
		):
			frappe.throw(_("Select a submitted profile covering the company, year and date."))
		dept = frappe.db.get_value(
			"Department", self.department, ["company", "disabled", "is_group"], as_dict=True
		)
		if not dept or dept.company != self.company or dept.disabled or dept.is_group:
			frappe.throw(_("Choose active non-group departments belonging to the profile company."))
		self.currency = frappe.db.get_value("Company", self.company, "default_currency")
		if self.currency != "LYD":
			frappe.throw(_("Budget planning currently supports LYD only."))
		leaves = {row.code for row in profile.classifications if not row.is_group}
		seen = set()
		for row in self.lines:
			row.code = (row.code or "").strip()
			if row.code not in leaves or row.code in seen:
				frappe.throw(_("Use a distinct leaf classification on each budget line."))
			row.currency = self.currency
			seen.add(row.code)
		if not seen:
			frappe.throw(_("Add at least one budget line."))

	def before_submit(self):
		if self.owner == frappe.session.user:
			frappe.throw(_("A different reviewer must submit this document."), frappe.PermissionError)
		# Check the current row after waiting for a concurrent cancellation.
		if frappe.db.get_value("EQAC Finance Profile", self.profile, "docstatus", for_update=True) != 1:
			frappe.throw(_("The finance profile is no longer submitted."))


def validate_projects(company, lines):
	projects = {row.project for row in lines if row.project}
	if not projects:
		return
	valid = frappe.get_list(
		"Project",
		filters={"name": ["in", list(projects)], "company": company, "status": "Open", "is_active": "Yes"},
		pluck="name",
		limit_page_length=0,
	)
	if projects != set(valid):
		frappe.throw(_("Select an active project belonging to this entity."))
