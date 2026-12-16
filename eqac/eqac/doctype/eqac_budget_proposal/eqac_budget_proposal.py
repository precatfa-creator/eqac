import frappe
from frappe import _

from eqac.public_finance.planning import PlanningDocument, positive_amount, validate_projects


class EQACBudgetProposal(PlanningDocument):
	def validate(self):
		self.validate_scope()
		validate_projects(self.company, self.lines)
		for row in self.lines:
			row.funding_source = (row.funding_source or "").strip()
			if not (row.justification or "").strip():
				frappe.throw(_("Explain the requested amount on each line."))
		self.total_requested = positive_amount(sum(positive_amount(row.requested) for row in self.lines))
