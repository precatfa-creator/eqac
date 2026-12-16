"""Competing submissions on two committed synthetic drafts. Use a dedicated disposable site."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier

import frappe

from eqac.eqac.doctype.eqac_finance_profile.eqac_finance_profile import ProfilePublicationConflict


def connect(site):
	frappe.init(site=site, sites_path=str(Path("sites").resolve()))
	if not frappe.conf.allow_tests or not frappe.conf.eqac_disposable:
		raise RuntimeError("Requires allow_tests and eqac_disposable")
	frappe.connect()
	frappe.flags.in_test = True


def submit(site, name, barrier):
	connect(site)
	try:
		doc = frappe.get_doc("EQAC Finance Profile", name)
		# Both workers must have a snapshot before either tries to publish.
		barrier.wait(timeout=30)
		try:
			try:
				doc.submit()
			except ProfilePublicationConflict:
				frappe.db.rollback()
				print("Retrying stale submission in a new transaction")
				frappe.get_doc("EQAC Finance Profile", name).submit()
			frappe.db.commit()
			return "submitted"
		except frappe.ValidationError as exc:
			frappe.db.rollback()
			if "already covers" not in str(exc):
				raise
			return "overlap"
	finally:
		frappe.destroy()


def main():
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("site")
	parser.add_argument("company")
	parser.add_argument("year")
	args = parser.parse_args()
	if Path(args.site).name != args.site or not args.site.startswith("test"):
		parser.error("Requires a disposable test site")
	connect(args.site)
	try:
		account = frappe.db.get_value("Account", {"company": args.company, "is_group": 0, "disabled": 0})
		year = frappe.get_doc("Fiscal Year", args.year)
		names = []
		for version in ("RACE-A", "RACE-B"):
			profile = frappe.get_doc(
				{
					"doctype": "EQAC Finance Profile",
					"company": args.company,
					"fiscal_year": args.year,
					"effective_from": year.year_start_date,
					"effective_to": year.year_end_date,
					"version_code": version,
					"legal_reference": "Synthetic race test",
					"classifications": [{"code": "L", "arabic_name": "اختبار", "account": account}],
				}
			).insert()
			names.append(profile.name)
		frappe.db.commit()
		barrier = Barrier(2)
		with ThreadPoolExecutor(max_workers=2) as pool:
			results = [pool.submit(submit, args.site, name, barrier) for name in names]
			outcomes = sorted(task.result() for task in results)
		statuses = sorted(
			frappe.get_all("EQAC Finance Profile", filters={"name": ["in", names]}, pluck="docstatus")
		)
		if outcomes != ["overlap", "submitted"] or statuses != [0, 1]:
			raise AssertionError((outcomes, statuses))
		print("PASS", names, outcomes, statuses)
	finally:
		frappe.destroy()


if __name__ == "__main__":
	main()
