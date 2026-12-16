# EQAC discovery • 2026-12-16

Read-only snapshot of eqac.local using bench version, list-apps, Frappe metadata and source inspection. MariaDB, one Company. Neither developer_mode nor allow_tests was set. Treat the site as unclassified. Use a separate disposable site for migration and posting tests.

| Installed | Version | Revision |
|---|---|---|
| EQAC | 0.0.1 | bbeaba0 |
| Frappe | 16.66.0 | e3c5247 |
| ERPNext | 16.63.0 | 316a03a |
| HRMS | 16.60.3 | 5853ecb |

CRM and esystm are on the bench only for this comparison. EQAC branch version-16 started with untracked build.md. No AGENTS.md found in the app or bench root. README covers installation and contribution. The single EQAC module has no site DocTypes, reports, workspaces or pages. Tracked hooks contain metadata only. No custom UI or finance integration found.

Site-wide there are zero Workflows, 54 roles (none named for EQAC), and 56 Custom Fields including 23 on Employee, eight on Department and six on Company. Review field semantics and effective permissions before extending them.

Frappe model/document.py runs on_submit after the document update. Purchase Invoice, Payment Entry, Journal Entry, Purchase Receipt and HRMS Expense Claim controllers post through make_gl_entries. Test failures through the full request transaction including cancellation before installing hooks. Payroll Entry has its own submit and cancel path. Background execution and reposting still need tracing.

ERPNext accounts/doctype/budget/budget.py claim_budgets compares snapshot and locked commitment_version in name order. Locking alone cannot refresh a stale snapshot. Test competing transactions on separate connections before relying on new controls.
