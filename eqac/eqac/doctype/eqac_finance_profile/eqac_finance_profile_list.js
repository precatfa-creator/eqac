frappe.listview_settings["EQAC Finance Profile"] = {
	onload(listview) {
		if (!frappe.user.has_role("System Manager")) return;
		listview.page.add_inner_button(__("Seed Demo Data"), () => {
			frappe.confirm(
				__("Create a separate EQDM company with standard accounts, a department, a submitted training profile, a draft proposal and two private CSV files? An empty site also gets a fiscal year. Existing demo records will be reused."),
				async () => {
					const {message} = await frappe.call({
						method: "eqac.public_finance.demo.seed_demo",
						type: "POST",
						freeze: true,
						freeze_message: __("Preparing demo records"),
					});
					frappe.show_alert({
						message: message.created ? __("Demo data created") : __("Opening existing demo data"),
						indicator: "green",
					});
					await frappe.set_route("Form", "EQAC Finance Profile", message.profile);
				}
			);
		});
	},
};
