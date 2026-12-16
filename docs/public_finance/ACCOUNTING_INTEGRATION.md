# Expenditure integration • test scope

ERPNext owns supplier liabilities, the GL and the payment ledger. EQAC tracks allocations, obligations and spending. No EQAC hook writes native ledger rows. The linked path currently supports simple service purchases in LYD.

## Configure a disposable test site

1. Install Frappe, ERPNext, optionally HRMS, then EQAC. Use an isolated site whose name starts with test. Enable allow_tests only there. For a schema upgrade, use the site's normal migration procedure on a disposable copy first.
2. Review role permissions and Company User Permissions. Assign EQAC Finance Preparer to the drafter, EQAC Budget Reviewer to the reviewer, and native payment rights plus read access to EQAC Appropriation to an independent executor. Do not grant unrestricted company access by default. Accounts Manager can read records and run EQAC Budget Position. A role alone does not scope company access.
3. In the following commands replace TEST_SITE with that disposable site's name. The first command creates select-only master permissions for the preparer where none exist. The others install optional links for commitment and payment-order matching. These functions change site configuration. Do not execute on a production site without approval.

```bash
bench --site TEST_SITE execute eqac.public_finance.setup.enable_preparer_lookups
bench --site TEST_SITE execute eqac.public_finance.setup.install_purchase_links
bench --site TEST_SITE execute eqac.public_finance.setup.install_payment_links
env/bin/python apps/eqac/scripts/test_public_finance.py TEST_SITE
```

4. Native integration is disabled by default. The isolated suite enables eqac_native_posting in the test process only. A separately authorized integration site must set the integer eqac_native_posting to 1 after installing both link fields. Linked documents then activate the controls. Never turn this flag off mid-lifecycle without reconciling existing vouchers. For testing mandatory matching for every purchase in a company, configure an array of exact Company names under eqac_purchase_companies in the isolated site configuration. Only enable after testing every relevant workflow. This option blocks unsupported supplier payments. It does not secure every possible accounting route. No site was enrolled automatically.

## Posting and reversal matrix

| Stage | ERPNext | EQAC | Cancellation |
|---|---|---|---|
| Purchase Order | Native buying checks and budget checks | Each linked item must match a distinct outstanding commitment for the same company within its validity period. No second consumption. | Cancelling removes the order match. A separate authorized release is needed to free the commitment. |
| Purchase Invoice | Native expense and liability entries | Require an exact order item and approved expense mapping. Move outstanding commitment to recognized unpaid per item. | Reverse from ERPNext after dependent payment orders have been unwound. |
| Payment Order event | No bank movement | Reserve unused notified funding against a recognized invoice row. This is a subset of unpaid obligations. | Reverse only after all dependent payments have been reversed. |
| Payment Entry | Native settlement | Match one order per reference and the exact supplier invoice. Reduce unpaid and increase disbursed. | Native cancellation appends the inverse movement and reopens the order amount. |

[Arabic payment flow](diagrams/payment.html) · [Funding notices](diagrams/funding.html) · [Paired adjustments](diagrams/transfer.html)

Budget events derived from invoices and payments use an internal server-only marker. Only this path creates recognition and disbursement rows using the native submitter’s authenticated transaction. The event insert bypasses generic event creation rights for derived rows. Explicit authority read checks, company checks, source and amount controls still run. Errors propagate to the request transaction. There is no internal commit. A direct caller must roll back on failure.

## Limitations

- Initial controls support simple orders with positive net amounts, no tax rows, no additional discount and no subcontracting. Linked invoices exclude returns, stock updates, advances, write-offs and immediate settlement. Supported payments require fully allocated LYD supplier references without taxes or deductions.
- Notification totals do not establish cash receipt. Release usage is pooled by budget line. An expiry applies to release notification dates. Further payment policy, distinct source pools, reconciliation and legal review are pending.
- A transfer is one submitted record replayed on two lines. It requires the same appropriation and same root classification, used provisionally as chapter. Cross-root transfers and cross-profile transfers are blocked. A supplement increases one approved line. No official legal threshold is assumed.
- Backdated corrections before a later posted movement are blocked. Automated reposts, changes through reconciliation tools, manual journals, foreign currency and unlinked procurement paths require separate controls and testing. Do not rely on this build for production spending authorization.
