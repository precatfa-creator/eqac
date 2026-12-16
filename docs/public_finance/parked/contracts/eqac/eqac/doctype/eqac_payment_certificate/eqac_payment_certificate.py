from decimal import ROUND_HALF_UP, Decimal

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate

from eqac.eqac.doctype.eqac_government_contract.eqac_government_contract import year_starts

THOUSANDTH = Decimal("0.001")


def money(value):
	return Decimal(str(value or 0)).quantize(THOUSANDTH)


class EQACPaymentCertificate(Document):
	"""Cumulative measured work for one contract. It approves no accounting entry."""

	def validate(self):
		self.submitted_key = None
		contract = frappe.get_doc("EQAC Government Contract", self.contract)
		contract.check_permission("read")
		if contract.docstatus != 1:
			frappe.throw(_("Select a submitted contract."))
		for key in ("company", "supplier", "project", "currency"):
			self.set(key, contract.get(key))
		self.compute(contract)

	def compute(self, contract, lock=False):
		prior = frappe.db.get_values(
			self.doctype,
			{"contract": contract.name, "docstatus": 1, "name": ["!=", self.name or ""]},
			["sequence", "certificate_date", "cumulative_value", "retention_amount", "is_final"],
			order_by="sequence asc",
			as_dict=True,
			for_update=lock,
		)
		last = prior[-1] if prior else None
		if last and last.is_final:
			frappe.throw(_("A final certificate has closed this contract."))
		date = getdate(self.certificate_date)
		if date < getdate(contract.signing_date) or (last and date < last.certificate_date):
			frappe.throw(_("Certificate dates must follow the contract and the previous certificate."))
		self.sequence = (last.sequence if last else 0) + 1
		previous = money(last.cumulative_value) if last else Decimal(0)
		cumulative = Decimal(str(self.cumulative_value or 0))
		if cumulative != cumulative.quantize(THOUSANDTH) or cumulative > money(contract.contract_value):
			frappe.throw(_("The cumulative value cannot exceed the contract value."))
		gross = cumulative - previous
		if gross < 0 or (gross == 0 and not self.is_final):
			frappe.throw(_("The cumulative value must exceed the previous certificate."))
		starts = year_starts({row.fiscal_year for row in contract.allocations})
		funded = sum(
			(money(r.amount) for r in contract.allocations if r.commitment and starts[r.fiscal_year] <= date),
			Decimal(0),
		)
		if cumulative > funded:
			frappe.throw(_("Certified work exceeds the funding committed to date."))
		rate = Decimal(str(contract.retention_rate or 0))
		retention = (gross * rate / 100).quantize(THOUSANDTH, ROUND_HALF_UP)
		held = sum((money(r.retention_amount) for r in prior), Decimal(0))
		self.previous_cumulative = previous
		self.gross_amount = gross
		self.retention_rate = rate
		self.retention_amount = retention
		self.retention_released = held + retention if self.is_final else 0
		self.net_amount = gross - retention + Decimal(str(self.retention_released))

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
			frappe.throw(_("Attach the private measurement document to this certificate."))
		# The contract row serializes certificates; recompute from the locked history.
		if frappe.db.get_value("EQAC Government Contract", self.contract, "docstatus", for_update=True) != 1:
			frappe.throw(_("Select a submitted contract."))
		self.compute(frappe.get_doc("EQAC Government Contract", self.contract), lock=True)
		self.submitted_key = f"{self.contract}:{self.sequence}"

	def before_cancel(self):
		frappe.db.get_value("EQAC Government Contract", self.contract, "name", for_update=True)
		if frappe.db.exists(
			self.doctype, {"contract": self.contract, "docstatus": 1, "sequence": [">", self.sequence]}
		):
			frappe.throw(_("Cancel the latest certificate first."))
		self.submitted_key = None
