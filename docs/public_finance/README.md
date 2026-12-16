# EQAC public finance engineering record

[Resume EQAC development — agent handoff](HANDOFF.md)

[Active completion goal and acceptance checklist](COMPLETION_GOAL.md)

Start with [implementation status](IMPLEMENTATION_STATUS.md) and the [environment assessment](ENVIRONMENT_ASSESSMENT.md). See the [ERPNext reuse decisions](ERPNext_REUSE_MATRIX.md) and [preliminary legal evidence](LEGAL_COMPLIANCE_MATRIX.md) before changing any policy.

## Foundation walkthrough

Open these standalone Arabic HTML figures locally. They use inline SVG, system Arabic fonts and the default slate and burnt orange palette from [Diagram Design](https://github.com/cathrynlavery/diagram-design/tree/f2013f5efdaedc65706aaf4fecedce7687c1223e). They document engineering behavior. They are preliminary and contain no official codes.

1. [Profile lifecycle](diagrams/profile.html) follows the System Manager from Company and Fiscal Year selection to submission. The source field is descriptive. Its presence cannot establish legal validity. Accounts Manager has read permission. Submission records a configuration snapshot only.
2. [Classification tree](diagrams/classification.html) shows a group with two posting leaves. Codes are trimmed and unique inside each profile. Each parent must reference a populated group. The controller detects cycles independently of row order and checks all accounts in one query. A missing or disabled account, group account or account from another company blocks saving.
3. [Spending flow](diagrams/stages.html) illustrates the separate Python calculation. For the synthetic case, 1,075,000 less 50,000 reserved, 200,000 committed, 100,000 unpaid and 300,000 paid leaves 425,000 LYD. Moving 50,000 from committed to unpaid changes the pair to 150,000 each. Paying it leaves 100,000 unpaid and 350,000 paid. The total consumed stays 650,000. No profile-to-ledger connection exists yet.

## Future documentation portal

Defer implementation, user-facing instructions and screenshot capture until the system is complete and tested. Verify Arabic translations in context across forms, lists, reports, print output, errors and workflows. Check RTL reading order, dates, amounts, keyboard navigation and phone layouts. Record the tested release and fix any discrepancies before capture.

Proposed delivery is an authenticated EQAC Desk page with Arabic search, role-specific contents and contextual help links. Keep documentation versioned with the application. Each article should explain prerequisites, exact Arabic actions, expected results, common errors and safe recovery. Use annotated screenshots of synthetic records from the verified Arabic build, text alternatives and RTL flow diagrams. Recheck permissions, search, navigation and print layout after publication to staging.

## Profile publication and review

[Arabic version submission flow](diagrams/versions.html) shows the publication checks. These are preliminary engineering constraints pending entity review.

1. Save candidate profiles as drafts. A second draft may overlap a submitted period.
2. On submission, the controller locks the Company row, then uses current locking reads for submitted records in that Company and Fiscal Year. It first rejects reused version codes after trimming. It next rejects any inclusive date overlap. On MariaDB, string comparisons follow the database collation.
3. An example first period ends on June 30. Use July 1 or later and a new version for the next period. Gaps are permitted. Cancellation frees the period and code. Future budget documents must preserve their source profile link and prevent invalidating referenced configurations.
4. For internal review, call get_effective_profile(company, fiscal_year, on_date) in the profile controller. Supply an explicit ISO date. The caller receives one readable submitted document or None when absent or hidden. Ambiguous visible matches raise a validation error. This is a read helper and must never authorize spending.
5. Grant Accounts Manager for read access and configure Company User Permissions for the allowed companies. The role alone does not restrict companies. System Manager maintains configuration. Confirm restrictions on both lists and direct reads before rollout. Administrator bypasses ordinary permission checks.

## Department account review

The [RTL account selection flow](diagrams/mapping.html) extends profile review. ERPNext owns the Department hierarchy. HRMS also extends this master. EQAC uses an exact department link without ancestor inheritance.

1. Assign EQAC Finance Preparer for draft creation and editing. Configure Company User Permissions and appropriate native master lookup access separately. Review other assigned roles because Frappe permissions are additive. The preparer role alone cannot submit, cancel or amend.
2. Enter a default ledger account for each classification leaf. Optionally add an EQAC Department Mapping row for a leaf code, active non-group Department and alternate ledger account. Both links must belong to the profile company. The controller batches checks and rejects duplicate code and department pairs.
3. System Manager submits the profile after review. The profile dates govern the entire table. Existing profiles with no overrides continue to use default accounts.
4. The internal review_account helper accepts company, fiscal year, date, leaf code and optionally department. No visible profile returns None. A valid unmapped department uses the default. An unavailable specified department or selected account raises an error. A disabled override cannot silently fall back to the default. This helper creates no financial entries.

Company restrictions do not partition a profile into separate departmental documents. Do not grant access to the profile to users who should see only a subset of its mappings. No project, funding source or split-allocation rules are implemented here.

## Budget control flows

- [Planning and approval](diagrams/planning.html) follows a request through separate proposal and appropriation submissions. The amount requested can differ from the amount awarded.
- [Reservation and commitment](diagrams/execution.html) explains the available balance. The report subtracts remaining open reservations and outstanding commitments exactly once. It currently covers those stages only.
- [Concurrent requests](diagrams/concurrency.html) illustrates the tested race. Two requests read the same starting amount. A current read under lock or a transaction retry must observe the first posting before the second can spend.

Amounts are stored as three-decimal LYD fields and replayed in integer thousandths. An event links to its appropriation and code. A commitment needs a reservation. A release needs its matching original event. Reverse dependent events first. A release cannot be reversed if its amount has already been reused. Correction uses a new reference. The underlying record remains available for inspection.

See [expenditure integration](ACCOUNTING_INTEGRATION.md) for setup steps, transaction coverage, diagrams and correction rules. Later entries in the [implementation record](IMPLEMENTATION_STATUS.md) supersede earlier development snapshots.

[Revenue collection example](diagrams/revenue.html) shows an 80 LYD assessment split between two native receipts. The register checks remaining amounts and preserves cancelled receipt numbers. Bank deposit matching and income recognition are separate work.
