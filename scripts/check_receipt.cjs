// From apps/eqac, use the bench Python and a local Playwright installation.
const { chromium } = require("playwright");
const { execFileSync } = require("node:child_process");
const assert = require("node:assert/strict");

const html = execFileSync(require("node:path").resolve("../../env/bin/python"), ["-c", `
from jinja2 import Environment, FileSystemLoader
template = Environment(loader=FileSystemLoader("eqac/eqac/print_format/eqac_collection_receipt")).get_template("eqac_collection_receipt.html")
print(template.render(doc=dict(company="جهة تجريبية", receipt_number="R-"+"A"*130, docstatus=1,
    fiscal_year="2096", collected_on="2096-01-20", customer="<script>invalid</script>", location="طرابلس",
    officer="موظف", assessment="A"*140, payment_entry="PE-0001", name="RR-0001",
    amended_from="RR-0000", collected=1234567.891)))
`], { encoding: "utf8" });

(async () => {
	const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || "/usr/bin/google-chrome" });
	try {
		const page = await browser.newPage({ viewport: { width: 680, height: 1000 } });
		await page.emulateMedia({ media: "print" });
		await page.setContent(html);
		assert.equal(await page.locator("script").count(), 0);
		assert.match(await page.innerText("section"), /1٬234٬567٫891/);
		assert.equal(await page.evaluate(() => getComputedStyle(document.querySelector("section")).direction), "rtl");
		assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
		const pdf = await page.pdf({ format: "A4", margin: { top: "15mm", bottom: "15mm", left: "15mm", right: "15mm" } });
		const info = execFileSync("pdfinfo", ["-"], { input: pdf, encoding: "utf8" });
		assert.match(info, /Pages:\s+1\b/);
		console.log("PASS Chrome A4 single page, long references, escaping, RTL and LYD precision");
	} finally {
		await browser.close();
	}
})();
