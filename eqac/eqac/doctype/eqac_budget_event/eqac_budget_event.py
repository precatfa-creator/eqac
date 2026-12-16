import hashlib
import json

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate

from eqac.public_finance.budget import BudgetBalance
from eqac.public_finance.execution import Allocation, InvalidEvent
from eqac.public_finance.planning import positive_amount

_POSTING_TOKEN = object()


def minor(value):
	return int(positive_amount(value) * 1000)


def projections(event):
	"""Project one submitted document into both line histories without a second write."""
	yield event
	if event.target_code:
		if event.event_type not in ("Transfer Out", "Reverse") or event.code == event.target_code:
			frappe.throw(_("Inconsistent budget history. Review the allocation."))
		target = frappe._dict(event)
		target.code = event.target_code
		target.sequence = event.target_sequence
		target.event_type = "Transfer In" if event.event_type == "Transfer Out" else "Reverse"
		yield target


def history(appropriation, code, lock=False):
	table = frappe.qb.DocType("EQAC Budget Event")
	query = frappe.qb.from_(table)
	if lock and frappe.db.db_type == "mariadb":
		query = query.force_index("eqac_submitted_scope")
	query = (
		query.select(
			table.name,
			table.event_date,
			table.event_type,
			table.amount,
			table.source_event,
			table.target_code,
			table.target_sequence,
			table.sequence,
			table.event_key,
			table.code,
			table.valid_until,
			table.funding_source,
		)
		.where(
			(table.appropriation == appropriation)
			& ((table.code == code) | (table.target_code == code))
			& (table.docstatus == 1)
		)
		.orderby(table.sequence)
	)
	rows = (query.for_update() if lock else query).run(as_dict=True)
	return sorted(
		(item for row in rows for item in projections(row) if item.code == code),
		key=lambda item: item.sequence,
	)


def replay(appropriation, code, events):
	approved = next((r.approved for r in appropriation.lines if r.code == code), None)
	if approved is None:
		frappe.throw(_("Select an approved appropriation line."))
	state = Allocation(BudgetBalance(original=minor(approved)))
	for index, event in enumerate(events, 1):
		if event.sequence != index or event.code != code:
			frappe.throw(_("Inconsistent budget history. Review the allocation."))
		state.apply(event.name, event.event_type, minor(event.amount), event.source_event)
	return state


