"""Run from the bench root with env/bin/python on an explicitly enabled test site."""

import argparse
import os
import unittest
from pathlib import Path

import frappe


def main():
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("site")
	parser.add_argument(
		"--pdf-port", type=int, help="Check server PDFs with a disposable loopback asset server"
	)
	args = parser.parse_args()
	if not args.site.startswith("test") or Path(args.site).name != args.site:
		parser.error("Use a disposable site whose name starts with test")
	frappe.init(site=args.site, sites_path=str(Path("sites").resolve()))
	try:
		if not frappe.conf.allow_tests:
			parser.error("The test site must have allow_tests enabled")
		if args.pdf_port is not None:
			if not frappe.conf.eqac_disposable or not 1024 <= args.pdf_port <= 65535:
				parser.error("PDF checks require an isolated lab and an unprivileged port")
			frappe.conf.host_name = f"http://127.0.0.1:{args.pdf_port}"
			frappe.flags.eqac_check_pdf = True
			frappe.flags.eqac_pdf_formats = set()
			os.chdir("sites")
		frappe.connect()
		frappe.flags.in_test = True
		frappe.conf.eqac_native_posting = 1
		try:
			suite = unittest.defaultTestLoader.loadTestsFromNames(
				[
					"eqac.eqac.doctype.eqac_finance_profile.test_eqac_finance_profile",
					"eqac.public_finance.test_budget",
					"eqac.public_finance.test_execution",
				]
			)
			result = unittest.TextTestRunner(verbosity=2).run(suite)
			if args.pdf_port and result.wasSuccessful():
				expected = {"EQAC Annual Appropriation", "EQAC Proposed Budget", "EQAC Collection Receipt"}
				if frappe.flags.eqac_pdf_formats != expected:
					raise RuntimeError("Incomplete PDF coverage")
				for name in sorted(expected):
					print(f"PASS server A4 and text verification for {name}")
			return int(not result.wasSuccessful() or bool(result.skipped))
		finally:
			frappe.db.rollback()
	finally:
		frappe.destroy()


if __name__ == "__main__":
	raise SystemExit(main())
