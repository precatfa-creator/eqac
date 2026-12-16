# Arabic print formats

## Collection receipt

The proposed سند قبض داخلي format ships as EQAC Collection Receipt for EQAC Revenue Receipt. The source is in eqac/eqac/print_format/eqac_collection_receipt. It uses the standard Frappe Jinja renderer and optional letterhead. Deploy only through the authorized app update process.

1. In an isolated site, select a receipt linked to an assessment and a submitted LYD customer payment.
2. Open Print and choose سند قبض داخلي. Check the entity, collection date, fiscal year, customer, location and officer against the receipt. Compare the three decimal amount with the linked payment. The internal reference identifies the receipt record. It does not certify authenticity.
3. Check the draft, submitted and cancelled labels. Frappe print settings determine draft and cancellation availability. Read permission can allow printing even without a separate Print grant. The format introduces no extra grant. Keep distribution subject to the entity’s disclosure policy.
4. Review the payment and assessment references and any amendment reference before signing. Blank signature lines carry no electronic approval.

The automated renderer test uses separate document instances for draft preview and submission. Frappe marks a rendered document in_print and suppresses subsequent saves on that instance. Test print options are passed directly to the renderer without changing site settings.

Pending checks include PDF pagination and typography, long references, approved letterhead and signature requirements, number spelling, approval history, print audit and verification controls. The official sample and legal approval are outstanding. This is an engineering checklist. Final Arabic training material follows acceptance.

## Repeatable checks

Run `node scripts/check_receipt.cjs` from apps/eqac with Playwright available via NODE_PATH, Chrome installed and pdfinfo on PATH. The synthetic standalone template check covers one A4 page in Chrome with 130-character identifiers, escaping of customer markup, computed RTL and a three-decimal LYD amount. Frappe HTML rendering is covered separately in test_revenue_receipts. Server checks below cover synthetic one-page documents. Visual acceptance is still pending.

[Arabic print flow](diagrams/receipt-print.html)

## Budget proposal and annual appropriation

The EQAC Proposed Budget and EQAC Annual Appropriation formats share eqac/templates/eqac_budget_print.html. The former shows line justifications and requested LYD amounts. It explicitly grants no spending authority. The latter presents requested and approved amounts alongside each other and references the issuing authority, decision and proposal. It excludes private attachment URLs. Both display document state separately from the amounts.

## Server PDF verification

From an isolated lab root after EQAC sync, point the test process at the loopback asset server for the same bench version. The port below corresponds to the isolated preview. Use patched wkhtmltopdf and Poppler pdftotext.

```sh
env/bin/python apps/eqac/scripts/test_public_finance.py test-clean.local --pdf-port 18476
env/bin/python apps/eqac/scripts/test_public_finance.py test-hr.local --pdf-port 18476
```

The runner requires the disposable site marker for this option. It sets the local host only in process memory and uses sites as its working directory to resolve assets.json. It generates PDFs in memory with frappe.get_print, checks A4 dimensions and a single page for the short fixtures, normalizes Arabic glyphs in extracted text, and checks IDs and totals. It requires all three format names before declaring success. This does not cover production letterheads, approved form layouts, long multi-page budgets, or visual approval of Arabic glyph placement.
