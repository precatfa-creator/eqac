import hashlib
import json
from decimal import Decimal

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate

from eqac.eqac.doctype.eqac_budget_event.eqac_budget_event import history, minor, replay
from eqac.public_finance.contracts import project_contract_years
from eqac.public_finance.planning import positive_amount, validate_projects
from eqac.public_finance.projects import check_schedule, lock_project, project_schedule


def year_starts(years):
	return dict(
		frappe.get_all(
			"Fiscal Year",
			filters={"name": ["in", list(years) or [""]]},
			fields=["name", "year_start_date"],
			as_list=1,
		)
	)


class EQACGovernmentContract(Document):
	"""Contract register entry. Current-year allocations must be backed by full commitments."""

	def validate(self):
		self.submitted_key = None
		for key in ("contract_number", "title", "authority", "legal_reference"):
			self.set(key, (self.get(key) or "").strip())
			if not self.get(key):
				frappe.throw(_("Record the contract number, subject, authority and approval reference."))
		self.currency = frappe.db.get_value("Company", self.company, "default_currency")
		if self.currency != "LYD":
			frappe.throw(_("Budget planning currently supports LYD only."))
		if frappe.db.get_value("Supplier", self.supplier, "disabled") != 0:
			frappe.throw(_("Select an active contractor."))
		if not self.signing_date or not self.end_date or getdate(self.end_date) < getdate(self.signing_date):
			frappe.throw(_("The planned completion date must follow the signing date."))
		if not 0 <= Decimal(str(self.retention_rate or 0)) <= 100:
			frappe.throw(_("The retention rate must be between 0 and 100."))
		if self.project:
			validate_projects(self.company, [self])
		value = positive_amount(self.contract_value)
		starts = year_starts({row.fiscal_year for row in self.allocations})
		seen = set()
		for row in self.allocations:
			row.currency = self.currency
			positive_amount(row.amount)
			if row.fiscal_year not in starts:
				frappe.throw(_("Select a valid fiscal year."))
			if row.commitment:
				if row.commitment in seen:
					frappe.throw(_("Use each commitment once."))
				seen.add(row.commitment)
				self.check_commitment(row)
			elif starts[row.fiscal_year] <= getdate(self.signing_date):
				frappe.throw(_("Uncommitted allocations must fall in a future fiscal year."))
			elif not self.project:
				frappe.throw(_("Future-year obligations require a development project budget."))
		if not self.allocations:
			frappe.throw(_("Add at least one annual allocation."))
		self.total_allocated = sum(positive_amount(row.amount) for row in self.allocations)
		if self.total_allocated != value:
			frappe.throw(_("Annual allocations must equal the contract value."))

	def check_commitment(self, row, lock=False):
		event = frappe.db.get_value(
			"EQAC Budget Event",
			row.commitment,
			["docstatus", "event_type", "company", "appropriation", "code", "amount"],
			as_dict=True,
			for_update=lock,
		)
		if not event or event.docstatus != 1 or event.event_type != "Commit" or event.company != self.company:
			frappe.throw(_("Select a submitted commitment of this entity."))
		doc = frappe.get_doc("EQAC Appropriation", event.appropriation)
		doc.check_permission("read")
		if doc.fiscal_year != row.fiscal_year:
			frappe.throw(_("The commitment belongs to a different fiscal year."))
		line = next(line for line in doc.lines if line.code == event.code)
		if (line.project or "") != (self.project or ""):
			frappe.throw(_("The commitment's project differs from the contract."))
		if minor(row.amount) != minor(event.amount):
			frappe.throw(_("Each allocation must match the full commitment amount."))
		if lock:
			from eqac.public_finance.contracts import assert_no_contract

			# Only an untouched commitment can back a contract allocation.
			state = replay(doc, event.code, history(doc.name, event.code, lock=True))
			if state.open_amounts.get(row.commitment) != minor(event.amount):
				frappe.throw(_("Each allocation must match the full commitment amount."))
			assert_no_contract(row.commitment)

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
			frappe.throw(_("Attach the private approval document to this contract."))
		# Same lock order as budget events: allocation history first, then the project.
		for row in sorted(self.allocations, key=lambda r: r.commitment or ""):
			if row.commitment:
				self.check_commitment(row, lock=True)
		if self.project:
			lock_project(self.project)
			schedule = project_schedule(self.project)
			if schedule is None:
				if any(not row.commitment for row in self.allocations):
					frappe.throw(_("Future-year obligations require a development project budget."))
			else:
				usage = project_contract_years(self.project, lock=True)
				for row in self.allocations:
					usage[row.fiscal_year] += minor(row.amount)
				check_schedule(schedule, usage, contracts=True)
		key = json.dumps([self.company, self.contract_number.casefold()])
		self.submitted_key = hashlib.sha256(key.encode()).hexdigest()

	def before_update_after_submit(self):
		"""Only link a commitment to a future allocation once its year is funded."""
		before = {row.name: row for row in self.get_doc_before_save().allocations}
		if set(before) != {row.name for row in self.allocations}:
			frappe.throw(_("Allocations cannot be added or removed after submission."))
		linked = [row.commitment for row in self.allocations if row.commitment]
		if len(linked) != len(set(linked)):
			frappe.throw(_("Use each commitment once."))
		for row in self.allocations:
			old = before[row.name]
			if old.commitment and old.commitment != row.commitment:
				frappe.throw(_("A linked commitment cannot be changed."))
			if row.commitment and not old.commitment:
				self.check_commitment(row, lock=True)

	def before_cancel(self):
		if frappe.db.exists("EQAC Payment Certificate", {"contract": self.name, "docstatus": 1}):
			frappe.throw(_("Cancel the payment certificates of this contract first."))
		self.submitted_key = None
