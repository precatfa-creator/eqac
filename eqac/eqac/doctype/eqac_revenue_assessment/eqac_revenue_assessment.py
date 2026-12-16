import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate

from eqac.public_finance.planning import positive_amount


class EQACRevenueAssessment(Document):
	def validate(self):
		year = frappe.get_doc("Fiscal Year", self.fiscal_year)
		if (
			year.disabled
			or (year.companies and self.company not in {r.company for r in year.companies})
			or not self.assessment_date
			or not self.due_date
			or not year.year_start_date <= getdate(self.assessment_date) <= year.year_end_date
			or getdate(self.due_date) < getdate(self.assessment_date)
		):
			frappe.throw(_("Check the assessment year and due date."))
		self.currency = frappe.db.get_value("Company", self.company, "default_currency")
		if self.currency != "LYD" or not frappe.db.exists(
			"Account",
			{
				"name": self.income_account,
				"company": self.company,
				"is_group": 0,
				"disabled": 0,
				"root_type": "Income",
				"account_currency": "LYD",
			},
		):
			frappe.throw(_("Choose an active LYD income account for this company."))
		if not (self.revenue_code or "").strip() or not (self.legal_reference or "").strip():
			frappe.throw(_("Enter the revenue code and assessment basis."))
		positive_amount(self.assessed)

	def before_submit(self):
		if self.owner == frappe.session.user:
			frappe.throw(_("A different reviewer must submit this document."), frappe.PermissionError)
