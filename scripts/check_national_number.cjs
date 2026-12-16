// Run against the disposable results portal. Intercept OTP requests before delivery.
const {chromium} = require("playwright");
const assert = require("node:assert/strict");
(async () => {
	const browser = await chromium.launch({executablePath: process.env.CHROME_PATH || "/usr/bin/google-chrome"});
	try {
		const page = await browser.newPage();
		const sent = [];
		await page.route("**/eqac.www.results.request_otp", route => {
			sent.push(route.request().postDataJSON().value);
			return route.fulfill({status: 400, json: {}});
		});
		await page.goto("http://127.0.0.1:18476/results");
		await page.click('[data-method="national"]');
		const submit = async value => {
			await page.fill("#registration", value);
			await page.click("#lookupBtn");
			await page.waitForSelector("#lookupError:visible", {timeout: 3000});
		};
		for (const value of ["", "12345678901", "1234567890123", "023456789012", "323456789012",
			"12345678901x", "123 456789012", "123456789012 "]) {
			await submit(value);
			assert.match(await page.innerText("#lookupError"), /12.*1 أو 2/);
		}
		assert.equal(sent.length, 0);
		for (const value of ["123456789012", "223456789012", "١٢٣٤٥٦٧٨٩٠١٢", "۲۲۳۴۵۶۷۸۹۰۱۲"]) await submit(value);
		assert.deepEqual(sent, ["123456789012", "223456789012", "123456789012", "223456789012"]);
		console.log("PASS national number validation and digit normalization");
	} finally {
		await browser.close();
	}
})();
