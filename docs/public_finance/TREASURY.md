# Revenue reconciliation and treasury review

## Collections

Run **EQAC Revenue Reconciliation** for a company, fiscal year and cutoff date. Filter by an agency-supplied revenue code when needed. A submitted assessment is included on or after its assessment date. The report uses submitted receipts whose linked payment posting date is on or before the cutoff. Cancelled receipts appear separately and do not settle the balance. Current document statuses are used. This report cannot reproduce the exact state before a later cancellation.

Outstanding = assessed − active collections. Overdue equals the positive outstanding amount only after the due date. The due date itself is not overdue. All figures use LYD in three decimal places. The report fails if the user has only partial visibility of receipts needed for a visible assessment.

**Show Direct Bank Matches** adds two columns. EQAC follows Payment Entry to submitted Bank Transaction Payments rows and their parent deposits, checks company, currency and bank ledger, and totals the matched amounts by assessment. A cancellation or partial match changes only the deposit evidence. The report never treats an unmatched cash receipt as proof of a missing deposit. Cash remittance batches and deposit slips still require a separate evidence path.

[Arabic partial collection flow](diagrams/revenue.html) · [Bank statement matching](diagrams/deposits.html)

## Treasury

**EQAC Treasury Record** adds a review deadline, source reference and instrument type to an existing financial document. The user must be able to read the linked source. The record creator cannot submit it. The submitted source key prevents duplicate active registration. A cancelled registration can be replaced. It does not cancel the original financial document.

| Native source | Amount and status | Constraints |
|---|---|---|
| Bank Guarantee | Face amount and native expiry | A company ledger in LYD is required because the native record lacks a Company field. Review must fall within the validity period. |
| Supplier Payment Entry | Current unallocated amount | Registration requires a fully unallocated LYD supplier payment with no taxes, deductions or references. |
| HRMS Employee Advance | Paid less claimed and returned | Requires HRMS and read access to the source. The amount requested may exceed the amount paid. |

**EQAC Treasury Exposure** reads current balances. Review dates are operational reminders. A review due or expired flag prompts investigation. It never issues a bank instruction or automatic journal entry. Guarantee face values are not summed with outstanding advances. The report does not yet send notices, value contingent obligations, or determine legal eligibility for settlement. [Arabic advance example](diagrams/advances.html).

## Test boundaries

These are engineering controls. Statutory forms, limits, official numbering series, eligible accounts, required signatures and authorization rules still need confirmation. A native Payment Entry can contain an advance or unrelated settlement. Matching a company and payer does not establish the statutory nature of a revenue item. Require independent supporting evidence before operational use.
