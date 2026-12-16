import hashlib
from decimal import Decimal

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate

from eqac.public_finance.planning import positive_amount

INSTRUMENTS = {
	"Tender Guarantee": "Bank Guarantee",
	"Performance Guarantee": "Bank Guarantee",
	"Other Bank Guarantee": "Bank Guarantee",
	"Employee Advance": "Employee Advance",
	"Supplier Advance": "Payment Entry",
}


class EQACTreasuryRecord(Document):
	def validate(self):
		self.source_key = None
		if self.reference_type != INSTRUMENTS.get(self.instrument) or not self.reference_type:
			frappe.throw(_("Choose the matching treasury source type."))
		if not (self.legal_reference or "").strip() or not self.review_date:
			frappe.throw(_("A review deadline and source reference are required."))
		self.currency = frappe.db.get_value("Company", self.company, "default_currency")
		if self.currency != "LYD":
			frappe.throw(_("Treasury records currently support LYD only."))
		source = frappe.get_doc(self.reference_type, self.reference_name)
		source.check_permission("read")
		if source.docstatus != 1:
			frappe.throw(_("The treasury source must be submitted."))
		if self.reference_type == "Bank Guarantee":
			# ERPNext Bank Guarantee has no Company field. Require an explicit company ledger.
			if not source.account or not frappe.db.exists(
				"Account",
				{
					"name": source.account,
					"company": self.company,
					"is_group": 0,
					"account_currency": self.currency,
				},
			):
				frappe.throw(_("The guarantee must identify an LYD account belonging to this company."))
			if not source.end_date or not source.start_date <= getdate(self.review_date) <= source.end_date:
				frappe.throw(_("Schedule review within the guarantee validity period."))
			self.amount = positive_amount(source.amount)
		else:
			if self.company != source.company or getdate(self.review_date) < source.posting_date:
				frappe.throw(_("Check the advance company and review deadline."))
			if self.reference_type == "Employee Advance":
				if source.currency != self.currency:
					frappe.throw(_("Treasury records currently support LYD only."))
				self.amount = positive_amount(source.advance_amount)
			else:
				if (
					source.payment_type != "Pay"
					or source.party_type != "Supplier"
					or source.paid_from_account_currency != self.currency
					or source.paid_to_account_currency != self.currency
					or Decimal(str(source.unallocated_amount)) != positive_amount(source.paid_amount)
					or source.references
					or source.deductions
					or source.taxes
				):
					frappe.throw(_("Select a fully unallocated LYD supplier advance."))
				self.amount = positive_amount(source.paid_amount)

	def before_submit(self):
		if self.owner == frappe.session.user:
			frappe.throw(_("A different reviewer must submit this document."), frappe.PermissionError)
		if frappe.db.get_value(self.reference_type, self.reference_name, "docstatus", for_update=True) != 1:
			frappe.throw(_("The treasury source must be submitted."))
		self.source_key = hashlib.sha256(
			f"{self.reference_type}:{self.reference_name}".casefold().encode()
		).hexdigest()

	def before_cancel(self):
		self.source_key = None
