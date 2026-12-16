frappe.query_reports["EQAC Budget Explorer"] = {
	tree: true,
	initial_depth: 1,
	filters: [
		{fieldname: "search_text", label: __("Search classifications"), fieldtype: "Data"},
		{fieldname: "compare_on", label: __("Earlier cutoff"), fieldtype: "Date"},
		{fieldname: "company", label: __("Government Entity"), fieldtype: "Link", options: "Company", reqd: 1, default: frappe.defaults.get_user_default("Company")},
		{fieldname: "fiscal_year", label: __("Fiscal Year"), fieldtype: "Link", options: "Fiscal Year", reqd: 1, default: erpnext.utils.get_fiscal_year(frappe.datetime.get_today(), false, false)},
		{fieldname: "as_of", label: __("As of Date"), fieldtype: "Date", default: frappe.datetime.get_today(), reqd: 1},
		{fieldname: "project", label: __("Development Project"), fieldtype: "Link", options: "Project",
			get_query: () => ({filters: {company: frappe.query_report.get_filter_value("company")}})},
		{fieldname: "funding_source", label: __("Funding Source"), fieldtype: "Data"},
		{fieldname: "department", label: __("Department"), fieldtype: "Link", options: "Department",
			get_query: () => ({filters: {company: frappe.query_report.get_filter_value("company")}})},
	],
};
