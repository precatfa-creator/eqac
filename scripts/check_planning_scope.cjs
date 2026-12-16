// Run from the seeded disposable preview. Only unsaved drafts are used.
const {chromium} = require("playwright");
const fs = require("node:fs");
const assert = require("node:assert/strict");
(async () => {
	const base = "http://127.0.0.1:18476";
	const browser = await chromium.launch({executablePath: process.env.CHROME_PATH || "/usr/bin/google-chrome"});
	try {
		const page = await browser.newPage();
		page.on("pageerror", error => console.error(error.message));
		const login = await page.request.post(base + "/api/method/login", {
			form: {usr: "preview@example.com", pwd: fs.readFileSync("preview-password", "utf8").trim()},
		});
		assert.equal(login.status(), 200);
		for (const [dt, slug] of [["EQAC Budget Proposal","eqac-budget-proposal"], ["EQAC Appropriation","eqac-appropriation"]]) {
			await page.goto(base + "/desk/eqac/" + slug + "/new", {waitUntil: "domcontentloaded"});
			await page.waitForFunction(name => window.cur_frm?.doctype === name && cur_frm.is_new() && cur_frm.fields_dict.profile.get_query, dt);
			const result = await page.evaluate(async () => {
				const frm = cur_frm;
				const [proposal] = await frappe.db.get_list("EQAC Budget Proposal", {
					fields: ["name","profile","company","department","fiscal_year","effective_date"],
					filters: {docstatus: 1, fiscal_year: "2025"},
				});
				const isApproval = frm.doctype === "EQAC Appropriation";
				await frm.set_value({company:null, fiscal_year:null, department:null, effective_date:null});
				if (isApproval) await frm.set_value("proposal", proposal.name);
				else await frm.set_value("profile", proposal.profile);
				const fields = ["company","fiscal_year","profile",...(isApproval ? ["department"] : [])];
				const fetched = fields.every(key => frm.doc[key] === proposal[key]);
				const dateBlank = !frm.doc.effective_date;
				await frm.set_value("effective_date", proposal.effective_date);
				const filters = frm.fields_dict.profile.get_query().filters;
				const matches = await frappe.db.get_list("EQAC Finance Profile", {filters});
				const valid = matches.some(row => row.name === proposal.profile);
				await frm.set_value("fiscal_year", null);
				const unlinked = !frm.doc.profile && !frm.doc.proposal && frm.doc.company === proposal.company;
				await frm.set_value("profile", proposal.profile);
				const restored = frm.doc.fiscal_year === proposal.fiscal_year;
				if (isApproval) await frm.set_value("proposal", proposal.name);
				if (!frm.doc.lines.length) frm.add_child("lines");
				frm.refresh_field("lines");
				return {unlinked, restored, fetched, dateBlank, valid,  submitted: filters.docstatus, scoped: filters.company === proposal.company && filters.fiscal_year === proposal.fiscal_year};
			});
			assert.deepEqual(result, {unlinked:true,restored:true,fetched:true,dateBlank:true,valid:true,submitted:1,scoped:true});
			const grid = page.locator('.frappe-control[data-fieldname="lines"]:visible').first();
			await grid.locator('.grid-row .grid-static-col[data-fieldname="code"]').first().click({timeout:5000});
			const input = grid.locator('input[data-fieldname="code"]:visible').first();
			await input.fill("بند", {timeout:5000});
			const choices = grid.locator(".awesomplete li:visible");
			await choices.first().waitFor({timeout:5000});
			assert.equal(await choices.count(), 10);
			await input.fill("DEMO-1-A");
			await choices.first().click();
			await page.waitForFunction(() => cur_frm.doc.lines[0].code === "DEMO-1-A", null, {timeout:5000});
			if (dt === "EQAC Appropriation") {
				await page.waitForFunction(() => cur_frm.doc.lines[0].requested === 1250, null, {timeout:5000});
			}
			assert.ok(await page.evaluate(async () => {
				await cur_frm.set_value("effective_date", "2099-01-01");
				return !cur_frm.doc.profile && !cur_frm.doc.proposal && !cur_frm.doc.lines[0].requested && !cur_frm.fields_dict.lines.grid.get_docfield("code").options?.length;
			}));
			console.log("PASS", dt);
		}
	} finally {
		await browser.close();
	}
})();
