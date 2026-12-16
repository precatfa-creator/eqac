// Run from the disposable lab root after seeding. Credentials stay local.
const {chromium} = require("playwright");
const fs = require("node:fs");
const assert = require("node:assert/strict");
(async () => {
	const base = "http://127.0.0.1:18476";
	const browser = await chromium.launch({executablePath: process.env.CHROME_PATH || "/usr/bin/google-chrome"});
	try {
		const page = await browser.newPage();
		page.setDefaultTimeout(90000);
		const login = await page.request.post(base+"/api/method/login", {
			form: {usr:"preview@example.com", pwd:fs.readFileSync("preview-password","utf8").trim()},
		});
		assert.equal(login.status(),200);
		await page.goto(base+"/desk/eqac/public-financial-management",{waitUntil:"domcontentloaded"});
		await page.getByText("الموقف المالي حسب الأبواب",{exact:true}).last().waitFor();
		await page.waitForFunction(()=>document.body.innerText.includes("إعدادات المالية"));
		const state = await page.evaluate(()=>({
			rtl:getComputedStyle(document.body).direction,
			dock:!!document.querySelector(".dock"),
			text:document.body.innerText,
		}));
		assert.equal(state.rtl,"rtl");
		assert.ok(state.dock);
		for (const label of ["المالية","الميزانية وتنفيذها","الإيرادات والتحصيل","الخزانة والضمانات","إعدادات المالية","ميزانية المشروع متعدد السنوات","المشروعات متعددة السنوات"]) {
			assert.ok(state.text.includes(label),label);
		}
		assert.ok(!state.text.includes("المالية الحكومية"));
		console.log("PASS Arabic RTL workspace and dock");
		const sidebar = page.locator(".body-sidebar");
		assert.equal(await sidebar.locator("a[href='/desk/eqac/public-financial-management']").count(), 0);
		const groups = ["تقارير", "المشروعات التنموية", "الإيرادات والتحصيل", "الخزانة والضمانات", "إعدادات المالية", "المساعد والبوابات"];
		for (const group of groups) await sidebar.getByText(group, {exact:true}).click();
		for (const url of ["/ai_chat", "/results"]) assert.equal(await sidebar.locator(`a[href="${url}"]`).getAttribute("target"), "_blank");
		assert.equal(await sidebar.locator("a[href*=eqac-ai-settings], a[href*=eqac-result-portal-settings]").count(), 0);
		const sidebarLabels = sidebar.locator(".sidebar-item-container .sidebar-item-label:visible");
		await page.waitForFunction(() => [...document.querySelectorAll(".body-sidebar .sidebar-item-container .sidebar-item-label")]
			.filter(el => el.offsetWidth).length === 28);
		await sidebar.getByText("ميزانيات المشروعات", {exact:true}).waitFor();
		await page.evaluate(() => document.fonts.ready);
		const clipped = await sidebarLabels.evaluateAll(nodes => nodes.filter(n => n.scrollWidth > n.clientWidth).map(n => n.innerText));
		assert.deepEqual(clipped, []);
		assert.ok(await page.evaluate(() => [...document.fonts].some(f => f.family === "Tajawal" && f.status === "loaded")));
		for (const group of groups) await sidebar.getByText(group, {exact:true}).click();
		await sidebar.getByText("ميزانيات المشروعات", {exact:true}).waitFor({state:"hidden"});
		console.log("PASS Tajawal, six collapsible groups and 28 unclipped Arabic labels");
		const report="EQAC Chapter Position";
		const response = page.waitForResponse(r=>r.url().includes("query_report.run"));
		await page.evaluate(report=>{
			frappe.route_options={company:"جهة تجريبية",fiscal_year:"2026",as_of:"2026-12-16"};
			return frappe.set_route("query-report",report);
		},report);
		const result = await response;
		assert.equal(result.status(),200);
		const row = (await result.json()).message.result[0];
		assert.equal(Number(row.original),10000);
		assert.equal(Number(row.available),10000);
		assert.equal(row.chapter,"غير مسند إلى باب");
		console.log("PASS chapter position with unassigned training allocation");
		const explorer = page.waitForResponse(r=>r.url().includes("query_report.run") && decodeURIComponent(r.url()).includes("EQAC Budget Explorer"));
		await page.evaluate(()=>{
			frappe.route_options={company:"جهة تجريبية",fiscal_year:"2025",as_of:"2025-12-31"};
			return frappe.set_route("query-report","EQAC Budget Explorer");
		});
		const treeResponse=await explorer;
		assert.equal(treeResponse.status(),200);
		const data=(await treeResponse.json()).message.result;
		assert.equal(data.length,20);
		for (const [depth,count] of [[0,5],[1,5],[2,10]]) {
			const rows=data.filter(r=>r.indent===depth);
			assert.equal(rows.length,count);
			assert.equal(rows.reduce((total,r)=>total+Number(r.original),0),22500);
		}
		await page.waitForFunction(()=>frappe.query_report?.report_name==="EQAC Budget Explorer" && frappe.query_report?.filters?.some(f=>f.df.fieldname==="project"));
		const labels = await page.evaluate(()=>Object.fromEntries(frappe.query_report.filters.map(f=>[f.df.fieldname,f.df.label])));
		assert.equal(labels.project,"المشروع التنموي");
		assert.equal(labels.funding_source,"مصدر التمويل");
		console.log("PASS Arabic project and funding filters");
		const collapse=page.locator('[data-action="collapse_all_rows"]:visible');
		const expand=page.locator('[data-action="expand_all_rows"]:visible');
		await collapse.click({timeout:15000});
		await expand.click({timeout:15000});
		await page.waitForFunction(()=>frappe.query_report.$tree_footer.find("#tree-level").val()==="3",null,{timeout:10000});
		console.log("PASS explorer five chapters, 20 rows, 22500 LYD, collapse and expand");
		await page.evaluate(()=>frappe.new_doc("EQAC Finance Profile"));
		await page.getByText("إضافة أبواب الميزانية",{exact:true}).first().click();
		const modal=page.locator(".modal.show").last();
		for (const [index,label] of ["الأول","الثاني","الثالث","الرابع","الخامس"].entries()) {
			assert.ok((await modal.innerText()).includes("الباب "+label));
			if (index===0 || index===4) await modal.locator('input[data-fieldname="chapter_'+index+'"]').fill("TEST-"+index);
		}
		await modal.getByRole("button",{name:"إضافة أبواب الميزانية"}).click({timeout:8000});
		await page.waitForFunction(()=>cur_frm.doc.classifications?.length===2 && cur_frm.is_new(),null,{timeout:8000});
		const codes=await page.evaluate(()=>cur_frm.doc.classifications.map(r=>[r.code,r.is_group]));
		assert.deepEqual(codes,[["TEST-0",1],["TEST-4",1]]);
		console.log("PASS five reference labels, selective addition to unsaved draft");
		const multiyear = page.waitForResponse(r=>r.url().includes("query_report.run") && decodeURIComponent(r.url()).includes("EQAC Multiyear Projects"));
		await page.evaluate(()=>{
			frappe.route_options={company:"جهة تجريبية",fiscal_year:"2026",as_of:"2026-12-16"};
			return frappe.set_route("query-report","EQAC Multiyear Projects");
		});
		const projects=await multiyear;
		assert.equal(projects.status(),200);
		const columns=(await projects.json()).message.columns.map(c=>c.label);
		for (const label of ["التكلفة الإجمالية المعتمدة","مخصص السنة الحالية","احتياجات السنوات القادمة","نسبة الإنجاز الفعلي","نسبة الإنجاز المالي"]) {
			assert.ok(columns.includes(label),label);
		}
		await page.evaluate(()=>frappe.new_doc("EQAC Project Budget"));
		await page.waitForFunction(()=>cur_frm?.doctype==="EQAC Project Budget");
		const form=await page.evaluate(()=>[getComputedStyle(document.body).direction,cur_frm.fields_dict.total_cost.df.label,cur_frm.fields_dict.schedule.df.label,document.body.innerText]);
		assert.equal(form[0],"rtl");
		assert.ok(form[3].includes("التكلفة الإجمالية المعتمدة"));
		assert.ok(form[3].includes("السقوف السنوية"));
		console.log("PASS Arabic multi-year project report and budget form");
		await page.evaluate(()=>frappe.set_route("eqac","public-financial-management"));
		const manualLink=page.getByText("دليل المستخدم",{exact:true}).last();
		await manualLink.waitFor();
		const [manual]=await Promise.all([page.context().waitForEvent("page"),manualLink.click()]).catch(async()=>[page]);
		await manual.waitForLoadState("load");
		assert.ok(manual.url().endsWith("/assets/eqac/manual/index.html"),manual.url());
		const doc=await manual.evaluate(()=>({
			rtl:getComputedStyle(document.body).direction,
			title:document.querySelector("h1").innerText,
			broken:[...document.images].filter(i=>!i.complete||!i.naturalWidth).map(i=>i.getAttribute("src")),
			images:document.images.length,
			links:[...document.querySelectorAll('a[href^="diagrams/"]')].map(a=>a.getAttribute("href")),
		}));
		assert.equal(doc.rtl,"rtl");
		assert.equal(doc.title,"دليل المستخدم لنظام المالية");
		assert.deepEqual(doc.broken,[]);
		assert.equal(doc.images,18);
		await manual.getByText("المالية · الإصدار الثاني",{exact:true}).waitFor();
		for (const link of new Set(doc.links)) {
			assert.equal((await manual.request.get(base+"/assets/eqac/manual/"+link)).status(),200,link);
		}
		if (manual!==page) await manual.close();
		console.log("PASS Arabic user manual opens from workspace with all images and diagrams");
	} finally {
		await browser.close();
	}
})();
