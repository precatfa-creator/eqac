# Implementation status • 2026-12-16

[Resume EQAC development — agent handoff](HANDOFF.md)

[Active completion goal and acceptance checklist](COMPLETION_GOAL.md)

## Milestone 0 • In progress

Initial read-only inventory, native spending controls and legal evidence recorded in [environment assessment](ENVIRONMENT_ASSESSMENT.md), [reuse matrix](ERPNext_REUSE_MATRIX.md) and [compliance matrix](LEGAL_COMPLIANCE_MATRIX.md). No existing files changed, DocTypes added, migrations run or hooks activated.

Next investigate reposting, jobs, effective permissions and native payment allocations. Verify gazette and annual schedules. Prepare isolated integration site before testing configuration, classification versions and account mappings for milestone 1.

## Early milestone 3 arithmetic • Isolated

Added eqac/public_finance/{__init__,budget,test_budget}.py. Uses integer minor units for a single allocation and currency. Assumes mutually exclusive stages and one release pool. Authorization is recorded separately. No bank cash inference, legal policy, persistence, locking, user permissions or spend enforcement. Never use this preview to authorize payment.

From bench root run `env/bin/python -m unittest eqac.public_finance.test_budget`. Six tests passed including unchanged available appropriation of 425,000 LYD after recognition and payment. Integration, reversal, concurrency and browser tests pending.

## Milestone 1 • Finance profile foundation • 2026-12-16

1. Declared the ERPNext dependency in eqac/hooks.py. Created eqac/eqac/doctype with EQAC Finance Profile and EQAC Budget Classification Line JSON, controllers and profile tests. Reused Company as the provisional entity and Fiscal Year and Account as native links. See [engineering walkthrough and diagrams](README.md).
2. Added eqac/translations/ar.csv. Tested runtime lookup against all current catalog rows. Translation completeness, linguistic review and Desk RTL verification remain open.
3. Built an isolated bench directory with separate MariaDB and Redis sockets. The first attempt overlapped installers and failed on a duplicate scheduled job. Discarded that result. Installed Frappe, ERPNext and EQAC sequentially on a new disposable site. Added standard account categories and Transit warehouse type to synthetic test setup because the setup wizard had not run.
4. Added scripts/test_public_finance.py. From the bench root with a disposable test-prefixed site, ERPNext and EQAC installed and allow_tests enabled, run `env/bin/python apps/eqac/scripts/test_public_finance.py test-clean.local`. The runner creates synthetic companies and a 2096 fiscal year and requests rollback. Use a fresh disposable site in case of framework commits. Twelve passed, zero skipped. Six tests cover profile lifecycle, dates, hierarchy, cycles, wrong-company accounts and Arabic catalog lookup. Six cover budget arithmetic. No migration of eqac.local.
5. Created three engineering figures in diagrams/. Diagram Design self_check and verify_geometry passed. Chrome checks at 390 and 900 pixels verified page width and label widths. The mobile figure scrolls locally. Final user portal and screenshots deferred per user direction.

Next address role and company isolation tests, organizational units, version activation and overlap controls, conditional account mappings and a workspace. Multiple snapshots can overlap today. No submitted profile authorizes spending. Legal discovery, full workflow tests, production migration and sign-off remain open.

### Milestone 1 follow-up • Publication and company access

This update supersedes the earlier note about overlapping submitted snapshots. No schema changes or deployment.

1. Updated the EQAC Finance Profile controller with submission checks and permission-aware date lookup. Company and fiscal year form the scope. Drafts and cancellations are excluded. The company lock is intentionally coarse. Measure contention and test two simultaneous submissions on independent connections before production.
2. Extended test_eqac_finance_profile.py with per-test savepoints, adjacent dates, overlap, duplicate version, cancellation, leap day, missing date and two-company access coverage. Added four messages to eqac/translations/ar.csv.
3. Ran scripts/test_public_finance.py on isolated test-clean.local. All 16 passed with no skips. A synthetic Accounts Manager with Company User Permission could see the assigned company only and could neither edit nor submit. Users without Company restrictions may see multiple companies. Verify restricted author roles and delegation separately.
4. Updated README.md and added diagrams/versions.html. Diagram Design self-check and geometry checks passed. Chrome width and label checks passed at 390 and 900 pixels.

Outstanding foundation work includes organizational units, conditional mappings, restricted maintenance roles, concurrent publication testing and the workspace. The lookup is for configuration review only. No final manual, screenshots or portal yet.

### Milestone 1 follow-up • Department mappings and preparer access

