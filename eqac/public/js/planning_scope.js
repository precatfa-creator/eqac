// Included in each planning form. Leave manual scope values intact on unlink.
function planning_scope() {
	const filling = new WeakSet();
	const scope = ["company", "fiscal_year"];
	const proposalScope = [...scope, "department", "profile"];
	function filters(doc, fields) {
		const result = {docstatus: 1};
		for (const field of fields) if (doc[field]) result[field] = doc[field];
		return result;
	}

	function profileQuery(doc) {
		const result = filters(doc, scope);
		if (doc.effective_date) {
			result.effective_from = ["<=", doc.effective_date];
			result.effective_to = [">=", doc.effective_date];
		}
		return {filters: result};
	}

	async function fetchScope(frm, field) {
		const doc = frm.doc;
		const name = doc[field];
		if (!name || doc.docstatus !== 0) return;
		const proposal = field === "proposal";
		const fields = proposal ? proposalScope : scope;
		const {message: source} = await frappe.db.get_value(
			proposal ? "EQAC Budget Proposal" : "EQAC Finance Profile",
			name,
			[...fields, "docstatus", ...(proposal ? [] : ["effective_from", "effective_to"])]
		);
		if (frm.doc !== doc || doc[field] !== name || doc.docstatus !== 0) return;
		const mismatch = !source || source.docstatus !== 1 ||
			fields.some(key => doc[key] && doc[key] !== source[key]) ||
			(!proposal && doc.effective_date &&
				(doc.effective_date < source.effective_from || doc.effective_date > source.effective_to));
		if (mismatch) {
			await frm.set_value(field, null);
			frappe.msgprint(proposal
				? __("Select a submitted proposal for this exact budget scope.")
				: __("Select a submitted profile covering the company, year and date."));
			return;
		}
		const values = {};
		for (const key of fields) if (!doc[key]) values[key] = source[key];
		if (!Object.keys(values).length) return;
		filling.add(doc);
		try {
			await frm.set_value(values);
		} finally {
			filling.delete(doc);
		}
	}

	async function scopeChanged(frm, field) {
		const doc = frm.doc;
		if (doc.docstatus !== 0 || (filling.has(doc) && doc[field])) return;
		if (!doc[field]) {
			if (doc.proposal) await frm.set_value("proposal", null);
			if (scope.includes(field) && doc.profile) await frm.set_value("profile", null);
			return;
		}
		if (scope.includes(field) && doc.profile) await fetchScope(frm, "profile");
		if (doc.proposal) await fetchScope(frm, "proposal");
	}

	// Only store the actual classification code. Display Arabic descriptions in the picker.
	async function loadCodes(frm) {
		const doc = frm.doc;
		if (doc.docstatus !== 0) return;
		const {profile, proposal} = doc;
		const approval = frm.doctype === "EQAC Appropriation";
		const grid = frm.fields_dict.lines.grid;
		grid.update_docfield_property("code", "fieldtype", "Autocomplete");
		const token = {};
		frm.eqac_code_request = token;
		function apply(options, requests = new Map()) {
			frm.eqac_requests = requests;
			grid.update_docfield_property("code", "options", options);
			for (const row of grid.grid_rows || []) {
				row.on_grid_fields_dict?.code?.set_data?.(options);
				row.grid_form?.fields_dict?.code?.set_data?.(options);
			}
		}
		apply([]);
		if (!profile || (approval && !proposal)) return;
		const [source, budget] = await Promise.all([
			frappe.xcall("frappe.client.get", {doctype: "EQAC Finance Profile", name: profile}),
			approval && frappe.xcall("frappe.client.get", {doctype: "EQAC Budget Proposal", name: proposal}),
		]);
		if (frm.doc !== doc || token !== frm.eqac_code_request || doc.profile !== profile ||
			doc.proposal !== proposal || source.docstatus !== 1 ||
			(approval && (budget.docstatus !== 1 || budget.profile !== profile))) return;
		const requests = new Map((approval ? budget.lines : []).map(row => [row.code, row]));
		const options = source.classifications
			.filter(row => !row.is_group && (!approval || requests.has(row.code)))
			.map(row => ({
				value: row.code,
				label: frappe.utils.escape_html(row.code),
				description: frappe.utils.escape_html(row.arabic_name),
			}));
		apply(options, requests);
	}

	return {
		refresh: loadCodes,
		setup(frm) {
			frm.set_query("profile", () => profileQuery(frm.doc));
			frm.set_query("department", () => ({
				filters: {disabled: 0, is_group: 0, ...(frm.doc.company ? {company: frm.doc.company} : {})},
			}));
			if (frm.doctype === "EQAC Appropriation") {
				frm.set_query("proposal", () => ({filters: filters(frm.doc, proposalScope)}));
			} else {
				frm.set_query("project", "lines", () => ({
					filters: {company: frm.doc.company, status: "Open", is_active: "Yes"},
				}));
			}
		},
		company: frm => scopeChanged(frm, "company"),
		fiscal_year: frm => scopeChanged(frm, "fiscal_year"),
		department: frm => scopeChanged(frm, "department"),
		async profile(frm) {
			await fetchScope(frm, "profile");
			await scopeChanged(frm, "profile");
			if (!filling.has(frm.doc)) await loadCodes(frm);
		},
		async proposal(frm) {
			const doc = frm.doc;
			await fetchScope(frm, "proposal");
			await loadCodes(frm);
			// Changing the proposal must not leave amounts from the old source on screen.
			if (frm.doc !== doc || doc.docstatus !== 0) return;
			for (const row of doc.lines || []) {
				if (row.code) await frm.script_manager.trigger("code", row.doctype, row.name);
			}
		},
		effective_date: frm => fetchScope(frm, "profile"),
	};
}
