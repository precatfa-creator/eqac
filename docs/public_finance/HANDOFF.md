# EQAC agent handoff • 2026-12-17

## Demo data and planning lines • 17 December 2026

The administrator action under إعدادات المالية → ملف الإعداد المالي creates a separate EQDM training entity on demand. It has been run on eqac.local. Reuse the existing records. The proposal stays in draft for independent review. See the implementation log and NAVIGATION.md for Connections and classification lookup tests. Verify user-specific permissions before wider rollout.

## Planning links • 17 December 2026

Both planning forms now filter and fetch submitted sources. See NAVIGATION.md and the implementation log. Reopen Desk after preserving drafts. Next check role-specific defaults on a fresh session.

## Live manual review • 17 December 2026

The localhost workspace has four groups and a top manual link. The sidebar and training workspace have six groups. See the latest implementation record.


## Arabic manual v2 • 16 December 2026

The existing manual URL serves version 2. See NAVIGATION.md and the implementation log. Use the isolated preview for future captures. Recheck dashboard rendering before adding a dashboard image.

## Arabic Desk verification • 16 December

The EQAC Desk hook loads local Tajawal for Arabic. The navigation suite checks six expandable groups, 22 finance-user destinations and label fit on test-clean.local. See the [test record](IMPLEMENTATION_STATUS.md#arabic-desk-and-sidebar). Deployed to eqac.local with user authorization on 16 December. Cache refreshed and saved configuration and HTTP assets verified. Authenticated Chrome checks were on the disposable site. A saved custom width can override the default.

## DocType layout update • 16 December

All 15 form layouts and eight finance list defaults are verified in the disposable labs. Both variants passed 40 tests each. Released all 15 definitions to eqac.local with authorization. A fresh connection verified the effective default metadata and Arabic headings. Individual saved list preferences remain untested. See the [layout record](IMPLEMENTATION_STATUS.md#form-and-list-layout--16-december-2026).

## Start here

The goal is the full [build specification](../../build.md). Read the [acceptance checklist](COMPLETION_GOAL.md), latest [implementation log](IMPLEMENTATION_STATUS.md), [integration limits](ACCOUNTING_INTEGRATION.md) and [legal evidence](LEGAL_COMPLIANCE_MATRIX.md). Resume from the first unfinished dependency. Keep working through ordinary decisions. Update this file, the log, checklist, tests and Arabic engineering diagrams after each change. No milestone is fully signed off.

**Repository** is apps/eqac in the Frappe bench. The current Git branch is main. The original bbeaba0 snapshot predates the public finance work. Run git status --short -uall before editing and preserve local changes. Check remote publication separately. The frozen scope was deployed to eqac.local on 16 December 2026 with the user's confirmation.

**Boundaries** Keep changes inside EQAC. ERPNext owns native postings. Do not migrate eqac.local before the readiness conditions are met. Never use live data for fixtures, enable unverified legal rules or claim production readiness. No private credentials belong in this record. Final Arabic RTL portal, step-by-step manual and screenshots come only after full functional and Arabic verification. The nineteen HTML diagrams are preliminary engineering figures in diagrams/. Use [Diagram Design](https://github.com/cathrynlavery/diagram-design) revision f2013f5efdaedc65706aaf4fecedce7687c1223e with the user's default slate and burnt orange choice.

## Scope freeze

The user froze the scope on 16 December 2026: the five أبواب, planning, appropriations, the budget ledger, reports, navigation, the Arabic manual at eqac/public/manual and deployment. Everything else is deferred in [LATER_PLAN.md](LATER_PLAN.md), including the parked contracts draft. Do not resume deferred work unless the user asks.

**Deployed to eqac.local on 16 December 2026** (see the last entry in IMPLEMENTATION_STATUS.md). Roles and Company User Permissions still need assigning by the site owner. Native posting remains off.

## Checkpoint

- 40 tests passed on each isolated variant after the scope freeze and label fixes. The navigation suite now has eight checks, including sidebar typography and the manual. See [ERPNext](evidence/erpnext.txt) and [HRMS](evidence/hrms.txt). Two separate database races passed at the stages recorded in the log. Repeat after changes to locking or replay.
- Foundation, initial planning, allocation ledger, native PO → invoice → payment path, adjustments and report are partial. Source is under eqac/eqac/doctype, eqac/eqac/report, eqac/eqac/workspace and eqac/public_finance. Hooks are in eqac/hooks.py. Translations are in eqac/translations/ar.csv.
- Revenue reconciliation, bank matches, treasury exposure and conditional HRMS employee returns are implemented in part. Next verify the Arabic forms and report filters, verify multi-page output for the three forms in PRINT_FORMATS.md and keep monitoring the unidentified 417 (explicit report filters returned 200), and continue with government contracts, contractor payment certificates, variations and project cost revisions, then procurement (annual attribution and multi-year ceilings are done, see PROJECTS.md). See DEPLOYMENT_GUIDE.md. Production remains unchanged until verification passes. See NAVIGATION.md and BUDGET_EXPLORER.md for the current lab. Both 2025 and 2026 training examples already exist. Do not reseed them. The isolated lab lab-z8iro7fp has a synthetic Arabic Desk account. Its loopback preview on port 18476 requires the lab services and sites/serve_only.py running from the lab sites directory.
- The runner intentionally fails on skipped tests. It is not a production migration tool. Test modules currently share the TestFinanceProfile fixture even for purchasing and revenue. The isolated site must include optional native custom fields. Reinstall or migrate only a known disposable test site to load changed schemas.
- Cross-cutting gaps include authoritative legal review, company and department isolation, workflow approvals and escalation, amendment and repost behavior, multi-currency and taxes, imports, recovery, receipt/deposit matching, end-to-end UX, official forms, reconciliation, performance, deployment and acceptance. The full checklist remains authoritative.

- Outside the frozen scope, at the user's request: the /ai_chat portal (Deep Chat UI, server proxy to any OpenAI-compatible endpoint, Gemini by default) with keys in EQAC AI Settings. It is deployed to eqac.local, configured with the user's Gemini key and model fallbacks, and verified with a real answer at http://localhost:8000/ai_chat. See the log entry for 16 December.

## Reproduce on an isolated bench

Use the versions in ENVIRONMENT_ASSESSMENT.md. Provide a new site with a name starting with test, dedicated MariaDB and Redis, allow_tests enabled, installed ERPNext, optionally HRMS, then EQAC. Keep shared production accounts and credentials out of all test setups. Commands below run from the **bench root**. Replace TEST_SITE first.

```bash
bench --site TEST_SITE list-apps
bench --site TEST_SITE execute eqac.public_finance.setup.install_purchase_links
bench --site TEST_SITE execute eqac.public_finance.setup.install_payment_links
bench --site TEST_SITE execute eqac.public_finance.setup.enable_preparer_lookups
env/bin/python apps/eqac/scripts/test_public_finance.py TEST_SITE
(cd apps/eqac && ../../env/bin/python -m unittest eqac.public_finance.test_budget eqac.public_finance.test_execution)
(cd apps/eqac && uvx ruff check eqac/public_finance eqac/eqac/doctype eqac/eqac/report scripts)
```

The main suite creates synthetic companies, fiscal year 2096 and private test files. It requests rollback. Use a fresh site if prior tests committed fixtures. The two separate race scripts commit data. They additionally require eqac_disposable enabled and unused synthetic scopes, documented in IMPLEMENTATION_STATUS.md.

The old /tmp lab is gone. From apps/eqac, the repeatable lab script creates its own private databases and sites. It needs the existing bench env, apps and assets plus MariaDB and Redis executables. Use the printed lab directory for LAB. Do not point a normal bench command at another site of the same name.

```bash
python3 scripts/disposable_bench.py create
# On subsequent sessions start the lab only if its private servers are stopped.
python3 scripts/disposable_bench.py start LAB
# Apply EQAC metadata to isolated sites after schema changes, then test both variants.
python3 scripts/disposable_bench.py sync LAB
python3 scripts/disposable_bench.py test LAB
python3 scripts/disposable_bench.py stop LAB
```

The current lab was created at ~/.local/state/eqac-labs/lab-z8iro7fp. Verify the directory and .eqac-lab marker first. Create starts both services automatically. The script supports --site test-clean.local or --site test-hr.local with sync and test. Neither test site is a live bench site. The native Codex goal was active in the originating thread. Another agent can continue from the repository even if that thread is unavailable.

## Handoff discipline

Record exact results and failure messages with the tested app combination. Distinguish synthetic tests from UI verification. Do not mark a requirement complete based solely on metadata or unit tests. Continue fresh independent tasks when a legal or agency decision remains pending. Never publish reports, screenshots or financial data externally without authorization.


## Portable source checkpoint

Run `python3 scripts/export_handoff.py` from the app root. A local ZIP and SHA-256 file are stored in ~/.local/state/eqac-handoffs/. To use on another machine, transfer both files privately, verify with `sha256sum -c NAME.zip.sha256` in their directory, and unzip into an empty temporary directory. Compare the eqac directory against the target checkout before merging changes. Never overwrite an existing working tree blindly. The archive excludes Git history, dependencies, databases, sessions, secrets and bench configuration. The last successful test record reflects only the version when it was captured.

Arabic list messages • 16 December 2026. Shared empty-list and no-match translations are active on eqac.local. See the implementation log for browser coverage.

Results portal • National numbers now require 12 digits beginning with 1 or 2 even in demo mode. See the validation record in IMPLEMENTATION_STATUS.md.