1. Inspected ERPNext Department and HRMS hooks. Reused Department and Account. Added eqac/eqac/doctype/eqac_department_mapping and extended the finance profile metadata, controller and JS link filters. Added Arabic messages and role label in eqac/translations/ar.csv.
2. Reloaded the child DocType followed by the profile on test-clean.local only. Added override resolution and validation tests. Eighteen tests passed including the original suite. Verified disabled links, duplicate combinations, non-leaf codes, foreign companies, defaults and overrides.
3. Added EQAC Finance Preparer through profile permissions. Reloaded profile metadata and tested with a synthetic restricted user. Draft insert and update succeeded. Submit and foreign company insert were denied. Final run of scripts/test_public_finance.py passed 19 tests with zero skips.
4. Added the mapping walkthrough and diagrams/mapping.html. Diagram Design self-check and geometry passed. Chrome verified widths at 390 and 900 pixels. Form script passed node --check. Desk link selection and visual RTL behavior are unverified. This site uses ERPNext without HRMS. Fresh install of the expanded schema and HRMS compatibility remain to test.

Next test concurrent submissions, the Desk form with limited master access, and the financial workspace. Company assignments remain explicit site configuration. The reviewer remains System Manager and independent approval is pending. No live accounting integration or production deployment.

### Milestone 1 • Concurrent publication and Arabic Desk

1. Added the Public Financial Management Workspace under eqac/eqac/workspace and its Arabic translation. Synced EQAC on a disposable MariaDB site only. Launched a loopback-only Desk server with existing assets and synthetic setup flags. Chrome showed المالية الحكومية and ملف الإعداد المالي in RTL for a restricted preparer.
2. The first two-session race deadlocked. InnoDB showed the publication query waiting on the other locked draft. Added eqac_profile_scope on Company, Fiscal Year and docstatus with a MariaDB index hint. A stale snapshot then raised error 1020. ProfilePublicationConflict now asks for reload. The test retries the whole request in a fresh transaction. One submission committed, one hit the overlap validation and remained draft. All 19 baseline tests passed. This is a configuration race only.
3. To reproduce on a disposable test-prefixed site set allow_tests and eqac_disposable, prepare a synthetic company and an unused fiscal year, then run env/bin/python apps/eqac/scripts/test_profile_race.py SITE COMPANY YEAR. This commits two test documents. Use a fresh scope per run.
4. Chrome found missing Fiscal Year, Account and Department search access. Added eqac.public_finance.setup.enable_preparer_lookups. Running twice created three select permissions then zero. The restricted session returned results for all three plus Company. This utility is opt-in because Frappe copies standard permissions to Custom DocPerm. Review site roles and User Permissions before invoking with bench --site TEST_SITE execute eqac.public_finance.setup.enable_preparer_lookups. Existing role rows stay unchanged. Real-time notifications were unavailable on the isolated HTTP server. No live changes.

### Milestones 2 and 3 • Planning and allocation controls

1. Added EQAC Budget Proposal, EQAC Proposal Line, EQAC Appropriation and EQAC Appropriation Line with shared validation in public_finance/planning.py. Each submitted proposal records a department request for distinct leaves on a submitted profile. The reviewer must differ from the owner. No approval amount is generated automatically. An appropriation references the proposal, copies requested figures, and records its own approved amounts, authority, reference and private attachment. The nullable unique submitted_proposal field limits each proposal to one submitted appropriation. This does not prove authenticity or legal compliance.
2. Added EQAC Budget Event and public_finance/execution.py. Posting locks the appropriation, reads current submitted events, checks remaining amounts and derives the next sequence. Uniqueness uses appropriation, code and normalized reference. A retry with the same reference is refused. Reservations and commitments share consumption, releases restore availability and reversals preserve source history. No GL, cash, bank, invoice or payment posting occurs.
3. Added EQAC Budget Position script report with company, fiscal year, cutoff date and department filters. It batches the permitted parents, verifies complete event visibility and shows the original, reserved, committed and available amounts in LYD. This is a current-scope report with a posting cutoff. Cancelled documents are excluded even for past dates. There is no full historical reconstruction yet.
4. Extended the workspace and Arabic catalog. Ran scripts/test_public_finance.py on test-clean.local. All 26 tests passed including the Frappe query report entry point. The cutoff scenario changes 75.005 LYD to 62.660 after reserving 12.345. The code supports three decimal places in LYD. The current technical cap is below one trillion LYD per document.
5. Ran scripts/test_reservation_race.py against a separate committed synthetic appropriation. Two 100 LYD requests competed for 100 LYD. One submitted, one was rejected, one event remained and available balance was zero. This proves the reservation case only. Reproduce on a disposable test-prefixed site with allow_tests and eqac_disposable enabled using SITE APPROPRIATION CODE PREPARER arguments. Use a fresh submitted line for every run. The runner commits transactions.
6. Engineering flows are in diagrams/planning.html, diagrams/execution.html and diagrams/concurrency.html. Pending work includes broader authorization policy, full preparation cycles, legal verification, integrations, organization-specific permissions, failure recovery and reporting scale tests.

### Milestone 4 • Authorization and funding notices

