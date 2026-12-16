"""Current assessment status through a posting cutoff, with cancelled receipts separate."""

from collections import defaultdict
from decimal import Decimal

import frappe
from frappe import _
from frappe.utils import cint, getdate

from eqac.public_finance.treasury import direct_deposits


def execute(filters=None):
	frappe.only_for(["Accounts Manager", "EQAC Revenue Reviewer"])
	filters = frappe._dict(filters or {})
	if any(
		not isinstance(filters.get(k), str) or not filters[k].strip()
		for k in ("company", "fiscal_year", "as_of")
	):
		frappe.throw(_("Select a company, fiscal year and cutoff date."))
	cutoff = getdate(filters.as_of)
	include_bank = cint(filters.include_bank)
	scope = {
		"company": filters.company,
		"fiscal_year": filters.fiscal_year,
		"docstatus": 1,
		"assessment_date": ["<=", cutoff],
	}
	if filters.revenue_code:
		if not isinstance(filters.revenue_code, str):
			frappe.throw(_("Invalid revenue code."))
		scope["revenue_code"] = filters.revenue_code
	columns = [
		dict(
			fieldname="assessment",
			label=_("EQAC Revenue Assessment"),
			fieldtype="Link",
			options="EQAC Revenue Assessment",
			width=180,
		),
		dict(fieldname="revenue_code", label=_("Revenue Classification"), fieldtype="Data", width=140),
		dict(fieldname="due_date", label=_("Due Date"), fieldtype="Date", width=120),
		dict(fieldname="currency", label=_("Currency"), fieldtype="Data", hidden=1),
	]
	for key, label in [
		("assessed", _("Assessed Amount")),
		("collected", _("Collected Amount")),
		("cancelled", _("Cancelled Receipt Amount")),
		("remaining", _("Outstanding Amount")),
		("overdue", _("Overdue Amount")),
	]:
		columns.append(
			dict(fieldname=key, label=label, fieldtype="Currency", options="currency", precision=3, width=160)
		)
	if include_bank:
		for key, label in [
			("deposited", _("Matched Direct Deposits")),
			("unmatched", _("No Direct Bank Match")),
		]:
			columns.append(
				dict(
					fieldname=key,
					label=label,
					fieldtype="Currency",
					options="currency",
					precision=3,
					width=170,
				)
			)
	assessments = frappe.get_list(
		"EQAC Revenue Assessment",
		filters=scope,
		fields=["name", "revenue_code", "due_date", "currency", "assessed"],
		order_by="due_date, name",
		limit_page_length=0,
	)
	data = []
	for start in range(0, len(assessments), 200):
		batch = assessments[start : start + 200]
		criteria = {
			"assessment": ["in", [a.name for a in batch]],
			"docstatus": ["in", [1, 2]],
			"collected_on": ["<=", cutoff],
		}
		receipts = frappe.get_list(
			"EQAC Revenue Receipt",
			filters=criteria,
			fields=["assessment", "docstatus", "collected", "company", "fiscal_year", "payment_entry"],
			limit_page_length=0,
		)
		if len(receipts) != frappe.db.count("EQAC Revenue Receipt", criteria):
			frappe.throw(_("Incomplete access to revenue receipts."), frappe.PermissionError)
		totals = defaultdict(Decimal)
		for row in receipts:
			if row.company != filters.company or row.fiscal_year != filters.fiscal_year:
				frappe.throw(_("Receipt and assessment scopes differ."))
			totals[row.assessment, row.docstatus] += Decimal(str(row.collected))
		if include_bank:
			matched = direct_deposits(receipts, filters.company, cutoff)
		for assessment in batch:
			assessed = Decimal(str(assessment.assessed))
			collected = totals[assessment.name, 1]
			remaining = assessed - collected
			data.append(
				dict(
					assessment=assessment.name,
					revenue_code=assessment.revenue_code,
					due_date=assessment.due_date,
					currency=assessment.currency,
					assessed=assessed,
					collected=collected,
					cancelled=totals[assessment.name, 2],
					remaining=remaining,
					overdue=max(remaining, Decimal(0)) if assessment.due_date < cutoff else Decimal(0),
				)
			)
			if include_bank:
				data[-1].update(
					deposited=matched[assessment.name], unmatched=collected - matched[assessment.name]
				)
	return columns, data
