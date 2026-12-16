"""Commit two competing requests against an unused synthetic line on a disposable site."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier

import frappe
from test_profile_race import connect

from eqac.eqac.doctype.eqac_budget_event.eqac_budget_event import history, minor, replay


def publish(site, name, barrier):
	connect(site)
	try:
		doc = frappe.get_doc("EQAC Budget Event", name)
		barrier.wait(timeout=30)
		for attempt in range(2):
			try:
				doc.submit()
				frappe.db.commit()
				return "submitted"
			except frappe.QueryDeadlockError:
				frappe.db.rollback()
				if attempt:
					raise
				doc = frappe.get_doc("EQAC Budget Event", name)
			except frappe.ValidationError as exc:
				frappe.db.rollback()
				if "Insufficient appropriation" not in str(exc):
					raise
				return "refused"
	finally:
		frappe.destroy()


def main():
	parser = argparse.ArgumentParser(description=__doc__)
	for key in ["site", "appropriation", "code", "preparer"]:
		parser.add_argument(key)
	args = parser.parse_args()
	if Path(args.site).name != args.site or not args.site.startswith("test"):
		parser.error("Requires a disposable test site")
	connect(args.site)
	try:
		doc = frappe.get_doc("EQAC Appropriation", args.appropriation)
		if doc.docstatus != 1 or history(doc.name, args.code):
			raise ValueError("Use an unused submitted synthetic line")
		amount = next(row.approved for row in doc.lines if row.code == args.code)
		frappe.set_user(args.preparer)
		names = []
		for reference in ("RACE-1", "RACE-2"):
			event = frappe.get_doc(
				{
					"doctype": "EQAC Budget Event",
					"company": doc.company,
					"appropriation": doc.name,
					"code": args.code,
					"event_date": doc.effective_date,
					"amount": amount,
					"reason": "Synthetic race",
					"event_type": "Reserve",
					"reference": reference,
				}
			).insert()
			names.append(event.name)
		frappe.db.commit()
		frappe.set_user("Administrator")
		barrier = Barrier(2)
		with ThreadPoolExecutor(max_workers=2) as pool:
			futures = [pool.submit(publish, args.site, name, barrier) for name in names]
			results = sorted(future.result() for future in futures)
		frappe.db.rollback()
		events = history(doc.name, args.code)
		balance = replay(doc, args.code, events).balance
		if (
			results != ["refused", "submitted"]
			or len(events) != 1
			or balance.available
			or balance.reserved != minor(amount)
		):
			raise AssertionError((results, balance))
		print("PASS", results, balance)
	finally:
		frappe.destroy()


if __name__ == "__main__":
	main()