1. Fresh isolated test-hr.local installation with Frappe, ERPNext, HRMS and EQAC passed all 26 baseline tests. Diagram Design and Chrome width and label checks passed for all three new figures at 390 and 900 pixels.
2. Extended EQAC Budget Event with Financial Authorization and Funding Release, reference, issuing authority, funding source, expiry and private evidence. Enforced same-line source, source identity, validity and unconsumed ceiling. The initial model caps cumulative authorization at appropriation. These are engineering assumptions for testing. Authorization is cumulative issued value, not necessarily unexpired authority. Releases represent notices only. No bank or GL entries are generated.
3. Added separate report columns, Arabic translations, unit and integration tests. The updated schema on test-hr.local passed 28 tests. A 60 LYD authorization, releases of 25 and 15 and rejections for expiry, excess and source mismatch left 75.005 LYD available. Funding does not constitute confirmed cash. Evidence authenticity, payroll testing, bank confirmation and operating procedures remain outstanding.
4. Extended legal evidence with the Central Bank reporting example and procurement decisions. No mandatory regulatory controls were inferred.

### Milestones 4–5 • Adjustment, native procurement and settlement tests

1. Added same-root transfers and supplementary appropriations. A single submission projects the two transfer sides under the appropriation lock. The 29-test run verified exact totals, invalid destination, insufficient source, reversal after release and separate supplements on both sites.
2. Added opt-in Purchase Order Item and Payment Entry Reference links, native hooks in eqac/hooks.py and services in procurement.py and accounting.py. Tested idempotent setup on the two disposable sites. See ACCOUNTING_INTEGRATION.md for scope, access and rollback requirements.
3. Tested the native purchasing chain with a synthetic supplier and service. A 25 LYD order used one commitment. Mismatched amounts, duplicate use and premature release were rejected. Linked Purchase Invoice posted GL entries and moved the 25 LYD to unpaid. Added the standard Supplier Party Type and synchronized due dates in the test fixture.
4. Added payment-order reservation and independent-executor checks. A negative test caught a translation function shadowed by a loop variable. Corrected it. Rejected a missing order and rolled back to the simulated request boundary. No GL row remained. Two payments of 10 and 15 completed the order. Cancellation restored the obligation and allowed order reversal, invoice and purchase order cancellation, then commitment release.
5. The 31-test suite passed on test-hr.local and test-clean.local. The latest expense mapping and allocation edit guards passed the latter suite. The synthetic payment executor is Administrator. Restricted payment-executor permissions still need a real-user test.
6. Added three Arabic flow diagrams. All eleven files passed geometry checks. Chrome passed the three new figures at 900 and 390 pixels. No final user screenshots were collected.

### Milestone 6 • Revenue register and portable checkpoint

1. Added EQAC Revenue Assessment and EQAC Revenue Receipt, corresponding workspace links, roles, Arabic messages and a [partial collection flow](diagrams/revenue.html). An assessment records an income account and agency-supplied classification and basis. It does not book income. A receipt references an existing submitted LYD customer Payment Entry and a matching submitted assessment. No second accounting entry is created. The current design accepts one entire payment per receipt. It does not yet match deposits, confirm application to a specific receivable, enforce an official numbering series, or manage reversals of native collections automatically.
2. The first fixture failed because ERPNext requires a non-group customer category. Added leaf Customer Group and Territory fixtures. The final test recorded 30 against 80, rejected a duplicate payment and a 51 overcollection, accepted 50, cancelled the second receipt and rejected reuse of its number with altered case.
3. Formatted and linted application code and scripts with Ruff. Re-synced EQAC on both disposable sites. [ERPNext test output](evidence/erpnext.txt) and [HRMS test output](evidence/hrms.txt) both show 32 tests passed, no skips. These are the same tests in two environments. [Separate concurrency output](evidence/races.txt) records earlier runs. All twelve diagram files passed geometry checks. Revenue figure verified in Chrome at widths 390 and 900.
4. Added AGENTS.md and HANDOFF.md with navigation from the application README. scripts/export_handoff.py creates a private, verified ZIP of the allowlisted tracked and untracked app sources and documentation without changing Git state. Run it from the app root. No secrets, bench site data or database dumps are needed.

### Native goal and repeatable test infrastructure • 16 December 2026

The native Codex goal was created and returned active in this thread. The previous temporary directory disappeared across sessions. Added scripts/disposable_bench.py to build isolated sites from scratch with app sources, local Unix sockets, optional links and synthetic testing enabled. The test lab directory is private and stored outside version control. Rebuilding the HRMS variant and testing the new revenue and treasury reports are in progress.

### 2026-12-16 — Treasury, integration controls and preview

1. Added revenue reconciliation and treasury exposure with two additional Arabic engineering diagrams. Geometry and browser checks covered 14 figures at two widths. See TREASURY.md for scope.
2. Exercised HRMS employee advances and returns of 35 and 65 against 100. The first run failed on source read permission. The fixture now assigns Expense Approver instead of HR Manager using the installed HRMS permissions. Retained source permission enforcement.
3. Read-only production inspection found the app installed without EQAC finance DocTypes. Gated all five native event handlers before document access and tested absent and disabled flags. Enabled the handlers only in test process memory. Both isolated suites passed 34 tests. Production migration remains pending explicit authorization.
4. Started a separate loopback Desk preview on test-clean.local. Chrome confirmed RTL and displayed an untranslated Company shortcut. Scoped an Arabic government entity label to the workspace. The isolated development server has no realtime service. Full workflow and translation verification remain open.
5. Re-synced both disposable sites. Chrome confirmed الجهة الحكومية in RTL. Both suites passed all 34 tests again. Ruff and git diff --check passed.

