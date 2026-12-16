frappe.query_reports["EQAC Treasury Exposure"] = {
	filters: [
		{fieldname: "company", label: __("Government Entity"), fieldtype: "Link", options: "Company", reqd: 1, default: frappe.defaults.get_user_default("Company")},
		{
			fieldname: "instrument", label: __("Treasury Instrument"), fieldtype: "Select",
			options: ["", "Tender Guarantee", "Performance Guarantee", "Other Bank Guarantee",
				"Employee Advance", "Supplier Advance"],
		},
	],
};
