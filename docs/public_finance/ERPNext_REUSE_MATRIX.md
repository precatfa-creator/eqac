# Initial reuse decisions

| Native component | Owner and proposed integration | Remaining gap |
|---|---|---|
| Company, Fiscal Year | Reuse entity accounting boundary and calendar | Confirm public entity mapping |
| Account, Cost Center, Accounting Dimension | Configure for GL and analysis | Versioned budget crosswalk |
| Budget | Retain configured native checks | Separate appropriation, authority and funding measures |
| Material Request, Request for Quotation, Supplier Quotation | Reuse sourcing documents | Identify binding approval stage |
| Purchase Order, Purchase Receipt | Link item allocations and acceptance | Partial release and return policy |
| Purchase Invoice, Expense Claim | Reuse liability and expense postings | Match eligible recognition to outstanding commitments |
| Payment Order, Payment Entry | Evaluate grouping, reuse actual settlements | Verify government approval and split allocations |
| Journal Entry | Native adjustments | Restrict unmapped corrections |
| Asset, Stock Entry | Native capitalization and stock movements | Determine expenditure basis |
| Bank Transaction, Bank Reconciliation | Reuse statement evidence and matching | Distinguish notices from receipts |
| Project | Reuse project identity | Annual and lifetime limits |
| Salary Slip, Payroll Entry | HRMS owns calculation and posting | Restricted aggregate allocations |
| Accounting Period, Period Closing Voucher | Retain accounting controls | Independent budget close evidence |

controllers/budget_controller.py computes requested, ordered and actual amounts. Never add those aggregates to equivalent EQAC stages. ERPNext owns GL and payment records. Future EQAC events should own budget stage changes only. Preserve native restrictions and test overlapping policies. Rows are design candidates pending full lifecycle review.