### 2026-12-16 — Proposed Arabic collection receipt

1. Added standard Jinja print format EQAC Collection Receipt and its Arabic translation. Documented fields and access in PRINT_FORMATS.md. Retained Frappe permissions after confirming native read access can allow printing.
2. The first isolated test raced schema sync. Verified format presence on both databases after sync. A second test exposed suppression of saves after draft rendering. Used a fresh document for preview. The focused HRMS test then passed draft, submitted and cancelled rendering, Guest denial, cancelled print restrictions and existing duplicate and reconciliation assertions.
3. Chrome rendered one standalone A4 page with long synthetic references, escaped markup, RTL and three-decimal formatting. Added the fifteenth engineering diagram. Diagram Design self-check and geometry passed. The form remains proposed pending sample verification and acceptance.
4. Updated evidence for both full suites (34/34 each) and 30 browser diagram checks. Ruff, node syntax and git diff --check passed. Run checks sequentially on memory-constrained hosts.

### 2026-12-16 — Annual planning forms and actual server PDFs

1. Added translated standard Print Formats for proposed budget and annual appropriation, sharing one RTL template. Extended the separate planning documents test to check requested and approved values, non-authority wording and omission of private evidence links.
2. Replaced an initially recursive temporary probe with direct frappe.get_print calls. Resolved missing asset metadata by using the lab sites directory. Resolved HostNotFoundError with a process-only loopback URL for print CSS. No site setting, core code or DNS change was needed.
3. Synchronized both isolated sites. Ran the two commands in PRINT_FORMATS.md. Both passed 34 tests and explicit server PDF checks for all three formats. Updated evidence/erpnext.txt and evidence/hrms.txt. Ruff and git diff --check passed.
4. Rechecked successful preview login and RTL. A separate report request returned HTTP 417 in the lab log without its report name or inputs. Reproduce with explicit report filters and a synthetic entity. Live data and production migration remain outside this check.

### 2026-12-16 — Finance navigation and budget chapters

1. Confirmed the empty preview had no company or fiscal year. Created one isolated synthetic company and a 2026 allocation of 10,000 LYD against 12,500 requested. Budget, revenue and treasury report requests returned 200 with explicit filters. The earlier unidentified 417 was not reproduced.
2. Reviewed the v16 navigation guide and installed Dock, Sidebar, sync and ERPNext examples. Added an app Dock, module Sidebar and four grouped sets of workspace shortcuts. Kept the established route. Changed the Arabic navigation name to المالية and the company filter label to الجهة الحكومية.
3. Implemented optional selection of the five chapter names from build.md with user-supplied codes. Added a report for totals by profile, root and currency. A legacy standalone leaf stays unassigned. The first browser call used a stale module import. Restarted only the isolated preview server. The fresh report returned 10,000 LYD.
4. Fixed the report assertion to account for Frappe's array-shaped grand total. Both suites passed 35 tests including totals and Guest denial, with three server PDF checks each. The 16th Arabic engineering diagram passed Diagram Design and both browser widths. See NAVIGATION.md.
5. Recorded conditional authorization to deploy when all work passes. Production remains untouched. Financial certification, further feature work and full acceptance remain outstanding.
6. Updated browser checks to wait for workspace headers and use the accessible Arabic action. Chrome exposed an extra blank mandatory grid row. Reused only a completely empty new row and confirmed selecting the first and fifth chapters leaves exactly two unsaved groups. See evidence/navigation.txt.

### 2026-12-16 — Budget explorer

1. Added EQAC Budget Explorer to the workspace and v16 sidebar. Reused permission-filtered balances with a per-profile hierarchy, item links, search, aggregate rates and earlier cutoff comparisons. Disabled the automatic grand total to avoid summing parents with children. See BUDGET_EXPLORER.md.
2. Fixed an initial translation function shadowing error in comparison processing. Verified three-level subtotals, matching branches, separate leaf links, dates, invalid comparisons and Guest denial. Both isolated sites passed 36 tests including the three server PDF checks.
3. Created the separate 2025 training dataset with five reference chapters and ten synthetic lines. Confirmed 22,500 LYD at each of three levels and exercised Frappe collapse and expand in Chrome. The 2026 unassigned example still reconciles. The seventeenth Arabic diagram passed Diagram Design checks. Browser checks passed for all 34 figure and width combinations. Ruff, JS syntax and git diff --check passed.
4. Project attribution, funding attribution, exports, large trees and historical cancellation snapshots remain open. No production migration.

### 2026-12-16 — Project and funding attribution

