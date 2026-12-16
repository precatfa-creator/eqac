# Deferred plan

On 16 December 2026 the user froze the scope: the five أبواب with their classification, planning and appropriation, the budget execution ledger, reports, navigation, an Arabic user manual and deployment. Everything else in [build.md](../../build.md) and the [completion checklist](COMPLETION_GOAL.md) is deferred, not cancelled. Pick items from here only when the user asks.

## Started and parked

- Government contracts, annual contract allocations backed by commitments, contractor payment certificates with retention, and report 41 الموقف المالي للعقود. The untested draft is in [parked/contracts](parked/contracts). Frappe does not load it. Restoring it means copying the files back into the app, re-adding the guard in the budget event reversal path, the contract usage check in project budget cancellation, the `contracts` message option in projects.check_schedule, the workspace and sidebar links and the Arabic rows in parked/contracts/ar-contracts.csv, then writing its test. The design is recorded in IMPLEMENTATION_STATUS.md under "Contracts (parked)".

## Not started

- Contract variations, project cost revisions and carry-forward (carry-forward waits on verified legislation).
- Procurement planning, tendering, committees and thresholds under Decision 600/2024 (legal verification first).
- Chapter One payroll integration.
- Closing, final accounts, audit findings and financial control reviews.
- Cross-chapter transfers, foreign currency, taxes and deductions in the native integration.
- Dashboards, the controller cockpit, APIs, performance work on large data, official print forms, and legal sign-off of rules.
- Turning on native purchase posting in production (`eqac_native_posting`). Off by default and outside this deployment.
