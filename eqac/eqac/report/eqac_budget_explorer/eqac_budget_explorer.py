"""Expand approved lines by their versioned classification path."""

from collections import defaultdict
from decimal import Decimal

import frappe
from frappe import _
from frappe.utils import getdate

from eqac.eqac.report.eqac_budget_position.eqac_budget_position import positions


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns, lines = positions(filters, with_profile=True)
	search = filters.get("search_text") or ""
	if not isinstance(search, str):
		frappe.throw(_("Enter text to search classifications."))
	search = search.strip().casefold()
	earlier = {}
	if filters.compare_on:
		if not isinstance(filters.compare_on, str) or getdate(filters.compare_on) >= getdate(filters.as_of):
			frappe.throw(_("Choose a comparison date before the cutoff."))
		_previous_columns, previous = positions({**filters, "as_of": filters.compare_on}, with_profile=True)
		earlier = {(r["appropriation"], r["code"]): r for r in previous}
		for key, label in (
			("prior_available", _("Earlier available balance")),
			("change_available", _("Available balance change")),
			("prior_disbursed", _("Earlier disbursement")),
			("change_disbursed", _("Disbursement change")),
		):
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
	amounts = [c["fieldname"] for c in columns if c["fieldtype"] == "Currency"]
	columns = [
		dict(fieldname="classification", label=_("Budget hierarchy"), fieldtype="Data", width=370),
		dict(fieldname="rate", label=_("Execution rate"), fieldtype="Percent", precision=2, width=115),
		dict(fieldname="status", label=_("Allocation status"), fieldtype="Data", width=165),
		*[c for c in columns if c["fieldname"] not in ("appropriation", "department", "code")],
		dict(
			fieldname="profile",
			label=_("EQAC Finance Profile"),
			fieldtype="Link",
			options="EQAC Finance Profile",
			width=180,
		),
		*[c for c in columns if c["fieldname"] in ("appropriation", "department", "code")],
	]
	trees = {}
	groups = {}
	children = defaultdict(list)
	for line in lines:
		version = line["profile"]
		if version not in trees:
			doc = frappe.get_doc("EQAC Finance Profile", version)
			doc.check_permission("read")
			trees[version] = {r.code: r for r in doc.classifications}
		tree = trees[version]
		path = []
		code = line["code"]
		seen = set()
		while code:
			if code not in tree or code in seen:
				frappe.throw(_("Inconsistent budget history. Review the allocation."))
			seen.add(code)
			path.append(tree[code])
			code = tree[code].parent_code
		if not path or path[0].is_group:
			frappe.throw(_("Inconsistent budget history. Review the allocation."))
		if search and not any(
			search in f"{r.code} {r.arabic_name} {r.english_name or ''}".casefold() for r in path
		):
			continue
		if filters.compare_on:
			previous = earlier.get((line["appropriation"], line["code"]), {})
			for metric in ("available", "disbursed"):
				prior = previous.get(metric, Decimal(0))
				line["prior_" + metric] = prior
				line["change_" + metric] = line[metric] - prior
		parent = None
		for level, node in enumerate(reversed(path[1:])):
			key = (version, line["currency"], node.code)
			if key not in groups:
				groups[key] = dict(
					profile=version,
					code=node.code,
					classification=f"{node.code} · {node.arabic_name}",
					currency=line["currency"],
					indent=level,
				)
				children[parent].append(groups[key])
			group = groups[key]
			for metric in amounts:
				group[metric] = group.get(metric, 0) + line[metric]
			parent = key
		line["classification"] = f"{line['code']} · {path[0].arabic_name}"
		line["indent"] = len(path) - 1
		children[parent].append(line)

	# Emit a preorder tree. Only original leaf lines contribute to the monetary totals.
	data = []
	stack = list(reversed(children[None]))
	while stack:
		row = stack.pop()
		row["rate"] = round(row["disbursed"] * 100 / row["revised"], 2) if row["revised"] else None
		row["status"] = (
			_("Zero revised allocation")
			if not row["revised"]
			else (_("Balance available") if row["available"] else _("Balance exhausted"))
		)
		data.append(row)
		if not row.get("appropriation"):
			stack.extend(reversed(children[row["profile"], row["currency"], row["code"]]))
	return columns, data
