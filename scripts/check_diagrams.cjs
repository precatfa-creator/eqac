// Run from apps/eqac with Playwright installed or exposed through NODE_PATH.
const { chromium } = require("playwright");
const fs = require("node:fs");
const path = require("node:path");
const { pathToFileURL } = require("node:url");

(async () => {
	const folder = path.resolve("docs/public_finance/diagrams");
	const browser = await chromium.launch({
		executablePath: process.env.CHROME_PATH || "/usr/bin/google-chrome",
	});
	try {
		for (const width of [390, 900]) {
			const page = await browser.newPage({ viewport: { width, height: 800 } });
			for (const file of fs.readdirSync(folder).filter((name) => name.endsWith(".html"))) {
				await page.goto(pathToFileURL(path.join(folder, file)).href);
				const failures = await page.evaluate(async () => {
					await document.fonts.ready;
					const issues = [];
					if (document.documentElement.dir !== "rtl") issues.push("direction");
					if (document.documentElement.scrollWidth > innerWidth) issues.push("overflow");
					for (const svg of document.querySelectorAll("svg")) {
						const box = svg.viewBox.baseVal;
						if (!svg.querySelector("desc") || !svg.querySelector("title")) issues.push("description");
						for (const label of svg.querySelectorAll("text")) {
							const {x, y, width, height} = label.getBBox();
							if (x < 0 || y < 0 || x+width > box.width || y+height > box.height) {
								issues.push(label.textContent);
							}
							for (const rect of svg.querySelectorAll("rect")) {
								const bounds = rect.getBBox();
								const centered = Math.abs(x+width/2 - bounds.x - bounds.width/2) < 3;
								if (centered && y >= bounds.y && y < bounds.y + bounds.height && width > bounds.width - 6) {
									issues.push(label.textContent);
								}
							}
						}
					}
					return issues;
				});
				console.log(width, file, failures.length ? failures : "PASS");
				if (failures.length) process.exitCode = 1;
			}
			await page.close();
		}
	} finally {
		await browser.close();
	}
})();