1. Added optional native ERPNext Project and trimmed funding source identifier to proposal lines. The appropriation copies requested amount, project and funding source from the submitted proposal by classification code on the server. Reservations, commitments, authorizations and releases recheck the project. Transfers cannot change either dimension. Reversals skip project status checks. See PROJECTS.md.
2. With native posting enabled, Purchase Order lines matched to a project commitment must carry the approved project, and invoice lines must agree with the linked order item. A matching invoice produced an ERPNext GL entry carrying the approved project.
3. Budget position, chapter position and explorer filter by approved project and funding source before aggregation. Exact filters exclude unassigned lines; empty filters keep them visible.
4. Focused tests passed for wrong-company and inactive projects, mismatched funding sources and conflicting PO and invoice projects. After sync, both isolated sites passed 39 tests with three server PDF checks each. Chrome passed Arabic project and funding filters alongside the earlier workspace, chapter and explorer checks. The eighteenth Arabic diagram project-scope.html passed at both widths, 36 combinations in total. Ruff and git diff --check passed. Evidence updated.
5. The originating Codex thread stopped after these runs and before recording them. A later agent confirmed no source file changed after the passing runs and recorded the results from the lab logs. Multi-year project authority, contract certification, carry-forward and a funding source registry remain open. No production migration.

### 2026-12-16 — Multi-year project budgets

1. Added submittable EQAC Project Budget with child EQAC Project Budget Year, following build.md section 18. It records the approved total cost, authority, private evidence and annual ceilings for one active ERPNext Project. Ceilings must not exceed the total. Different-reviewer submission and one submitted budget per project are enforced. See PROJECTS.md.
2. Added eqac/public_finance/projects.py. Appropriation submission and supplementary appropriations on project lines lock the Project row and reject annual revised project appropriations above the year's ceiling. Because the ceilings are capped by the total cost, one per-year check enforces both the annual and the total limits. A later budget must cover existing appropriations. Cancellation is blocked while appropriations use it. Cost revisions are not supported yet.
3. Added the report EQAC Multiyear Projects (المشروعات متعددة السنوات, report 45) to the workspace and v16 sidebar. It reuses the budget position projection for each scheduled year up to the selected year. It shows total cost, appropriations to date, current year, commitments, invoiced, paid, future ceilings, unappropriated cost, and physical and financial completion. Added 20 Arabic catalog entries.
4. test_multiyear_project covers duplicate years, ceilings above the total, a year without a ceiling, appropriation and supplementary rejection at the ceiling and acceptance at exactly the ceiling, a late budget that does not cover existing use, blocked and allowed cancellation, report figures for current and later years, and Guest denial. With the ceiling check disabled the test fails. After lab sync, both isolated sites passed 40 tests plus three server PDF checks each. The browser suite added a check for the Arabic report columns and the RTL project budget form. All six browser checks passed. The 19th diagram multiyear.html passed Diagram Design self_check and geometry, and all 38 width checks passed. Ruff and git diff --check passed.
5. The lab MariaDB had stopped since the previous session. Restarted it with disposable_bench.py start and restarted the loopback preview. Contracts, certificates, variations, carry-forward and project closure remain open. No production migration.

### 2026-12-16 — Contracts (parked) and scope freeze

1. Started government contracts and contractor payment certificates: a contract register with yearly allocations (current year backed by a full unused commitment, future years only for projects with a project budget, per-year contract obligations within the project ceilings), commitment linking after submission for future rows, sequential cumulative certificates limited by contract value and committed funding to date, retention at the contract rate released by the final certificate, and report 41. Code was written but never synced or tested.
2. The user then froze the scope to the أبواب, planning, ledger, reports, navigation, manual and deployment, with everything else kept as a later plan. Moved the contract draft to docs/public_finance/parked/contracts, outside the Python package, and reverted its hooks in the event, project budget, projects, translation, workspace and sidebar files. See LATER_PLAN.md.

### 2026-12-16 — Arabic labels and user manual

1. Screenshot review and a label audit in Arabic found untranslated or wrong labels: Company stayed English, Amount read as quantity (كمية), Due Date read as «بسبب تاريخ», and the effective date fields were English. Relabelled EQAC fields only (Company to Government Entity, the event amount to Transaction Amount, the assessment due date to Payment Due Date) and added five Arabic rows. A repeat audit found no untranslated visible EQAC field label. ERPNext's own labels are unchanged.
2. Added the Arabic RTL user manual at eqac/public/manual/index.html, served at /assets/eqac/manual/index.html, with 17 sections, 16 screenshots and 11 flow diagrams, and a «دليل المستخدم» link in the workspace and sidebar. Screenshots come from the isolated preview with synthetic data (two training ledger events were committed there). scripts/capture_manual.cjs reproduces them. The manual is a public static asset and holds no live data.
3. After lab sync, both isolated sites passed 40 tests with three server PDF checks each. The browser suite passed seven checks, the new one opening the manual from the workspace and confirming RTL, 16 loaded images and every diagram link. Ruff and git diff --check passed.

### 2026-12-16 — Result inquiry portal (demo, outside the finance scope)

