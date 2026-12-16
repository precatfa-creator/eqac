import frappe
from frappe import _

from eqac.public_finance.planning import PlanningDocument, positive_amount, validate_projects


class EQACAppropriation(PlanningDocument):
	def validate(self):
		self.submitted_proposal = None
		self.validate_scope()
		proposal = frappe.get_doc("EQAC Budget Proposal", self.proposal)
		proposal.check_permission("read")
		if proposal.docstatus != 1 or any(
			self.get(key) != proposal.get(key) for key in ("company", "department", "profile", "fiscal_year")
		):
			frappe.throw(_("Select a submitted proposal for this exact budget scope."))
		if not (self.authority or "").strip() or not (self.legal_reference or "").strip():
			frappe.throw(_("Record the issuing authority and approval reference."))
		requests = {line.code: line for line in proposal.lines}
		for row in self.lines:
			if row.code not in requests:
				frappe.throw(_("Each appropriation line must appear in the submitted proposal."))
			source = requests[row.code]
			row.requested = source.requested
			row.project = source.project
			row.funding_source = source.funding_source
		validate_projects(self.company, self.lines)
		self.total_approved = positive_amount(sum(positive_amount(row.approved) for row in self.lines))

	def before_submit(self):
		super().before_submit()
		if frappe.db.get_value("EQAC Budget Proposal", self.proposal, "docstatus", for_update=True) != 1:
			frappe.throw(_("The proposal is no longer submitted."))
		if not frappe.db.exists(
			"File",
			{
				"attached_to_doctype": self.doctype,
				"attached_to_name": self.name,
				"file_url": self.evidence,
				"is_private": 1,
			},
		):
			frappe.throw(_("Attach the private approval document to this appropriation."))
		from eqac.eqac.doctype.eqac_budget_event.eqac_budget_event import minor
		from eqac.public_finance.projects import check_project_authority

		for project in sorted({row.project for row in self.lines if row.project}):
			extra = sum(minor(row.approved) for row in self.lines if row.project == project)
			check_project_authority(project, self.fiscal_year, extra)
		# Database uniqueness protects the proposal from simultaneous double approval.
		self.submitted_proposal = self.proposal

	def before_cancel(self):
		self.submitted_proposal = None
