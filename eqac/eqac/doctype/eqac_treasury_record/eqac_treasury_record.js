frappe.ui.form.on("EQAC Treasury Record", {
	instrument(frm) {
		const sources = {"Employee Advance": "Employee Advance", "Supplier Advance": "Payment Entry"};
		frm.set_value("reference_name", null);
		frm.set_value("reference_type", sources[frm.doc.instrument] || "Bank Guarantee");
	},
	setup(frm) {
		frm.set_query("reference_type", () => ({
			filters: {name: ["in", ["Bank Guarantee", "Employee Advance", "Payment Entry"]]},
		}));
	},
});