1. Turned docs/result-portal.html into the guest web page /results (eqac/www/results.html and results.py) with the QAA (qaa.ly) logo, favicon and navy and gold colours. The embedded fonts moved to eqac/public/fonts. The single doctype EQAC Result Portal Settings holds «Enable Demo Data» and the demo OTP recipient. With demo on, request_otp emails a six-digit code to that recipient only (never an address typed on the page), verify_otp checks it from the cache (10 minutes, 5 tries, single use, rate limited) and returns synthetic results. With demo off every lookup is refused. No student data model exists yet.
2. Verified on test-clean.local through the loopback preview with a local SMTP sink: email delivered, wrong code refused, correct code returned academic and certificate data, replay refused, demo off refused and hid the badge, browser flow from lookup through typed OTP to results. The lab site keeps a «Portal Demo Sink» email account on 127.0.0.1:2525, and the sink is stopped. The mobile header was not checked in a browser.
3. Restyled to a calm Claude-like look at the user's request: cream background, light header with the QAA gold mark (the site's full logo has a white wordmark, so it was dropped), Noto Naskh Arabic serif headings, softer shadows and a short fade for messages (off under reduced motion). Removed negative letter-spacing that broke Arabic joining and fixed the grade column, which showed «100 / 91». The flow was rechecked in the browser after the restyle.
4. Brought back the full QAA logo with its wordmark recoloured navy (the gold untouched), trimmed and shown 56 px high with its width following its own proportions (802×120, rendered 374×56). All font sizes went up by 2 px (3 px for large text), so body text is now 16 px.
5. At the user's request, demo mode now accepts any lookup value (only empty or over 2048 characters is refused) and any six-digit code. The real code is still emailed when an outgoing account exists, and the portal still works without one. Demo rate limits went to 20 code requests and 60 checks per 10 minutes per IP after the user hit the old limit of 5.

### 2026-12-16 — Deployed frozen scope to eqac.local

1. The user confirmed deployment. Read-only checks first: no pending Frappe, ERPNext or HRMS patches, no EQAC DocTypes yet, one LYD company, 95 accounts, 0 GL entries, posting flag unset.
2. Backed up with files to a private folder under the home directory (eqac-preview-backup.*). Verified gzip, both tar archives and the config JSON, recorded SHA256SUMS and copied the frozen source archive alongside.
3. Maintenance on, bench migrate (exit 0, log saved beside the backup), clear-cache, maintenance off.
4. Verified on the site: 14 EQAC DocTypes, 6 reports, 3 print formats, 6 EQAC roles, the workspace with 19 shortcuts including the manual, the v16 Sidebar (24 items) and Dock, Arabic labels, and HTTP 200 for the manual, its images and diagrams. Counts of companies, fiscal years, departments, accounts, users and GL entries are unchanged. Native posting stays off and the purchase link fields are not installed. No roles were assigned and no records were created on production.

### 2026-12-16 — AI chat portal (user request, outside the finance scope)

1. Added /ai_chat (eqac/www/ai_chat.html and ai_chat.py) for logged-in users only; guests are redirected to login. The UI is Deep Chat 2.5.1 (MIT), vendored at eqac/public/js/deep-chat with its licence and version note, so no CDN is used. The page posts to eqac.www.ai_chat.chat with the CSRF token. That method forwards to any OpenAI-compatible /chat/completions endpoint, Gemini's by default, keeping the key on the server. The client's last 20 turns are sent; text is cut to 4000 characters; client roles other than «ai» become user turns, so a browser cannot inject a system prompt. 30 requests per minute per IP. Provider failures go to the Error Log, and the user sees an Arabic message (a distinct one for 429 quota).
2. At the user's request the key lives in the single doctype EQAC AI Settings (System Manager): API Key (Password, encrypted), Model, Base URL (default https://generativelanguage.googleapis.com/v1beta/openai/) and System Prompt. The page shows a «not configured» notice until a key and model are saved. Arabic labels added to ar.csv; frappe's existing «API Key» and «Base URL» translations are reused.
3. Verified: scripts/check_ai_chat.py (run from the bench sites directory with the site name) passed on test-clean.local and eqac.local against a local fake provider. It covers role mapping, system prompt, truncation, JSON string input, empty input, unconfigured settings and 429. Settings are saved in the transaction and rolled back; eqac.local's settings were confirmed empty afterwards. A Playwright run on the lab preview (preview user, fake provider on 127.0.0.1:18477) logged in, sent two Arabic messages, received both replies with markdown bold, history carried (2 then 4 provider messages), RTL, no page or service errors and no key in the HTML. The lab settings were reset to empty and both servers stopped.
4. Deployed to eqac.local by frappe.reload_doc of EQAC AI Settings only (no migrate), then clear-cache. Guest /ai_chat returns 301 to login there. Free-tier prompts may be used by Google under its current terms; keep budget and personal data out until a paid or approved provider is set.
5. The user saved a Gemini key in EQAC AI Settings on eqac.local. The key listed models (HTTP 200). gemini-flash-latest and gemini-3.8-flash returned 503 «high demand» on the free tier; gemini-2.5-flash answered. The Model field now takes a comma-separated fallback list; the next model is tried on 429 or 5xx. check_ai_chat.py covers the fallback and passed on eqac.local, with the saved key confirmed intact afterwards. Model set to «gemini-2.5-flash, gemini-2.5-flash-lite, gemini-flash-latest» and an Arabic system prompt naming the centre (both editable). Real proxy calls answered in Arabic (2.4 s) and used history. In the user's Chrome at http://localhost:8000/ai_chat as Administrator, one Arabic question returned a three-point Arabic answer with bold and a numbered list, RTL, no console errors.
6. Restyled /ai_chat in a ChatGPT/Gemini-like layout with EQAC branding: slim header (new chat, back to desk, user initial), centred greeting with the user's first name and four suggestion cards (two on mobile; the two ending in a newline fill the input instead of sending), unboxed AI replies beside the QAA mark, soft user bubbles, pill composer with a round send button, simulated typing, scroll-to-bottom button and a disclaimer line. Markdown lists, tables, quotes and code blocks are styled. Deep Chat moves its intro child into the shadow root, so intro CSS sits in auxiliaryStyle and clicks use composedPath. Deep Chat 2.5.1 throws on submit when submit-button svg `content` is set, so its own icon is tinted instead. Playwright on the lab (fake provider, desktop 1280 and mobile 390) passed: suggestion send, streamed markdown reply, new chat reset, fill-only suggestion, mobile send, no page errors. A port-18476 preview server started by another session was reused, not stopped. Lab settings reset afterwards. Not yet re-checked in the user's browser on eqac.local after the restyle.

