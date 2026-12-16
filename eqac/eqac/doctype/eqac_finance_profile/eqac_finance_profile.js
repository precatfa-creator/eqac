frappe.ui.form.on("EQAC Finance Profile", {
	setup(frm) {
		const companyLeaves = () => ({
			filters: { company: frm.doc.company, disabled: 0, is_group: 0 },
		});
		frm.set_query("account", "classifications", companyLeaves);
		frm.set_query("account", "department_mappings", companyLeaves);
		frm.set_query("department", "department_mappings", companyLeaves);
	},
});

// Reference names only. The entity supplies applicable codes and the leaf account mappings.
frappe.ui.form.on("EQAC Finance Profile", {
	refresh(frm) {
		if (frm.doc.docstatus !== 0 || !(frm.is_new() ? frm.perm[0]?.create : frm.perm[0]?.write)) return;
		frm.add_custom_button(__("Add Budget Chapters"), () => {
			const chapters = [
				"الباب الأول — المرتبات وما في حكمها",
				"الباب الثاني — المصروفات التسييرية والتشغيلية",
				"الباب الثالث — التنمية والمشروعات",
				"الباب الرابع — الدعم",
				"الباب الخامس — الطوارئ",
			];
			const dialog = new frappe.ui.Dialog({
				title: __("Add Budget Chapters"),
				fields: [
					{ fieldtype: "HTML", options: __("Enter the approved codes for the applicable chapters only.") },
					...chapters.map((label, i) => ({fieldtype: "Data", fieldname: "chapter_" + i, label})),
				],
				primary_action_label: __("Add Budget Chapters"),
				primary_action(values) {
					const rows = frm.doc.classifications || [];
					const codes = new Set(rows.map(row => (row.code || "").trim()));
					const additions = [];
					chapters.forEach((arabic_name, i) => {
						const code = (values["chapter_" + i] || "").trim();
						if (!code) return;
						if (codes.has(code)) frappe.throw(__("Select at least one chapter and use unique codes."));
						if (rows.some(row => (row.arabic_name || "").trim() === arabic_name)) {
							frappe.throw(__("Budget chapter already exists in this profile."));
						}
						codes.add(code);
						additions.push({code, arabic_name, is_group: 1});
					});
					if (!additions.length) frappe.throw(__("Select at least one chapter and use unique codes."));
					// A new mandatory grid starts with one empty row. Preserve any partially entered item.
					const first = rows[0];
					if (rows.length === 1 && first.__islocal && !first.code && !first.arabic_name &&
						!first.english_name && !first.parent_code && !first.account && !first.is_group) {
						Object.assign(first, additions.shift());
					}
					additions.forEach(row => frm.add_child("classifications", row));
					frm.refresh_field("classifications");
					frm.dirty();
					dialog.hide();
				},
			});
			dialog.show();
		});
	},
});
