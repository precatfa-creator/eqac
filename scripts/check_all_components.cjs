// Chrome sweep of every EQAC component: branding, apps screen, sidebar links, every
// DocType list and new form, every report and print format. Run from the lab root.
const {chromium} = require("playwright");
const fs = require("node:fs");
const assert = require("node:assert/strict");
const base = process.env.BASE || "http://127.0.0.1:18476";
const shots = process.env.SHOTS;
const ICON = "/assets/eqac/images/qaa/qaa-icon.png";
const path = require("node:path");
const app = path.join(__dirname, "..", "eqac", "eqac");
const specs = kind => fs.readdirSync(path.join(app, kind)).filter(d => fs.existsSync(path.join(app, kind, d, d + ".json")))
	.map(d => JSON.parse(fs.readFileSync(path.join(app, kind, d, d + ".json"), "utf8")));

(async () => {
	const browser = await chromium.launch({executablePath: process.env.CHROME_PATH || "/usr/bin/google-chrome"});
	const failures = [];
	const fail = (where, what) => { failures.push(`${where}: ${what}`); console.log(`FAIL ${where}: ${what}`); };
	try {
		const context = await browser.newContext({viewport: {width: 1366, height: 820}});
		const page = await context.newPage();
		page.setDefaultTimeout(60000);
		let where = "start";
		page.on("pageerror", e => fail(where, "JS " + e.message.split("\n")[0]));
		page.on("response", async r => {
			if (!r.url().startsWith(base) || r.status() < 500) return;
			fail(where, `HTTP ${r.status()} ${r.url().replace(base, "")}`);
		});
		const shot = async name => shots && page.screenshot({path: `${shots}/${name}.png`});
		const settle = async () => {
			await page.evaluate(() => window.frappe?.after_ajax?.());
			await page.waitForTimeout(400);
		};
		const imageOk = sel => page.evaluate(sel => {
			const img = document.querySelector(sel);
			return img ? {src: img.getAttribute("src"), ok: img.complete && img.naturalWidth > 0} : null;
		}, sel);

		// Branding while logged out.
		where = "login";
		await page.goto(base + "/login", {waitUntil: "networkidle"});
		const loginLogo = await imageOk("img.app-logo");
		assert.ok(loginLogo && loginLogo.src.endsWith(ICON) && loginLogo.ok, JSON.stringify(loginLogo));
		const favicon = await page.evaluate(() => [...document.querySelectorAll("link[rel*=icon]")].map(l => l.getAttribute("href")));
		assert.ok(favicon.length && favicon.every(h => h.endsWith(ICON)), favicon.join());
		await shot("login");
		console.log("PASS login logo and favicon");

		const login = await page.request.post(base + "/api/method/login", {
			form: {usr: "preview@example.com", pwd: fs.readFileSync("preview-password", "utf8").trim()},
		});
		assert.equal(login.status(), 200);

		// Desk: favicon, sidebar logo, app entry.
		where = "desk";
		await page.goto(base + "/desk/eqac/public-financial-management", {waitUntil: "domcontentloaded"});
		await page.waitForFunction(() => window.frappe && frappe.boot && document.body.innerText.includes("إعدادات المالية"));
		await settle();
		const desk = await page.evaluate(icon => ({
			favicon: [...document.querySelectorAll("link[rel*=icon]")].map(l => l.getAttribute("href")),
			bootLogo: frappe.boot.app_logo_url,
			app: (frappe.boot.app_data || []).find(a => a.app_name === "eqac"),
			logos: [...document.querySelectorAll("img")].filter(i => (i.getAttribute("src") || "").endsWith(icon))
				.map(i => i.complete && i.naturalWidth > 0),
		}), ICON);
		assert.ok(desk.favicon.every(h => h.endsWith(ICON)), desk.favicon.join());
		assert.ok(desk.bootLogo.endsWith(ICON), desk.bootLogo);
		assert.ok(desk.app && desk.app.app_logo_url.endsWith(ICON) && desk.app.on_apps_screen, JSON.stringify(desk.app));
		assert.ok(desk.logos.length && desk.logos.every(Boolean), "logo images on desk: " + desk.logos);
		await shot("workspace");
		console.log(`PASS desk favicon, boot logo, app entry, ${desk.logos.length} logo image(s) loaded`);

		where = "apps screen";
		await page.goto(base + "/desk", {waitUntil: "domcontentloaded"});
		await settle();
		const apps = await page.evaluate(icon => [...document.querySelectorAll("img")]
			.filter(i => (i.getAttribute("src") || "").endsWith(icon)).map(i => i.complete && i.naturalWidth > 0), ICON);
		await shot("apps");
		if (apps.length && apps.every(Boolean)) console.log("PASS /desk shows the QAA app icon");
		else fail(where, "QAA app icon not shown on /desk");

		// Every sidebar link.
		where = "sidebar";
		await page.goto(base + "/desk/eqac/public-financial-management", {waitUntil: "domcontentloaded"});
		await page.waitForFunction(() => document.body.innerText.includes("إعدادات المالية"));
		const links = await page.evaluate(() => [...document.querySelectorAll(".body-sidebar a[href]")].map(a => ({label: a.innerText.trim(), href: a.getAttribute("href")})));
		const hrefs = [...new Set(links.map(l => l.href).filter(h => h && h.startsWith("/")))];
		assert.equal(hrefs.length, 22);
		for (const href of hrefs) {
			where = "sidebar " + href;
			const res = await page.goto(base + href, {waitUntil: "domcontentloaded"});
			if (!res || res.status() >= 400) fail(where, "status " + (res && res.status()));
			await settle();
		}
		console.log(`PASS ${hrefs.length} sidebar links opened`);

		// Every DocType: list view and new form.
		await page.goto(base + "/desk/eqac/public-financial-management", {waitUntil: "domcontentloaded"});
		await page.waitForFunction(() => window.frappe && frappe.boot);
		const roles = await page.evaluate(() => frappe.user_roles);
		const doctypes = specs("doctype").filter(d => !d.istable && d.permissions.some(
			p => p.read && roles.includes(p.role)
		));
		for (const {name, issingle, fields} of doctypes) {
			const slug = name.toLowerCase().replace(/ /g, "-");
			for (const [kind, route] of issingle ? [["form", slug]] : [["list", slug], ["new", slug + "/new"]]) {
				where = `${name} ${kind}`;
				await page.goto(`${base}/desk/eqac/${route}`, {waitUntil: "domcontentloaded"});
				await page.waitForFunction(() => document.querySelector(".page-head .page-title"), null, {timeout: 30000})
					.catch(() => fail(where, "page title never rendered"));
				await settle();
				if (kind === "list") {
					await page.waitForFunction(dt => window.cur_list?.doctype === dt, name);
					const rendered = await page.evaluate(() => ({
						filters: [...document.querySelectorAll(".standard-filter-section input[data-fieldname], .standard-filter-section select[data-fieldname]")]
							.map(el => el.dataset.fieldname),
						columns: cur_list.columns.map(c => c.df?.fieldname).filter(Boolean),
					}));
					for (const field of fields) {
						if (field.in_standard_filter) assert.ok(rendered.filters.includes(field.fieldname), where + " filter " + field.fieldname);
						if (field.in_list_view) assert.ok(rendered.columns.includes(field.fieldname), where + " column " + field.fieldname);
					}
				} else {
					await page.waitForFunction(dt => window.cur_frm?.doctype === dt, name);
					const layout = await page.evaluate(() => ({
						headings: [...document.querySelectorAll(".form-section .section-head")].filter(el => el.offsetWidth)
							.map(el => el.innerText.trim()).filter(Boolean),
						columns: [...document.querySelectorAll(".form-section")].some(el => el.offsetWidth && el.querySelectorAll(".form-column").length > 1),
						grid: [...document.querySelectorAll(".grid-heading-row [data-fieldname]")].map(el => el.dataset.fieldname),
					}));
					assert.ok(layout.headings.length && layout.headings.every(t => /[\u0600-\u06ff]/.test(t)), where + JSON.stringify(layout));
					assert.ok(layout.columns, where + " columns");
					for (const table of fields.filter(f => f.fieldtype === "Table")) {
						const child = specs("doctype").find(d => d.name === table.options);
						for (const field of child.fields.filter(f => f.in_list_view)) {
							assert.ok(layout.grid.includes(field.fieldname), where + " grid " + field.fieldname);
						}
					}
				}
				const state = await page.evaluate(() => ({
					title: document.querySelector(".page-head .page-title")?.innerText.trim(),
					dialog: [...document.querySelectorAll(".modal.show .modal-body")].map(d => d.innerText.trim()).join(" | "),
					english: [...document.querySelectorAll(".frappe-control:not(.hide-control) .control-label, .list-row-head .list-row-col span")]
						.filter(e => e.offsetParent).map(e => e.innerText.trim()).filter(t => /^[A-Za-z][A-Za-z ]+$/.test(t)),
				}));
				if (state.dialog) fail(where, "dialog: " + state.dialog.slice(0, 160));
				if (state.english.length) fail(where, "English labels: " + [...new Set(state.english)].join(", "));
				await shot(`${slug}-${kind}`);
				console.log(`ok ${where}: ${state.title}`);
				await page.keyboard.press("Escape");
			}
		}

		// Every report.
		const reports = specs("report").map(r => r.name);
		for (const name of reports) {
			where = `report ${name}`;
			await page.goto(`${base}/desk/eqac/query-report/${encodeURIComponent(name)}`, {waitUntil: "domcontentloaded"});
			await page.waitForFunction(() => document.querySelector(".page-head .page-title"));
			await settle();
			await shot("report-" + name.toLowerCase().replace(/ /g, "-"));
			console.log(`ok ${where}: ${await page.locator(".page-head .page-title").first().innerText()}`);
		}

		// Every print format against its latest document, when one exists.
		const formats = specs("print_format");
		const printPage = await page.context().newPage();
		for (const {name, doc_type} of formats) {
			where = `print ${name}`;
			const docs = await page.evaluate(dt => frappe.xcall("frappe.client.get_list", {doctype: dt, fields: ["name"], limit_page_length: 1}), doc_type);
			if (!docs.length) { console.log(`skip ${where}: no ${doc_type} record`); continue; }
			const url = `${base}/printview?doctype=${encodeURIComponent(doc_type)}&name=${encodeURIComponent(docs[0].name)}&format=${encodeURIComponent(name)}&_lang=ar`;
			const res = await printPage.goto(url, {waitUntil: "load"});
			const text = await printPage.evaluate(() => document.body.innerText);
			if (res.status() !== 200 || /Traceback|Error/.test(text)) fail(where, `status ${res.status()}`);
			if (shots) await printPage.screenshot({path: shots + "/print-" + name.toLowerCase().replace(/ /g, "-") + ".png"});
			console.log(`ok ${where}: ${docs[0].name}`);
		}

		console.log(`\n${doctypes.length} DocTypes, ${reports.length} reports, ${formats.length} print formats, ${hrefs.length} sidebar links`);
	} finally {
		await browser.close();
	}
	if (failures.length) {
		console.log(`\n${failures.length} FAILURE(S)`);
		process.exit(1);
	}
	console.log("ALL PASS");
})().catch(e => { console.error(e); process.exit(1); });