## Arabic Desk and sidebar

16 December 2026. EQAC supplies four OFL Tajawal weights locally. Arabic Desk body text increased from 14 to 15 px and sidebar links from 13 to 14 px. Three expanded labels clipped at 224 px. The default panel now uses 256 px capped at 85% of the viewport. Existing manual, results and chat pages share the font without the Desk size change.

```mermaid
flowchart RL
    A["واجهة المكتب بالعربية"] --> B["تنسيق المكتب وحجم النص"]
    B --> C["ملفات خط تجوال المحلية"]
    D["الدليل والنتائج والمحادثة"] --> C
    A --> E["القائمة الجانبية"]
    E --> F["خمسة أقسام قابلة للطي"]
    E --> G["روابط مباشرة"]
```

Chrome on disposable test-clean.local passed all eight navigation checks. The expanded workspace showed 26 labels with no horizontal clipping. Chrome reported Tajawal glyphs and local fonts loaded on the manual, results and chat pages. Both administrator settings forms opened separately in the disposable lab. The component checker now uses current Desk routes and breadcrumbs, selects forms for the preview roles and passes document names to a separate print tab.

Final Chrome sweep passed 21 links, eight finance DocTypes (lists and new forms), six reports and two saved print previews. No revenue receipt existed in the lab. The separate synthetic check_receipt.cjs test passed RTL, long references, escaping, LYD precision and one-page A4 output. Expanded sidebar also inspected at 1080 px. No production migration or site cache refresh performed. Check the target site's Arabic session after release.

Subsequent authorized deployment to eqac.local on 16 December 2026 imported only the EQAC Sidebar, Dashboard, four Number Cards and three Dashboard Charts. Refreshed cache. A fresh connection confirmed 26 items, five groups, Arabic translation and Desk hook. Verified HTTP responses against local CSS, four fonts and the manual byte for byte, plus the results page stylesheet link. No migration or financial posting. Target Desk session visual confirmation remains separate from the disposable Chrome run.

## Form and list layout • 16 December 2026

Updated all 15 EQAC DocTypes with translated sections and column breaks. The eight standalone finance lists expose 28 standard filters in total. Five editable grids use ten width units each. The two settings singletons have forms only. Existing field rules, permissions, posting logic and saved user list preferences remain untouched.

```mermaid
flowchart RL
    A["تعريفات المستندات"] --> B["ثماني قوائم مالية"]
    A --> C["نموذجا الإعدادات"]
    B --> D["المرشحات وأعمدة العرض"]
    B --> E["نماذج مالية مقسمة إلى أقسام"]
    E --> F["خمسة جداول فرعية"]
    F --> G["تفاصيل الصف"]
```

Reloaded metadata only on disposable test-clean.local and test-hr.local. Browser sweep passed for the eight finance lists and new forms, grid headers, six reports and 21 navigation targets. Checked the settings forms separately as lab administrator. Playwright MCP showed the Arabic proposal detail and expanded child sections. Filtering the synthetic proposal list by fiscal year 2025 returned one matching record out of two. A transient lab database conflict on initial Desk load cleared on reload. No site schema refresh on eqac.local for this change.

Both finance regression runs passed, 40 tests on each disposable site.

Authorized release to eqac.local on 16 December 2026. Compared existing data fields, reloaded the 15 EQAC DocTypes with permission reset disabled and refreshed cache. A separate connection confirmed field order, 38 translated sections, 29 column breaks, 28 quick filters, 37 default list fields and grid widths. No full migration or financial posting. Browser tests ran on disposable sites only.

