"""Bank evidence from ERPNext's submitted, permission-visible statement allocations."""

from collections import defaultdict
from decimal import Decimal

import frappe
from frappe import _


def _visible(doctype, names, fields, filters):
	if not names:
		return {}
	scope = {"name": ["in", sorted(names)], **filters}
	rows = frappe.get_list(doctype, fields=["name", *fields], filters=scope, limit_page_length=0)
	if len(rows) != frappe.db.count(doctype, scope):
		frappe.throw(_("Incomplete access to bank evidence."), frappe.PermissionError)
	return {row.name: row for row in rows}


def direct_deposits(receipts, company, cutoff):
	"""Return totals by assessment. Cash takings require a separate remittance trail."""
	amounts = defaultdict(Decimal)
	active = {r.payment_entry: r for r in receipts if r.docstatus == 1}
	if not active:
		return amounts
	payments = _visible(
		"Payment Entry",
		set(active),
		["paid_to", "received_amount"],
		{
			"docstatus": 1,
			"company": company,
			"payment_type": "Receive",
			"paid_to_account_currency": "LYD",
		},
	)
	if set(payments) != set(active):
		frappe.throw(_("A receipt has no corresponding submitted payment."))
	links = frappe.get_all(
		"Bank Transaction Payments",
		filters={
			"payment_document": "Payment Entry",
			"payment_entry": ["in", list(active)],
			"parenttype": "Bank Transaction",
			"parentfield": "payment_entries",
			"docstatus": 1,
		},
		fields=["parent", "payment_entry", "allocated_amount"],
	)
	statements = _visible(
		"Bank Transaction",
		{r.parent for r in links},
		["bank_account", "deposit", "allocated_amount"],
		{
			"docstatus": 1,
			"company": company,
			"currency": "LYD",
			"date": ["<=", cutoff],
			"deposit": [">", 0],
			"withdrawal": 0,
		},
	)
	banks = _visible(
		"Bank Account",
		{row.bank_account for row in statements.values()},
		["account"],
		{
			"company": company,
			"is_company_account": 1,
		},
	)
	per_payment = defaultdict(Decimal)
	for link in links:
		statement = statements.get(link.parent)
		if not statement:
			continue
		bank = banks.get(statement.bank_account)
		payment = payments[link.payment_entry]
		receipt = active[link.payment_entry]
		value = Decimal(str(link.allocated_amount))
		per_payment[link.payment_entry] += value
		if (
			not bank
			or bank.account != payment.paid_to
			or value <= 0
			or statement.allocated_amount > statement.deposit
			or Decimal(str(payment.received_amount)) != Decimal(str(receipt.collected))
			or per_payment[link.payment_entry] > Decimal(str(receipt.collected))
		):
			frappe.throw(_("Bank allocations do not reconcile with the receipt."))
		amounts[receipt.assessment] += value
	return amounts
