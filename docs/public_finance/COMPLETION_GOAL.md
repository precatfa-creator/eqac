# EQAC completion goal

[Resume EQAC development — agent handoff](HANDOFF.md)

**Active • 16 December 2026**

Complete and verify the entire Libyan Public Financial Management System described in [build.md](../../build.md) inside EQAC. Keep ERPNext as the accounting authority, preserve existing functionality and enforce financial controls on the server. Deliver the tested Arabic RTL documentation portal as the final user-facing milestone.

## Resume here

Read the latest [implementation record](IMPLEMENTATION_STATUS.md). Discovery and milestones 1–6 are partially implemented. The last recorded baseline passed 40 tests on each isolated site plus separate profile and reservation races. No milestone has been signed off.

**Scope frozen on 16 December 2026.** Next is deployment of the frozen scope to eqac.local after the user confirms. Remaining items are deferred in [LATER_PLAN.md](LATER_PLAN.md); do not resume them unless the user asks.

## Milestones

Each checkbox covers the full corresponding section of the roadmap in build.md. Link evidence in the implementation record before checking it. Record the changes, decisions, source references, test commands, results, limitations and next actions after every step. Maintain technical diagrams and flows throughout development.

- [ ] Milestone 0 — Discovery
- [ ] Milestone 1 — Foundation
- [ ] Milestone 2 — Core Budget Management
- [ ] Milestone 3 — Budget Execution Engine
- [ ] Milestone 4 — Expenditure Integration
- [ ] Milestone 5 — Budget Adjustments
- [ ] Milestone 6 — Treasury and Revenue
- [ ] Milestone 7 — Procurement and Development
- [ ] Milestone 8 — Financial Interfaces
- [ ] Milestone 9 — Reports and Documents
- [ ] Milestone 10 — Financial Closing
- [ ] Milestone 11 — Production Readiness

## Financial acceptance scenarios

Record the automated test and outcome for each scenario, including negative paths and reconciliation where applicable. Run on isolated sites with synthetic data.

- [ ] Spending within an approved budget.
- [ ] Spending outside an approved budget.
- [ ] Spending against an unapproved budget.
- [x] Reservation followed by commitment.
- [x] Partial commitment settlement.
- [x] Multiple payments against one invoice.
- [ ] Multiple invoices against one commitment.
- [x] Purchase Order cancellation.
- [x] Invoice cancellation.
- [x] Payment cancellation.
- [ ] Returns and refunds.
- [x] Budget transfer with sufficient availability.
- [x] Budget transfer with insufficient availability.
- [x] Unauthorized cross-chapter transfer.
- [x] Supplementary appropriation.
- [x] Financial authorization below the appropriation limit.
- [x] Payment exceeding released funding.
- [x] Multi-line documents with different budget classifications.
- [ ] Simultaneous spending requests.
- [x] Duplicate financial event prevention.
- [ ] Failed ERPNext posting rollback.
- [ ] Closed fiscal period.
- [x] Unauthorized user attempting approval.
- [ ] Cross-company information leakage.
- [x] Partial funding release.
- [ ] Multi-year development project.
- [ ] Advance settlement.
- [ ] Budget and GL reconciliation.
- [ ] Foreign currency transactions.
- [x] Classification version changes.

## Technical completion criteria

- [ ] Government budget classifications are supported.
- [ ] Annual budgets can be prepared and approved.
- [ ] Appropriations can be recorded and controlled.
- [ ] Financial authorizations and funding releases can be tracked.
- [ ] Reservations and commitments work correctly.
- [ ] Budget overspending is prevented.
- [ ] Unauthorized financial transactions are blocked.
- [ ] Budget transfers are traceable.
- [ ] Supplementary appropriations are supported.
- [ ] ERPNext accounting integration works correctly.
- [ ] Payments are reconciled with budget execution.
- [ ] Government revenues can be tracked.
- [ ] Advances and guarantees can be managed.
- [ ] Government contracts and development projects are supported.
- [ ] Arabic financial interfaces are usable.
- [ ] Required financial reports are available.
- [ ] Required print formats are available.
- [ ] Fiscal closing and final accounts are supported.
- [ ] Financial permissions are enforced.
- [ ] Cancellation and reversal scenarios are tested.
- [ ] Concurrent transactions cannot cause double spending.
- [ ] Financial calculations reconcile correctly.
- [ ] Existing EQAC functionality remains intact.
- [ ] New functionality is documented.
- [ ] Automated tests pass.
- [ ] Known limitations are explicitly documented.

## Final Arabic documentation portal

- [ ] Complete the functional scope and run the integration, migration, permissions, concurrency, browser and regression suites. Verify Arabic translations in context across all workflows, errors, reports and printouts. Resolve RTL layout issues before capturing screenshots.
- [ ] Build the authenticated EQAC portal with Arabic search, role-based navigation and contextual help. Write step-by-step Arabic instructions with expected results, recovery steps, accessible RTL diagrams and annotated screenshots from the tested release using synthetic data.
- [ ] Test portal access, search, links, mobile layouts, keyboard navigation and printing. Recheck instructions against the release and record the verified version.

## Production decision

Track legal verification, professional review and governmental sign-off separately. Technical completion does not certify legal compliance or authorize production migration. Keep production changes subject to explicit authorization.

### Arabic Desk verification • 16 December 2026

- [x] Check local Tajawal and all 26 expanded sidebar labels on the disposable Arabic site.
- [ ] Confirm typography in a fresh Arabic session after release to the target site.

- [x] Verify 15 form layouts, five grid column configurations and eight finance list defaults in the disposable labs.
- [x] Release the DocType layouts and verify effective defaults on eqac.local.
- [ ] Confirm individual saved list preferences in an authenticated target session.

- [x] Arabic manual v2 for the current workspace, sidebar and eight finance forms. See NAVIGATION.md. Full workflow sign-off remains open.

- [x] Planning profile lookup and scope autofill tested on both disposable draft forms. Live metadata verified.

- [x] Opt-in EQDM training data with two private files, Connections and profile-based line lookup verified. Independent proposal review remains manual.