class EQACBudgetEvent(Document):
	def validate(self):
		if self.flags.get("posting_token") is not _POSTING_TOKEN:
			if (
				self.event_type in ("Recognize Invoice", "Disburse")
				or self.voucher_type
				or self.voucher_name
				or self.voucher_row
			):
				frappe.throw(_("Accounting movements must originate in ERPNext."), frappe.PermissionError)

		self.event_key = self.posted_by = None
		self.sequence = self.target_sequence = 0
		self.target_code = (self.target_code or "").strip() if self.event_type == "Transfer Out" else None
		self.reference = (self.reference or "").strip()
		self.code = (self.code or "").strip()
		positive_amount(self.amount)
		if not self.reference or not (self.reason or "").strip():
			frappe.throw(_("Provide a transaction reference and reason."))
		doc = frappe.get_doc("EQAC Appropriation", self.appropriation)
		doc.check_permission("read")
		if doc.company != self.company or doc.docstatus != 1 or doc.currency != "LYD":
			frappe.throw(_("Select a submitted appropriation for this company."))
		lines = {r.code: r for r in doc.lines}
		line = lines.get(self.code)
		if not line:
			frappe.throw(_("Select a leaf classification in the effective profile."))
		if line.project and self.event_type in (
			"Reserve",
			"Commit",
			"Financial Authorization",
			"Funding Release",
		):
			from eqac.public_finance.planning import validate_projects

			validate_projects(doc.company, [line])
		if self.event_type == "Transfer Out" and self.target_code in lines:
			target = lines[self.target_code]
			if (target.project or "", target.funding_source or "") != (
				line.project or "",
				line.funding_source or "",
			):
				frappe.throw(_("Transfers must preserve the approved project and funding source."))
		end = frappe.db.get_value("EQAC Finance Profile", doc.profile, "effective_to")
		if not self.event_date or not doc.effective_date <= getdate(self.event_date) <= end:
			frappe.throw(_("The event date falls outside the appropriation period."))
		if self.event_type in ("Financial Authorization", "Funding Release"):
			self.funding_source = (self.funding_source or "").strip()
			if line.funding_source and self.funding_source != line.funding_source:
				frappe.throw(_("Funding source differs from the approved line."))
			if not self.funding_source or not (self.authority or "").strip() or not self.evidence:
				frappe.throw(_("Provide the authority, funding source and supporting document."))
			if self.event_type == "Financial Authorization" and (
				not self.valid_until or not getdate(self.event_date) <= getdate(self.valid_until) <= end
			):
				frappe.throw(_("Check the authorization validity period."))
		if self.event_type in ("Transfer Out", "Supplementary Appropriation", "Payment Order"):
			if not (self.authority or "").strip() or not self.evidence:
				frappe.throw(_("Provide the adjustment authority and evidence."))
		if self.event_type == "Transfer Out":
			if not self.target_code or self.target_code == self.code:
				frappe.throw(_("Select a different destination line."))
			replay(doc, self.target_code, [])
			profile = frappe.get_doc("EQAC Finance Profile", doc.profile)
			parents = {r.code: r.parent_code for r in profile.classifications}

			def root(code):
				while parents[code]:
					code = parents[code]
				return code

			if root(self.code) != root(self.target_code):
				frappe.throw(_("Cross-chapter transfers are disabled."))
		self.currency = doc.currency
		replay(doc, self.code, [])

	def before_submit(self):
		if self.flags.get("posting_token") is not _POSTING_TOKEN and self.owner == frappe.session.user:
			frappe.throw(_("A different reviewer must submit this document."), frappe.PermissionError)
		# Lock the authority first, including for a line with no previous events.
		if frappe.db.get_value("EQAC Appropriation", self.appropriation, "docstatus", for_update=True) != 1:
			frappe.throw(_("Select a submitted appropriation for this company."))
		doc = frappe.get_doc("EQAC Appropriation", self.appropriation)
		events = history(doc.name, self.code, lock=True)
		if events and getdate(self.event_date) < events[-1].event_date:
			frappe.throw(_("Backdated budget events are not supported."))
		if self.event_type == "Reverse":
			original = next((e for e in events if e.name == self.source_event), None)
			if not original or original.event_type == "Transfer In":
				frappe.throw(_("Reverse the original transaction from its source line."))
			if (
				original.event_type in ("Recognize Invoice", "Disburse")
				and self.flags.get("posting_token") is not _POSTING_TOKEN
			):
				frappe.throw(_("Cancel the original accounting document in ERPNext."), frappe.PermissionError)
			self.target_code = original.target_code
		if self.event_type in (
			"Financial Authorization",
			"Funding Release",
			"Transfer Out",
			"Supplementary Appropriation",
			"Payment Order",
		):
			if not frappe.db.exists(
				"File",
				{
					"attached_to_doctype": self.doctype,
					"attached_to_name": self.name,
					"file_url": self.evidence,
					"is_private": 1,
				},
			):
				frappe.throw(_("Attach private evidence to this transaction."))
		if self.event_type == "Funding Release":
			parent = next((row for row in events if row.name == self.source_event), None)
			if (
				not parent
				or parent.event_type != "Financial Authorization"
				or parent.funding_source != self.funding_source
				or not parent.valid_until
				or getdate(self.event_date) > parent.valid_until
			):
				frappe.throw(_("Select a valid authorization for this funding source."))
		if self.event_type in ("Reverse", "Release Commitment"):
			from eqac.public_finance.procurement import assert_unassigned

			link = next((event for event in events if event.name == self.source_event), None)
			if link and link.event_type == "Commit":
				assert_unassigned(link.name)
			if link and link.event_type == "Release Commitment":
				assert_unassigned(link.source_event)
		line = next(row for row in doc.lines if row.code == self.code)
		if self.event_type == "Supplementary Appropriation" and line.project:
			from eqac.public_finance.projects import check_project_authority

			check_project_authority(line.project, doc.fiscal_year, minor(self.amount))
		key = json.dumps([doc.name, self.code, self.reference.casefold()])
		self.event_key = hashlib.sha256(key.encode()).hexdigest()
		if any(event.event_key == self.event_key for event in events):
			frappe.throw(_("This transaction reference was already posted on this line."))
		try:
			state = replay(doc, self.code, events)
			state.apply(self.name, self.event_type, minor(self.amount), self.source_event)
			if self.target_code:
				target_events = history(doc.name, self.target_code, lock=True)
				if target_events and getdate(self.event_date) < target_events[-1].event_date:
					frappe.throw(_("Backdated budget events are not supported."))
				target = replay(doc, self.target_code, target_events)
				target_kind = "Transfer In" if self.event_type == "Transfer Out" else "Reverse"
				target.apply(self.name, target_kind, minor(self.amount), self.source_event)
				self.target_sequence = len(target_events) + 1
		except InvalidEvent as exc:
			frappe.throw(_(str(exc)))
		self.sequence = len(events) + 1
		self.posted_by = frappe.session.user

	def before_cancel(self):
		frappe.throw(_("Submit a reversal to correct a budget event."))


def on_doctype_update():
	frappe.db.add_index("EQAC Budget Event", ["appropriation", "docstatus", "code"], "eqac_submitted_scope")
	frappe.db.add_index("EQAC Budget Event", ["voucher_type", "voucher_name"], "eqac_voucher")
