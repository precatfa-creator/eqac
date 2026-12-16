import hashlib
import json
from decimal import Decimal

import frappe
from frappe import _
from frappe.model.document import Document

from eqac.public_finance.planning import positive_amount


class EQACRevenueReceipt(Document):
	def validate(self):
		self.payment_key = self.number_key = None
		self.receipt_number = (self.receipt_number or "").strip()
		if not self.receipt_number or not (self.location or "").strip():
			frappe.throw(_("Enter the receipt number and collection location."))
		assessment = frappe.get_doc("EQAC Revenue Assessment", self.assessment)
		assessment.check_permission("read")
		payment = frappe.get_doc("Payment Entry", self.payment_entry)
		payment.check_permission("read")
		if (
			assessment.docstatus != 1
			or payment.docstatus != 1
			or payment.payment_type != "Receive"
			or payment.party_type != "Customer"
			or payment.party != self.customer
			or payment.company != self.company
			or assessment.company != self.company
			or assessment.customer != self.customer
			or assessment.fiscal_year != self.fiscal_year
			or payment.paid_to_account_currency != "LYD"
			or payment.paid_from_account_currency != "LYD"
			or payment.deductions
			or payment.taxes
			or payment.paid_amount != payment.received_amount
			or payment.posting_date < assessment.assessment_date
			or payment.posting_date > frappe.db.get_value("Fiscal Year", self.fiscal_year, "year_end_date")
		):
			frappe.throw(_("The receipt must match the assessment and a submitted LYD customer payment."))
		self.collected = positive_amount(payment.received_amount)
		self.collected_on = payment.posting_date
		self.currency = "LYD"
		self.officer = self.owner

	def before_submit(self):
		if self.owner == frappe.session.user:
			frappe.throw(_("A different reviewer must submit this document."), frappe.PermissionError)
		assessment = frappe.db.get_value(
			"EQAC Revenue Assessment",
			self.assessment,
			["docstatus", "assessed"],
			as_dict=True,
			for_update=True,
		)
		if (
			assessment.docstatus != 1
			or frappe.db.get_value("Payment Entry", self.payment_entry, "docstatus", for_update=True) != 1
		):
			frappe.throw(_("Check the submitted assessment and payment."))
		table = frappe.qb.DocType(self.doctype)
		query = frappe.qb.from_(table)
		if frappe.db.db_type == "mariadb":
			query = query.force_index("eqac_receipt_scope")
		receipts = (
			query.select(table.collected, table.payment_entry)
			.where((table.assessment == self.assessment) & (table.docstatus == 1))
			.for_update()
			.run(as_dict=True)
		)
		if any(row.payment_entry == self.payment_entry for row in receipts):
			frappe.throw(_("Payment already recorded on a receipt."))
		total = sum(Decimal(str(row.collected)) for row in receipts)
		if total + positive_amount(self.collected) > positive_amount(assessment.assessed):
			frappe.throw(_("Collection exceeds the remaining assessment."))
		self.payment_key = self.payment_entry
		parts = [self.company, self.fiscal_year, self.receipt_number.casefold()]
		self.number_key = hashlib.sha256(json.dumps(parts).encode()).hexdigest()

	def before_cancel(self):
		# Retain the used receipt number permanently, even after cancellation.
		self.payment_key = None


def on_doctype_update():
	frappe.db.add_index("EQAC Revenue Receipt", ["assessment", "docstatus"], "eqac_receipt_scope")
