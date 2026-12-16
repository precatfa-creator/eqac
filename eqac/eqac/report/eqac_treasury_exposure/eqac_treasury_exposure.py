"""Current treasury positions. The review date is a reminder, not automatic settlement."""

from decimal import Decimal

import frappe
from frappe import _
from frappe.utils import date_diff, getdate

from eqac.eqac.doctype.eqac_treasury_record.eqac_treasury_record import INSTRUMENTS


def outstanding(source_type, source):
	if source_type == "Employee Advance":
		return (
			Decimal(str(source.paid_amount))
			- Decimal(str(source.claimed_amount))
			- Decimal(str(source.return_amount))
		)
	if source_type == "Payment Entry":
		return Decimal(str(source.unallocated_amount))
	return None


def execute(filters=None):
	frappe.only_for(["Accounts Manager", "EQAC Treasury Reviewer"])
	filters = frappe._dict(filters or {})
	if not isinstance(filters.company, str) or not filters.company.strip():
		frappe.throw(_("Select a company."))
	criteria = {"company": filters.company, "docstatus": 1}
	if filters.instrument:
		if not isinstance(filters.instrument, str) or filters.instrument not in INSTRUMENTS:
			frappe.throw(_("Select a treasury instrument."))
		criteria["instrument"] = filters.instrument
	columns = [
		dict(
			fieldname="record",
			label=_("EQAC Treasury Record"),
			fieldtype="Link",
			options="EQAC Treasury Record",
			width=160,
		),
		dict(fieldname="instrument", label=_("Treasury Instrument"), fieldtype="Data", width=170),
		dict(fieldname="reference_type", label=_("Source Document Type"), fieldtype="Data", hidden=1),
		dict(
			fieldname="reference_name",
			label=_("Source Document"),
			fieldtype="Dynamic Link",
			options="reference_type",
			width=170,
		),
		dict(fieldname="review_date", label=_("Review Deadline"), fieldtype="Date", width=120),
		dict(fieldname="expiry", label=_("Guarantee Expiry"), fieldtype="Date", width=120),
		dict(fieldname="status", label=_("Review Status"), fieldtype="Data", width=140),
		dict(fieldname="currency", label=_("Currency"), fieldtype="Data", hidden=1),
		dict(
			fieldname="amount",
			label=_("Original Amount"),
			fieldtype="Currency",
			options="currency",
			precision=3,
			width=160,
		),
		dict(
			fieldname="outstanding",
			label=_("Unsettled Advance"),
			fieldtype="Currency",
			options="currency",
			precision=3,
			width=160,
		),
	]
	records = frappe.get_list(
		"EQAC Treasury Record",
		filters=criteria,
		fields=[
			"name",
			"instrument",
			"reference_type",
			"reference_name",
			"review_date",
			"currency",
			"amount",
		],
		order_by="review_date, name",
		limit_page_length=0,
	)
	current = getdate()
	data = []
	for start in range(0, len(records), 200):
		batch = records[start : start + 200]
		sources = {}
		for dt, fields in [
			("Employee Advance", ["paid_amount", "claimed_amount", "return_amount"]),
			("Payment Entry", ["unallocated_amount"]),
			("Bank Guarantee", ["end_date", "account"]),
		]:
			names = [r.reference_name for r in batch if r.reference_type == dt]
			if not names:
				continue
			source_filters = {"name": ["in", names], "docstatus": 1}
			if dt != "Bank Guarantee":
				source_filters["company"] = filters.company
			rows = frappe.get_list(dt, filters=source_filters, fields=["name", *fields], limit_page_length=0)
			if dt == "Bank Guarantee":
				accounts = set(
					frappe.get_list(
						"Account",
						filters={
							"company": filters.company,
							"name": ["in", [g.account for g in rows]],
						},
						pluck="name",
						limit_page_length=0,
					)
				)
				rows = [g for g in rows if g.account in accounts]
			sources.update({(dt, r.name): r for r in rows})
		for record in batch:
			source = sources.get((record.reference_type, record.reference_name))
			if not source:
				frappe.throw(_("A treasury source is missing or inaccessible."), frappe.PermissionError)
			remaining = outstanding(record.reference_type, source)
			if remaining is not None and (remaining < 0 or remaining > Decimal(str(record.amount))):
				frappe.throw(_("Inconsistent advance settlement."))
			expiry = source.get("end_date")
			if expiry and expiry < current:
				status = _("Expired")
			elif remaining == 0:
				status = _("No outstanding balance")
			elif date_diff(record.review_date, current) <= 0:
				status = _("Review due")
			else:
				status = _("Pending review")
			data.append(
				dict(
					record=record.name,
					instrument=_(record.instrument),
					reference_type=record.reference_type,
					reference_name=record.reference_name,
					review_date=record.review_date,
					expiry=expiry,
					status=status,
					amount=record.amount,
					currency=record.currency,
					outstanding=remaining,
				)
			)
	return columns, data