## Shared Arabic list messages • 16 December 2026

Added five shared Frappe translations in EQAC. Chrome MCP on test-clean.local confirmed empty and filtered receipt lists and budget proposal substitution. Verified all five keys on eqac.local after cache refresh. Custom DocType descriptions use their own translations.

## Portal navigation • 16 December 2026

Removed the redundant workspace link while preserving the app landing route and heading. Deployed the Sidebar alone on eqac.local and verified the saved Arabic entries. Disposable Chrome passed eight navigation checks with 28 visible labels across six expanded groups. Both portal links open in new tabs. The administrator additionally saw and opened both settings forms. No permission changes.

```mermaid
flowchart RL
    A["المساعد والبوابات"] --> B["المساعد الذكي"]
    A --> C["بوابة النتائج"]
    A -->|مدير النظام| D["إعدادات المساعد الذكي"]
    A -->|مدير النظام| E["إعدادات بوابة النتائج"]
```

## Results national number • 16 December 2026

The form and request_otp normalize Arabic and Persian digits and require exactly 12 digits beginning with 1 or 2. No trimming or silent truncation of 13-digit input. Other methods unchanged. Chrome and isolated server checks each passed eight invalid and four valid cases with OTP delivery intercepted. The updated hint was served by eqac.local. Settings help text is updated in source for the next metadata sync. This validates format only.

## Arabic manual v2 • 16 December 2026

Updated the existing manual in place for the six workspace groups, direct links, six sidebar groups, role-specific portals, proposal list filters and ordered sections of all eight finance forms. Added an Arabic navigation diagram to NAVIGATION.md. Refreshed the 16 synthetic images and added expanded sidebar and proposal list views. The separate dashboard capture stayed blank with unresolved card values in the lab, so the guide describes it in text. Recheck the cards before adding an image. Updated capture and navigation scripts. Both passed Node syntax checks. The full navigation suite was not rerun.

Chrome using the eqac.local host on port 8000 loaded 18 images and all 11 diagrams. Fragment links resolved and page widths matched 390 and 1366 pixel viewports. Static asset checks only on production. No migration, permission change or posting.

## Live manual review • 17 December 2026

BrowserMCP verified the localhost dashboard, sidebar, workspace and new proposal. Corrected section 2 for the four live workspace groups and top shortcut, distinguished the six-group training image, linked the workspace, noted unresolved dashboard amounts and the initially hidden proposal summary. All four manual tabs showed v2 after reload with 18 images and preserved fragments. No broken fragment targets. One console error on revenue reload had no confirmed source. The page has no scripts and its target rendered. Remaining live forms were not individually reviewed. Investigate dashboard cards separately.

## Planning links • 17 December 2026

Shared form script for Budget Proposal and Appropriation filters submitted profiles by populated company, year and date, fills missing company/year, and restricts departments. Submitted proposals fill matching missing scope fields on appropriations. Clearing scope or selecting incompatible dates invalidates dependent links. No automatic dates, allocations or posting. Framework amendment provenance remains unchanged. Manual sections 6 and 7 and the navigation diagram updated.

scripts/check_planning_scope.cjs passed on unsaved synthetic Chrome drafts for both forms including year clearing, profile re-selection and invalid date. All 40 test-clean.local server tests passed. Cleared the two DocType caches on eqac.local and confirmed live HTTP metadata included the script for both. No production writes to financial documents. Existing tabs and user-specific defaults were not exercised on live documents. Next verify role-specific default conflicts and restricted link visibility.

## Demo data, Connections and line lookup • 17 December 2026

Added an explicit POST action in eqac/public_finance/demo.py and a System Manager button on the finance profile list. Standard create and submit permissions still apply. It requires a current unrestricted fiscal year or an empty year register. Installation never triggers it. Added dashboard Connections for five parent DocTypes. scripts/check_demo.py passed on test-clean.local and test-hr.local with rollback, checking Guest denial, safe repeat, private file contents, counts and link fields. Both sites passed the 40 server tests.

The user requested seeding. The live Arabic button on eqac.local created EQDM, one submitted profile, a draft proposal totalling 28,125 LYD, and two private CSV attachments. Verified links and file content availability. The default company and year count remained unchanged. No approvals, events, GL entries or role assignments. Company creation includes ERPNext standard accounts and supporting records. Repeat requests reuse the demonstration. Do not run scripts/seed_report_preview.py on this site.

The line picker loads readable submitted sources in draft grids. Chrome on the disposable site verified ten Arabic leaf matches, code selection, requested amount transfer and invalidation in both planning forms. Live draft inspection showed ten choices with a clean form. Refreshed only relevant metadata and translations. The Arabic guide now documents the demo and lookup. Its 18 images and 11 diagrams passed browser checks. Follow up with restricted role and large classification tests. The local main snapshot includes EQAC source and documentation for GitHub publication.
