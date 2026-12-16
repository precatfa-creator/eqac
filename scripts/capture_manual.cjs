// Capture user manual screenshots from the disposable lab preview (synthetic data only).
// Run from the lab root: NODE_PATH=... node apps/eqac/scripts/capture_manual.cjs
const {chromium} = require("playwright");
const fs = require("node:fs");
const path = require("node:path");
const base = "http://127.0.0.1:18476";
const out = path.join(__dirname, "..", "eqac", "public", "manual", "img");

const shots = [
	["workspace", {route: ["eqac", "public-financial-management"], wait: "الموقف المالي حسب الأبواب"}],
	["sidebar", {expand: true}],
	["list", {link: "مقترح الميزانية"}],
	["profile", {form: ["EQAC Finance Profile", "2025"]}],
	["chapters", {newForm: "EQAC Finance Profile", click: "إضافة أبواب الميزانية"}],
	["proposal", {form: ["EQAC Budget Proposal", "2025"]}],
	["appropriation", {form: ["EQAC Appropriation", "2025"]}],
	["event", {form: ["EQAC Budget Event", "TRAIN-C1"]}],
	["position", {report: "EQAC Budget Position", filters: {company: "جهة تجريبية", fiscal_year: "2025", as_of: "2025-12-31"}}],
	["chapter-position", {report: "EQAC Chapter Position", filters: {company: "جهة تجريبية", fiscal_year: "2025", as_of: "2025-12-31"}}],
	["explorer", {report: "EQAC Budget Explorer", filters: {company: "جهة تجريبية", fiscal_year: "2025", as_of: "2025-12-31"}}],
	["project-budget", {newForm: "EQAC Project Budget"}],
	["multiyear", {report: "EQAC Multiyear Projects", filters: {company: "جهة تجريبية", fiscal_year: "2025", as_of: "2025-12-31"}}],
	["assessment", {newForm: "EQAC Revenue Assessment"}],
	["receipt", {newForm: "EQAC Revenue Receipt"}],
	["reconciliation", {report: "EQAC Revenue Reconciliation", filters: {company: "جهة تجريبية", fiscal_year: "2025", as_of: "2025-12-31"}}],
	["treasury", {newForm: "EQAC Treasury Record"}],
	["exposure", {report: "EQAC Treasury Exposure", filters: {company: "جهة تجريبية"}}],
];

(async () => {
	fs.mkdirSync(out, {recursive: true});
	const browser = await chromium.launch({executablePath: process.env.CHROME_PATH || "/usr/bin/google-chrome"});
	try {
		const page = await browser.newPage({viewport: {width: 1366, height: 820}});
		page.setDefaultTimeout(60000);
		const login = await page.request.post(base + "/api/method/login", {
			form: {usr: "preview@example.com", pwd: fs.readFileSync("preview-password", "utf8").trim()},
		});
		if (login.status() !== 200) throw new Error("login failed");
		await page.goto(base + "/desk/eqac/public-financial-management", {waitUntil: "domcontentloaded"});
		await page.waitForFunction(() => window.frappe?.router && frappe.boot?.user);
		for (const [name, s] of shots) {
			if (process.argv.length > 2 && !process.argv.slice(2).includes(name)) continue;
			if (s.route) {
				await page.evaluate(r => frappe.set_route(...r), s.route);
				await page.getByText(s.wait, {exact: true}).last().waitFor();
				await page.locator(".body-sidebar").getByText("تقارير", {exact:true}).click();
				await page.locator(".body-sidebar").getByText("الموقف المالي حسب الأبواب", {exact:true}).waitFor();
			} else if (s.expand) {
				await page.setViewportSize({width:1366, height:1200});
				const sidebar = page.locator(".body-sidebar");
				for (const group of ["تقارير", "المشروعات التنموية", "الإيرادات والتحصيل", "الخزانة والضمانات", "إعدادات المالية", "المساعد والبوابات"]) {
					const item = sidebar.getByText(group, {exact:true});
					await item.waitFor();
					if (group !== "تقارير" || !(await sidebar.getByText("مستكشف الميزانية", {exact:true}).isVisible())) await item.click();
				}
				await sidebar.getByText("بوابة النتائج", {exact:true}).waitFor();
			} else if (s.link) {
				const href = await page.locator(".body-sidebar a").filter({hasText: s.link}).first().getAttribute("href");
				await page.goto(base + href, {waitUntil: "domcontentloaded"});
				if (name === "list") await page.waitForFunction(() => window.cur_list?.doctype === "EQAC Budget Proposal");
			} else if (s.form) {
				// Open the first record whose name or field values mention the hint.
				const docname = await page.evaluate(async ([dt, hint]) => {
					const rows = await frappe.db.get_list(dt, {fields: ["name"], filters: dt === "EQAC Budget Event" ? {reference: hint} : {fiscal_year: hint}, limit: 1});
					await frappe.set_route("Form", dt, rows[0].name);
					return rows[0].name;
				}, s.form);
				await page.waitForFunction(n => window.cur_frm?.docname === n, docname);
			} else if (s.newForm) {
				await page.evaluate(dt => frappe.new_doc(dt), s.newForm);
				await page.waitForFunction(dt => window.cur_frm?.doctype === dt && cur_frm.is_new(), s.newForm);
				if (s.click) {
					await page.getByText(s.click, {exact: true}).first().click();
					await page.locator(".modal.show").last().waitFor();
				}
			} else if (s.report) {
				const done = page.waitForResponse(r => r.url().includes("query_report.run") && decodeURIComponent(r.url()).includes(s.report));
				await page.evaluate(([report, filters]) => {
					frappe.route_options = filters;
					return frappe.set_route("query-report", report);
				}, [s.report, s.filters]);
				await done;
			}
			await page.evaluate(() => document.fonts.ready);
			await page.waitForFunction(() => document.readyState === "complete" && !frappe.request.ajax_count);
			await page.waitForTimeout(1800);
			await page.screenshot({path: path.join(out, name + ".png")});
			if (s.expand) await page.setViewportSize({width:1366, height:820});
			if (s.click) await page.keyboard.press("Escape");
			console.log("captured", name);
		}
	} finally {
		await browser.close();
	}
})();
