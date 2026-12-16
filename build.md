
# EQAC — Libyan Public Financial Management System
## Research, Architecture, Engineering and Implementation Mission

You are acting as a principal software architect, senior Frappe/ERPNext engineer, public financial management specialist, governmental accounting systems analyst, database engineer, security engineer, and enterprise UX designer.

## 1. Project Context

I have an existing custom Frappe application named `eqac`, running on Frappe Framework v16 and ERPNext v16.

Your mission is to research, design, and implement a comprehensive Libyan Public Financial Management System (PFMS) within the existing `eqac` application.

The system must support governmental financial operations in Libya, including public budget preparation, budget classification, appropriations, financial authorizations, commitments, expenditure controls, payments, revenue collection, financial oversight, procurement, treasury management, and statutory financial reporting.

This is not another commercial accounting application.

It is a government finance and budget execution layer built on top of ERPNext's existing accounting engine.

### Core objectives

- Support the Libyan public financial system.
- Follow applicable Libyan laws and financial regulations.
- Reuse ERPNext and Frappe capabilities wherever possible.
- Avoid building a second accounting engine.
- Provide end-to-end financial workflows.
- Maintain complete financial traceability.
- Prevent unauthorized or excessive spending.
- Provide professional Arabic-first financial interfaces.
- Support financial controllers, accountants, managers, auditors, and authorized government personnel.
- Make the system maintainable, extensible, and suitable for long-term enterprise use.

---

## 2. Fundamental Engineering Principles

Follow these principles throughout the entire mission:

1. Do not modify Frappe or ERPNext core source code.
2. Implement application-specific functionality inside `eqac`.
3. Reuse existing DocTypes, services, reports, and APIs before creating replacements.
4. Treat ERPNext as the source of truth for general ledger accounting.
5. Introduce a separate public budget execution layer where ERPNext's native capabilities are insufficient.
6. Preserve all existing EQAC functionality.
7. Do not assume that commercial accounting and governmental budget accounting are identical.
8. Do not hard-code financial regulations, approval limits, or budget classifications.
9. Do not invent official government classifications, document codes, or legal requirements.
10. Every financial transaction must be traceable to its source document.
11. Financial controls must be enforced on the server, not only in the frontend.
12. All financial calculations must be deterministic, testable, and auditable.
13. Avoid unnecessary dependencies and architectural complexity.
14. Follow Frappe v16 conventions and supported extension mechanisms.
15. Implement a modular, production-quality system rather than a proof of concept.

Do not stop after research or architecture design.

Proceed to implementation, automated testing, verification, and documentation.

---

## 3. Phase Zero — Understand the Existing Environment

Before writing code, investigate the actual environment.

Inspect:

- The `eqac` repository.
- Existing `AGENTS.md` and project documentation.
- Existing application architecture.
- Installed Frappe version.
- Installed ERPNext version.
- Installed additional applications, including Frappe HR, if available.
- Existing EQAC modules.
- Existing DocTypes.
- Existing workflows.
- Existing custom fields.
- Existing reports.
- Existing permissions and roles.
- Existing workspaces.
- Existing frontend components.
- Existing naming conventions.
- Existing financial functionality.
- Existing integrations.
- Database structure.
- Git status and current branch.

Inspect the installed Frappe and ERPNext source code directly.

Do not rely exclusively on general knowledge or documentation from older versions.

Understand how ERPNext v16 implements:

- Accounts.
- Chart of Accounts.
- General Ledger.
- Payment Ledger.
- Budget.
- Accounting Dimensions.
- Cost Centers.
- Finance Books.
- Fiscal Years.
- Purchase Orders.
- Purchase Receipts.
- Purchase Invoices.
- Payment Entries.
- Payment Orders.
- Journal Entries.
- Expense Claims.
- Bank Transactions.
- Bank Reconciliation.
- Fixed Assets.
- Stock Ledger.
- Period Closing.
- Accounting Periods.
- Financial statements.

Pay special attention to document lifecycle hooks, validation, submission, cancellation, amendment, reposting, and transaction boundaries.

Produce an environment assessment document before implementing the architecture.

---

## 4. Phase One — Libyan Legal and Regulatory Research

Conduct extensive research into Libyan public finance.

Prioritize:

1. Official government sources.
2. Official gazettes and published legislation.
3. Ministry of Finance.
4. Central Bank of Libya.
5. Ministry of Planning.
6. Ministry of Justice.
7. Audit Bureau.
8. Administrative Control Authority.
9. Verified legal databases.
10. Official financial circulars and regulations.

Research the following legislation and regulations:

### Core legislation

- Law No. 1 of 2008 concerning the Financial System of the State.
- The historical Financial System Law of 1967 and its amendments, only where relevant to legislative history or surviving regulations.
- Budget, Accounts and Stores Regulations:
  لائحة الميزانية والحسابات والمخازن
- Applicable annual public budget laws.
- Financial arrangements and financial authorization regulations.
- Ministry of Finance budget preparation circulars.
- Financial controller regulations.
- Government revenue collection regulations.
- Public treasury regulations.
- Public accounting and year-end closing regulations.
- Audit Bureau legislation and applicable auditing requirements.
- Administrative contracts and public procurement regulations.
- Council of Ministers Decision No. 600 of 2024 concerning Administrative Contracts Regulations, subject to verification of current applicability and subsequent amendments.
- Relevant payroll and public employment financial legislation.
- Applicable tax, withholding, social security, and statutory deduction requirements.

### Starting research sources

- https://mof.gov.ly/
- https://cbl.gov.ly/
- https://aladel.gov.ly/
- https://lawsociety.ly/
- https://security-legislation.ly/
- https://docs.frappe.io/erpnext/
- https://docs.frappe.io/framework/

These are starting points, not an exhaustive source list.

### Research questions

Determine:

- How the Libyan public budget is prepared.
- How revenues and expenditures are classified.
- How budget chapters are organized.
- How budget items and sub-items are coded.
- How annual appropriations are approved.
- How financial authorizations are issued.
- How funding is made available.
- How financial commitments are recorded.
- How available budget is calculated.
- How expenditure orders are approved and paid.
- How budget transfers are authorized.
- How supplementary appropriations work.
- How emergency expenditures are handled.
- How advances, deposits and guarantees are managed.
- How government revenues are collected.
- How expenditure is reported.
- How unspent balances are treated.
- How development projects are carried forward.
- How final accounts are produced.
- How government procurement affects budget execution.
- What documents, registers, signatures and approvals are required.

### Legal research requirements

For every material legal requirement, record:

- Law or regulation name.
- Number.
- Year.
- Article number.
- Relevant requirement.
- Official or authoritative source URL.
- Effective date.
- Amendment or repeal status.
- Applicable entity or jurisdiction.
- System implementation implication.
- Verification status.
- Open questions.

Create a legal compliance matrix connecting each verified requirement to:

- DocType.
- Field.
- Validation rule.
- Workflow.
- Permission.
- Report.
- Print format.
- Automated test.

Never convert an unverified interpretation into a mandatory production rule.

Where official evidence is insufficient, identify the missing information explicitly and make the affected rule configurable or inactive pending approval.

Distinguish clearly between legally mandated behavior, administrative practice, and architectural recommendations.

---

## 5. Phase Two — Public Finance Domain Model

Design the system around the complete public financial management lifecycle.

The following concepts must be represented explicitly and must not be treated as interchangeable:

| Concept | Arabic |
|---|---|
| Fiscal Year | السنة المالية |
| Public Budget | الميزانية العامة |
| Budget Chapter | الباب |
| Budget Item | البند |
| Budget Sub-item | نوع البند / البند الفرعي |
| Appropriation | الاعتماد المالي |
| Financial Authorization | التفويض المالي |
| Funding Release | التسييل المالي |
| Budget Reservation | حجز الاعتماد |
| Financial Commitment | الارتباط المالي |
| Expenditure Recognition | إثبات المصروف أو الالتزام المستحق |
| Payment Order | أمر الصرف |
| Actual Payment | الصرف الفعلي |
| Budget Transfer | المناقلة المالية |
| Supplementary Appropriation | الاعتماد الإضافي |
| Financial Controller | المراقب المالي |
| Financial Period Closing | إقفال الفترة المالية |
| Final Account | الحساب الختامي |

Verify the precise Arabic terminology and legal distinctions through research.

### Budget chapters

Support the common Libyan five-chapter classification:

1. الباب الأول — المرتبات وما في حكمها
2. الباب الثاني — المصروفات التسييرية والتشغيلية
3. الباب الثالث — التنمية والمشروعات
4. الباب الرابع — الدعم
5. الباب الخامس — الطوارئ

Investigate the distinction between the original statutory three-chapter classification and the five-chapter classification used in later budgetary practice and financial reporting.

Do not assume every entity uses all five chapters.

The classification system must support:

- Different fiscal years.
- Different government entities.
- Different budget laws.
- Changes to official classifications.
- Effective dates.
- Hierarchical coding.
- Additional or unavailable budget chapters.
- Historical classification versions.

The five chapters may be provided as initial configurable reference data, but official item codes must not be fabricated.

---

## 6. Phase Three — Target Architecture

Design a modular architecture containing the following logical layers:

### Layer 1: Existing ERPNext Accounting

Reuse:

- General Ledger.
- Payment Ledger.
- Chart of Accounts.
- Account.
- Company.
- Fiscal Year.
- Accounting Period.
- Accounting Dimensions.
- Finance Book, where justified.
- Cost Center.
- Journal Entry.
- Purchase Invoice.
- Payment Entry.
- Bank Reconciliation.
- Asset.
- Stock Ledger.

### Layer 2: Public Budget Management

Responsible for:

- Budget classification.
- Budget preparation.
- Approved appropriations.
- Budget revisions.
- Supplementary appropriations.
- Budget transfers.
- Financial authorizations.

### Layer 3: Budget Execution and Control

Responsible for:

- Funding availability.
- Reservations.
- Commitments.
- Expenditure control.
- Payment authorization.
- Budget availability validation.
- Budget execution balances.
- Carry-forward and closing.

### Layer 4: Integration Services

Responsible for safely connecting the public finance layer with ERPNext's native operational and accounting documents.

### Layer 5: Governance and Audit

Responsible for:

- Legal policies.
- Approval rules.
- Financial controller workflows.
- Segregation of duties.
- Audit trails.
- Compliance checks.
- Period locking.
- Exceptions.

### Layer 6: Financial Interfaces

Responsible for:

- Dashboards.
- Workspaces.
- Interactive finance pages.
- Budget explorer.
- Executive interfaces.
- Reports.
- Print formats.

Use Frappe extension mechanisms such as:

- `doc_events`
- `extend_doctype_class`, when appropriate
- Custom Fields
- Property Setters, only when needed
- Client scripts packaged with the application
- Workflows
- Fixtures
- Patches
- Permission hooks
- Scheduled tasks
- Whitelisted APIs
- Script Reports
- Query Reports
- Workspace
- Custom Desk Pages

Avoid unnecessary overrides of standard ERPNext controllers.

---

## 7. Phase Four — ERPNext Reuse and Gap Analysis

Create a detailed reuse matrix before implementing new DocTypes.

Evaluate whether each existing ERPNext component can be:

- Reused directly.
- Extended.
- Configured.
- Integrated with a new public finance DocType.
- Replaced only if absolutely necessary.

Analyze the following minimum components:

| ERPNext Component | Proposed Use |
|---|---|
| Company | Financial entity boundary |
| Fiscal Year | Fiscal calendar |
| Account | General ledger accounts |
| Cost Center | Organizational cost analysis |
| Accounting Dimension | Governmental classification and analytical reporting |
| Budget | Native accounting budget control where suitable |
| Material Request | Purchase initiation |
| Request for Quotation | Procurement |
| Supplier Quotation | Supplier comparison |
| Purchase Order | Contractual purchasing commitment |
| Purchase Receipt | Receipt of goods |
| Purchase Invoice | Supplier liability and accounting recognition |
| Payment Entry | Actual payment or receipt |
| Payment Order | Assess for grouped payment processing |
| Journal Entry | Accounting adjustments |
| Expense Claim | Employee expenditure reimbursement |
| Asset | Government fixed assets |
| Stock Entry | Inventory movements |
| Bank Transaction | Bank statement transactions |
| Bank Reconciliation | Bank verification |
| Project | Development projects |
| Salary Slip | Payroll, if Frappe HR is available |
| Payroll Entry | Payroll processing, if available |

Investigate the limitations of ERPNext's native Budget DocType.

Determine whether governmental budget control requires additional functionality for:

- Appropriations.
- Financial authorizations.
- Funding releases.
- Commitment accounting.
- Multiple budget control levels.
- Government expenditure classification.
- Budget transfers.
- Cash-based reporting.
- Capital expenditure.
- Multi-year development projects.

Avoid conflicting or duplicated native and custom budget validations.

Document the chosen source of truth for each financial measure.

---

## 8. Phase Five — Required DocTypes

The following DocType list represents required business capabilities, not an unconditional requirement to create every proposed DocType.

Reuse or merge existing entities where appropriate.

Use clear naming conventions consistent with EQAC.

### A. Master Data and Configuration

Evaluate and implement:

1. Public Finance Settings
2. Government Entity
3. Government Organizational Unit
4. Budget Classification Version
5. Budget Classification
6. Revenue Classification
7. Funding Source
8. Government Financial Account Mapping
9. Financial Policy
10. Financial Approval Rule
11. Legal Reference
12. Treasury Account Mapping

### Budget Classification

Prefer a hierarchical tree structure if it satisfies the domain requirements.

Suggested fields:

- Classification Code
- Arabic Name
- English Name
- Parent Classification
- Classification Type
- Revenue or Expenditure
- Classification Version
- Effective From
- Effective To
- Is Group
- Is Active
- Applicable Government Entity
- Legal Reference

Support at least:

- Chapter
- Item
- Sub-item

Allow additional hierarchy levels where official classifications require them.

Prevent duplicate codes within the appropriate classification scope.

### B. Budget Planning

Evaluate and implement:

1. Budget Preparation Cycle
2. Budget Proposal
3. Budget Proposal Item
4. Budget Review
5. Public Budget
6. Public Budget Item
7. Budget Revision
8. Appropriation
9. Supplementary Appropriation

Budget lines should support:

- Company.
- Government Entity.
- Fiscal Year.
- Department or Organizational Unit.
- Budget Chapter.
- Budget Item.
- Budget Sub-item.
- Funding Source.
- Project.
- Initial Requested Amount.
- Approved Amount.
- Revised Amount.
- Legal Reference.
- Supporting Documents.
- Explanatory Notes.

Distinguish proposed budgets from legally approved appropriations.

A draft or proposed budget must not create spending authority.

### C. Budget Execution

Evaluate and implement:

1. Financial Authorization
2. Financial Authorization Item
3. Funding Release
4. Funding Release Item
5. Budget Reservation
6. Financial Commitment
7. Financial Commitment Item
8. Commitment Adjustment
9. Commitment Release
10. Budget Transfer
11. Budget Transfer Item
12. Government Payment Order
13. Payment Allocation
14. Budget Execution Entry

### D. Treasury and Revenue

Evaluate and implement:

1. Government Revenue Assessment
2. Government Revenue Collection
3. Revenue Receipt
4. Treasury Advance
5. Advance Settlement
6. Government Deposit
7. Guarantee Register
8. Treasury Reconciliation

Use ERPNext Payment Entry, Journal Entry, and other existing financial documents where appropriate.

Do not create a second cash or bank ledger.

### E. Procurement and Development

Evaluate and implement additional capabilities for:

1. Procurement Plan.
2. Government Contract Register.
3. Contract Financial Allocation.
4. Contract Variation.
5. Contractor Payment Certificate.
6. Development Project Budget.
7. Project Funding Allocation.
8. Multi-year Project Commitment.

Reuse existing procurement and project management DocTypes whenever possible.

### F. Closing and Audit

Evaluate and implement:

1. Public Financial Period Closing
2. Fiscal Year Closing
3. Budget Carry Forward
4. Final Account
5. Financial Control Review
6. Financial Exception
7. Audit Finding
8. Audit Response

### DocType engineering requirements

For every new DocType define:

- Purpose.
- Master or transaction type.
- Fields and field types.
- Link relationships.
- Child tables.
- Naming series.
- Mandatory fields.
- Default values.
- Validation rules.
- Permissions.
- Workflow.
- Submission behavior.
- Cancellation behavior.
- Amendment behavior.
- Indexes.
- Uniqueness constraints.
- Print formats.
- Translations.
- Automated tests.

Financial transaction DocTypes should use Frappe's submittable document model where appropriate.

---

## 9. Phase Six — Government Budget Execution Engine

This is one of the most important parts of the system.

Implement a centralized budget control service that calculates financial availability consistently.

The control scope should be configurable and may include:

- Government Entity.
- Company.
- Fiscal Year.
- Budget Classification.
- Organizational Unit.
- Funding Source.
- Development Project.

### Budget measures

Maintain distinct measures for:

- Original appropriation.
- Supplementary appropriations.
- Transfers received.
- Transfers granted.
- Revised appropriation.
- Authorized amount.
- Released funding.
- Open reservations.
- Outstanding commitments.
- Recognized unpaid expenditures.
- Actual disbursements.
- Available budget.
- Available cash or funding.

### Revised appropriation

Conceptually:

Revised Appropriation =
    Original Appropriation
    + Supplementary Appropriations
    + Transfers In
    - Transfers Out
    + Other Legally Approved Adjustments

### Available balance

Design the budget availability formula based on the verified legal and accounting rules applicable to the entity.

A possible stage-based control model is:

Available to Commit =
    Revised Appropriation
    - Open Reservations
    - Outstanding Commitments
    - Recognized Unpaid Expenditures
    - Actual Expenditures

This formula is illustrative and valid only when these lifecycle balances are mutually exclusive.

Do not subtract the same obligation twice when it moves from reservation to commitment, invoice recognition, or payment.

Differentiate between:

- Available legal appropriation.
- Available commitment authority.
- Available authorized funding.
- Available cash.
- Accrued accounting expense.
- Actual cash disbursement.

An entity may have a valid appropriation without sufficient cash being released.

A payment must satisfy all applicable controls.

### Core service functions

Design supported service functions, such as:

- get_budget_balance()
- get_available_appropriation()
- get_available_commitment_authority()
- get_available_funding()
- validate_budget_availability()
- reserve_budget()
- release_reservation()
- create_commitment()
- adjust_commitment()
- settle_commitment()
- release_commitment()
- authorize_expenditure()
- validate_payment()
- reverse_budget_transaction()
- reconcile_budget_execution()

These names are suggested and should follow existing project conventions.

### Budget execution ledger

If a custom budget execution ledger is necessary, implement it as a controlled append-only event ledger.

It must not replace ERPNext GL Entry.

Every entry should contain:

- Financial entity.
- Fiscal year.
- Budget classification.
- Funding source.
- Relevant accounting dimensions.
- Transaction date.
- Event type.
- Amount.
- Currency.
- Company currency amount.
- Source DocType.
- Source document.
- Source row.
- Previous event or allocation reference.
- Reversal reference.
- Idempotency key.
- Creation timestamp.
- Responsible user.

Support traceable reversals rather than destructive financial edits.

Use balances derived from validated events or transactional projections that can be rebuilt and reconciled.

Never allow users to arbitrarily edit ledger balances.

### Concurrency and transactional integrity

Prevent double spending.

Handle:

- Concurrent budget reservations.
- Concurrent Purchase Order submissions.
- Concurrent payment approvals.
- Multiple users spending against the same budget line.
- Retried requests.
- Duplicate webhook delivery.
- Failed accounting postings.
- Document cancellation.
- Amendments.
- Partial settlements.
- Returns and refunds.

Use database transactions, appropriate row locking, unique constraints, deterministic lock ordering, and idempotent event creation.

Do not rely on a simple frontend check or an unlocked read-then-write balance check.

Ensure ERPNext document posting and related budget events remain consistent if any operation fails.

---

## 10. Phase Seven — Budget Preparation Workflow

Implement a complete annual budget preparation process.

Support:

1. Initiate a budget cycle.
2. Publish preparation instructions.
3. Open budget submissions for departments.
4. Enter requested amounts.
5. Import structured budget spreadsheets.
6. Compare with previous years.
7. Provide justification for changes.
8. Review and negotiate proposals.
9. Approve departmental budgets.
10. Consolidate proposals.
11. Produce the final budget proposal.
12. Record legally approved appropriations.
13. Activate budget execution.

Suggested workflow states:

- Draft
- Submitted for Review
- Under Financial Review
- Returned for Revision
- Department Approved
- Consolidated
- Pending Formal Approval
- Formally Approved
- Active
- Closed

The workflow must not confuse internal managerial approval with the legal approval of an appropriation.

Provide version history and comparisons between submitted, revised, and approved amounts.

---

## 11. Phase Eight — Financial Authorization and Funding

Implement separate workflows for:

### Financial Authorization

Arabic: التفويض المالي

Support:

- Authorization reference.
- Issuing authority.
- Receiving entity.
- Issue date.
- Fiscal year.
- Budget lines.
- Authorized amounts.
- Supporting official documents.
- Authorization validity.
- Revision or cancellation history.

### Funding Release

Arabic: التسييل المالي

Support:

- Funding release reference.
- Treasury or funding authority.
- Linked authorization.
- Release date.
- Released amount.
- Funding source.
- Receiving bank account.
- Actual bank transaction reference, if applicable.
- Partial funding releases.
- Reconciliation status.

Do not automatically generate accounting entries from a funding authorization or release notification unless an actual accounting event occurs.

Where money has actually moved, use appropriate ERPNext accounting documents.

Track both authorized funding and confirmed bank receipts.

---

## 12. Phase Nine — Expenditure Lifecycle

Implement a complete expenditure lifecycle.

Suggested lifecycle:

Requirement
    → Budget Availability Check
    → Reservation
    → Procurement or Financial Commitment
    → Financial Controller Review
    → Contract or Purchase Order
    → Delivery or Service Acceptance
    → Invoice Recognition
    → Payment Order
    → Payment Entry
    → Reconciliation
    → Final Settlement

Validate the actual order of legally required reviews and approvals before an entity enters into a binding financial commitment.

The system must support:

- Direct expenses.
- Procurement-based expenses.
- Recurring operating expenses.
- Capital expenditure.
- Development projects.
- Partial deliveries.
- Partial invoices.
- Multiple invoices against one commitment.
- Partial payments.
- Advance payments.
- Retention amounts.
- Statutory deductions.
- Contract variations.
- Supplier refunds.
- Returned goods.
- Cancelled commitments.
- Unused commitment releases.

Convert budget reservations to commitments without double counting.

Reduce the outstanding commitment when an invoice or qualifying expenditure event consumes it.

Reduce unpaid recognized expenditure when payment occurs.

Never allow Payment Entry creation to independently duplicate accounting or budget expense recognition.

---

## 13. Phase Ten — Budget Transfers and Supplementary Appropriations

Implement:

### Budget Transfer

Arabic: المناقلة المالية

Support:

- Transfer from budget line.
- Transfer to budget line.
- Transfer amount.
- Transfer reason.
- Legal authority.
- Approval documents.
- Transfer category.
- Within-item transfer.
- Within-chapter transfer.
- Cross-chapter transfer.
- Transfer effective date.

Rules:

- Validate source availability.
- Preserve total appropriation for ordinary transfers.
- Prevent unauthorized transfers.
- Apply effective-dated approval rules.
- Require the legally appropriate authority.
- Enforce applicable restrictions.
- Maintain a complete audit trail.
- Post paired budget events atomically.

### Supplementary Appropriation

Arabic: الاعتماد الإضافي

Support legally authorized increases to appropriations.

Do not treat a supplementary appropriation as an ordinary budget transfer.

Require official references, authority information, reasons, dates, and supporting documents.

No additional spending authority should arise until the relevant approval is valid and effective.

---

## 14. Phase Eleven — Revenue Management

Build a government revenue management capability integrated with ERPNext.

Research and support applicable revenue categories, potentially including:

- Government service fees.
- Administrative fees.
- Taxes.
- Fines.
- Licenses.
- Permits.
- Grants.
- Refunds and recoveries.
- Other public revenues.

Track separately:

- Estimated revenue.
- Assessed revenue.
- Collected revenue.
- Deposited revenue.
- Outstanding receivables.
- Revenue adjustments.
- Refunds.
- Revenue arrears.

Distinguish governmental revenue assessment from ordinary commercial Sales Invoice workflows.

Use native ERPNext documents when the accounting model is appropriate.

Support:

- Official receipt numbering.
- Collection location.
- Collection officer.
- Payment method.
- Revenue classification.
- Bank deposit reference.
- Supporting documents.
- Receipt cancellation or reversal.
- Daily collection reconciliation.

Implement strict controls over receipt numbering and cash collection.

Do not assume that every government revenue type is subject to identical accounting or tax treatment.

---

## 15. Phase Twelve — Treasury, Advances and Guarantees

Research the applicable rules for treasury accounts, advances, deposits, and guarantees.

Implement support for:

- Employee advances.
- Temporary advances.
- Permanent imprest accounts, where applicable.
- Advance settlement.
- Advance returns.
- Supplier advances.
- Security deposits.
- Tender guarantees.
- Performance guarantees.
- Retention amounts.
- Treasury account movements.
- Bank reconciliation.
- Cash reconciliation.
- Outstanding advance aging.

Prevent double recognition of expenses during advance issuance and subsequent settlement.

Map treasury transactions to ERPNext accounting documents based on their actual accounting nature.

Track outstanding advances and guarantee expirations.

Provide alerts for overdue settlements.

Never automatically execute external bank transfers unless a separately authorized and verified integration exists.

---

## 16. Phase Thirteen — Payroll and Chapter One

Integrate Chapter One expenditure with existing payroll functionality.

If Frappe HR is installed, investigate:

- Employee.
- Salary Structure.
- Salary Component.
- Salary Slip.
- Payroll Entry.
- Additional Salary.
- Employee Advance.
- Loan or deduction integrations.

Avoid recreating payroll calculations that are already supported.

Develop functionality for:

- Payroll budget allocation.
- Authorized employment positions.
- Payroll commitments.
- Monthly payroll expenditure.
- Allowances.
- Employer contributions.
- Statutory deductions.
- Payroll reconciliation.
- Chapter One budget variance.
- Payroll funding requirements.

Verify all applicable Libyan salary scales, contribution rates, and deduction regulations before implementing them.

Do not hard-code unverified rates.

Restrict access to employee salary and personal information.

Do not include personally identifiable salary information in public dashboards.

---

## 17. Phase Fourteen — Procurement and Government Contracts

Integrate government expenditure control with ERPNext procurement.

Support a lifecycle that may include:

- Procurement planning.
- Material Request.
- Financial availability certification.
- Request for Quotation or tender process.
- Supplier offers.
- Supplier evaluation.
- Award approval.
- Contract registration.
- Purchase Order.
- Receipt or service acceptance.
- Invoice.
- Payment authorization.
- Payment.
- Contract closure.

Research current Libyan administrative contracts regulations before implementing mandatory procedures.

Support configurable:

- Procurement methods.
- Legal thresholds.
- Tender requirements.
- Committee approvals.
- Evaluation requirements.
- Contract approval authority.
- Bid guarantees.
- Performance guarantees.
- Retention rates.
- Advance payment controls.
- Contract variations.

Reuse existing ERPNext procurement capabilities.

Where government-specific tendering functions are missing, develop only the necessary additional functionality.

Never treat a standard Purchase Order alone as proof of compliance with public procurement regulations.

---

## 18. Phase Fifteen — Development Projects and Multi-year Budgets

Provide comprehensive Chapter Three support.

Integrate with ERPNext Project where appropriate.

Support:

- Development project register.
- Total approved project cost.
- Annual project appropriation.
- Multi-year allocations.
- Funding schedules.
- Contract commitments.
- Physical completion percentage.
- Financial completion percentage.
- Contractor payment certificates.
- Variations.
- Outstanding commitments.
- Project delays.
- Carry-forward.
- Final project financial closure.

Track the distinction between:

- Total legally approved project cost.
- Current fiscal year allocation.
- Amount committed.
- Amount invoiced.
- Amount paid.
- Future year requirements.

Do not allow a multi-year commitment to automatically exceed the legally authorized project cost or annual authority.

Carry-forward rules must follow verified applicable legislation.

---

## 19. Phase Sixteen — Accounting Integration

Design a robust integration between the government budget layer and ERPNext accounting.

### Chart of Accounts

Do not confuse government budget classification with the Chart of Accounts.

The system should support mappings between:

- Budget classification.
- ERPNext account.
- Cost center.
- Funding source.
- Government entity.
- Project.
- Accounting dimensions.

Support one-to-many and conditional mappings when required.

Mappings should be versioned and effective-dated.

Only approved and valid mappings may be used for posting.

### Financial documents

Integrate with:

- Purchase Invoice.
- Payment Entry.
- Journal Entry.
- Sales Invoice, only where applicable.
- Expense Claim.
- Asset-related transactions.
- Stock-related transactions.

Support line-level budget classification.

One document may contain multiple budget items.

Preserve the exact source allocation across:

- Purchase Order items.
- Purchase Invoice items.
- Payment allocations.
- Tax and charge allocation.
- Deductions.
- Returns.
- Credit or debit notes.
- Cancellations.

### Accounting rules

- Do not insert GL Entry records manually.
- Do not manipulate Payment Ledger Entry directly.
- Use standard ERPNext posting mechanisms.
- Respect immutable-ledger and reversal behavior where configured.
- Respect accounting-period restrictions.
- Respect currency precision.
- Preserve company and account boundaries.
- Do not create unbalanced journal entries.
- Reuse ERPNext bank and payment functionality.

Research whether the applicable government accounting model is cash-based, modified cash-based, accrual-based, or a combination.

Do not assume IPSAS adoption or any other accounting standard without evidence.

Support statutory budget reporting separately from general ledger recognition when different accounting bases are required.

Provide reconciliation between the official budget execution view and ERPNext accounting records.

---

## 20. Phase Seventeen — Roles, Permissions and Workflows

Implement role-based access control and segregation of duties.

Suggested roles:

- Public Finance Administrator
- Budget Officer
- Department Budget Officer
- Budget Manager
- Government Accountant
- Financial Controller
- Financial Controller Assistant
- Payment Approver
- Treasury Officer
- Revenue Collection Officer
- Procurement Officer
- Contract Manager
- Project Finance Officer
- Financial Director
- Internal Auditor
- External Auditor
- Executive Viewer

Arabic role labels must be provided.

### Security requirements

- A requester should not approve their own request where prohibited.
- A creator should not independently authorize and execute their own payment.
- Financial controller approval must be required where legally applicable.
- Enforce organizational and company-level permissions.
- Restrict cross-entity document access.
- Restrict unauthorized report access.
- Restrict sensitive payroll and bank information.
- Prevent unauthorized changes to approval rules.
- Record all financial approvals and rejections.
- Require reasons for cancellation and rejection.
- Support authorized delegation with effective dates.
- Prevent client-side bypass of financial controls.
- Validate permissions in APIs and background jobs.

Use Frappe's permission system, User Permissions, and Workflows.

Implement additional server-side checks only where necessary.

Avoid using `ignore_permissions=True` as a general solution.

Approval thresholds must be configurable, legally referenced, and effective-dated.

---

## 21. Phase Eighteen — Professional Financial UI and UX

Create a professional Arabic-first financial management experience.

The UI must feel like a modern enterprise governmental finance platform, not simply a list of Frappe DocTypes.

Follow the existing EQAC design language.

Prefer existing frontend technologies and components already used by EQAC.

Support:

- Arabic.
- Full RTL layout.
- English translations.
- Libyan dinar formatting.
- Responsive design.
- Accessibility.
- Clear financial status indicators.
- Professional data tables.
- Powerful filtering.
- Drill-down navigation.
- Transparent budget calculations.
- Loading states.
- Empty states.
- Clear validation messages.

### Main workspace

Create a workspace named:

المالية الحكومية

Public Financial Management

Organize it into:

- لوحة القيادة المالية
- إعداد الميزانية
- الاعتمادات المالية
- التفويضات والتسييل
- الارتباطات المالية
- تنفيذ المصروفات
- أوامر الصرف
- الإيرادات
- الخزانة والحسابات
- المرتبات
- المناقلات
- العقود والمشروعات
- الرقابة المالية
- التقارير
- الحساب الختامي
- الإعدادات

### Required custom pages

Evaluate and implement:

1. Public Finance Dashboard
2. Budget Explorer
3. Budget Preparation Center
4. Budget Execution Monitor
5. Financial Authorization Center
6. Commitment Management Center
7. Payment Order Center
8. Revenue Collection Dashboard
9. Treasury Dashboard
10. Financial Controller Cockpit
11. Development Projects Dashboard
12. Budget Transfer Center
13. Financial Closing Center
14. Audit and Compliance Dashboard
15. Executive Financial Dashboard

Use native Frappe Desk forms and lists where sufficient.

Create custom pages when they offer meaningful improvements to financial workflows.

Do not unnecessarily replace native document interfaces.

---

## 22. Main Finance Dashboard Specification

Provide an executive summary showing:

- Original budget.
- Revised budget.
- Financial authorizations.
- Released funds.
- Reservations.
- Outstanding commitments.
- Recognized expenditures.
- Actual disbursements.
- Available appropriations.
- Available funding.
- Collected revenue.
- Pending approvals.

Include:

- Budget execution by chapter.
- Budget utilization by department.
- Monthly spending trends.
- Approved versus actual amounts.
- Funding availability.
- Revenue targets versus collection.
- Outstanding liabilities.
- Expiring commitments.
- Budget overspending risks.
- Pending financial controller reviews.
- Overdue advances.
- Development project progress.

All financial charts and indicators must support drill-down into the underlying transactions.

Do not display mock statistics in production.

Every KPI must have a documented definition and source.

---

## 23. Budget Explorer

Implement an interactive hierarchical budget explorer.

Example structure:

Government Entity
    ├── Chapter One
    │   ├── Budget Item
    │   │   ├── Sub-item
    │   │   └── Sub-item
    ├── Chapter Two
    ├── Chapter Three
    ├── Chapter Four
    └── Chapter Five

Display:

- Code.
- Name.
- Original appropriation.
- Revised appropriation.
- Authorized amount.
- Released funding.
- Reserved amount.
- Outstanding commitments.
- Actual disbursement.
- Recognized unpaid expenditure.
- Available balance.
- Execution percentage.
- Status.

Support:

- Expand and collapse.
- Search.
- Entity filters.
- Fiscal year filters.
- Department filters.
- Funding source filters.
- Project filters.
- Date filters.
- Export.
- Drill-down.
- Historical comparison.

Prevent double counting during hierarchical aggregation.

Group nodes should aggregate their children accurately.

---

## 24. Financial Controller Cockpit

Create a dedicated interface for:

المراقب المالي

The cockpit should show:

- Pending expenditure requests.
- Pending commitments.
- Financial availability certificates.
- Purchase requests requiring approval.
- Contracts requiring financial review.
- Payment orders awaiting approval.
- Budget transfer requests.
- Insufficient budget warnings.
- Unauthorized classification warnings.
- Missing supporting documents.
- Financial exceptions.
- Previously approved and rejected transactions.

Allow authorized users to open a request and inspect:

- Requested amount.
- Relevant appropriation.
- Revised budget.
- Available balance.
- Existing commitments.
- Available funding.
- Applicable approval policy.
- Supporting documents.
- Accounting mapping.
- Legal reference.
- Previous approval history.

Provide approval, rejection, and return-for-correction actions where permitted.

All actions must use server-enforced workflow transitions.

The interface must not allow users to bypass legal or financial validation rules.

---

## 25. Phase Nineteen — Required Reports

Research official reporting formats used by applicable Libyan government entities.

Build reports using ERPNext's existing report infrastructure.

Use Query Reports where appropriate and Script Reports for complex calculations.

Every report should support relevant filters, permissions, and drill-down.

### Budget preparation

1. مشروع الميزانية
2. تقديرات الإيرادات
3. تقديرات المصروفات
4. مقارنة تقديرات الميزانية بالسنوات السابقة
5. الميزانية المعتمدة

### Budget execution

6. موقف تنفيذ الميزانية
7. الاعتمادات الأصلية والمعدلة
8. الموقف المالي حسب الأبواب
9. الموقف المالي حسب البنود
10. الموقف المالي حسب الجهات والأقسام
11. الاعتمادات المتاحة
12. الارتباطات المالية القائمة
13. سجل الارتباطات المالية
14. المصروفات الفعلية
15. المصروفات المستحقة غير المسددة
16. الانحراف عن الميزانية
17. نسبة تنفيذ الميزانية

### Authorizations and funding

18. سجل التفويضات المالية
19. التفويضات غير المستخدمة
20. سجل التسييل المالي
21. مقارنة التفويضات بالتسييل
22. موقف التمويل المتاح

### Treasury and expenditure

23. سجل أوامر الصرف
24. أوامر الصرف غير المنفذة
25. حركة الحسابات المصرفية
26. كشف المصروفات الشهرية
27. حركة الخزانة
28. الذمم الدائنة
29. العهد والسلف القائمة
30. التسويات المالية والمصرفية

### Revenue reports

31. سجل الإيرادات
32. الإيرادات المقدرة والمحصلة
33. الإيرادات حسب المصدر
34. المتبقي من الإيرادات المستحقة
35. حركة التحصيل اليومية
36. تسويات التحصيل والإيداع

### Transfers and adjustments

37. سجل المناقلات المالية
38. الاعتمادات الإضافية
39. تاريخ تعديلات الميزانية
40. الاعتمادات قبل وبعد المناقلات

### Contracts and development

41. الموقف المالي للعقود
42. الارتباطات التعاقدية
43. موقف تنفيذ ميزانية التنمية
44. المدفوعات للمقاولين
45. المشروعات متعددة السنوات
46. الالتزامات المرحلة

### Payroll

47. موقف الباب الأول
48. تنفيذ ميزانية المرتبات
49. مقارنة المرتبات المعتمدة والمنصرفة

### Closing and audit

50. الحساب الختامي
51. الاعتمادات غير المستخدمة
52. الاعتمادات المرحلة
53. سجل الاستثناءات المالية
54. سجل المراجعة المالية
55. كشف التسوية بين الميزانية ودفتر الأستاذ العام
56. تقرير المطابقة بين أوامر الصرف والمدفوعات

Consolidate overlapping reports where useful.

Do not create redundant reports merely to satisfy the numeric list.

For example, one comprehensive Budget Execution Report may support chapter, item, organizational unit, and funding source views through configurable grouping.

Reuse standard ERPNext financial reports for:

- General Ledger.
- Trial Balance.
- Balance Sheet.
- Profit and Loss, where relevant.
- Cash Flow.
- Accounts Payable.
- Accounts Receivable.

These native statements do not replace statutory governmental budget reports.

### Report quality requirements

- Arabic column labels.
- Proper currency precision.
- Fiscal year filtering.
- Company filtering.
- Organizational permissions.
- Opening balances.
- Period movements.
- Closing balances.
- Totals and subtotals.
- Excel export.
- PDF export where appropriate.
- Printability.
- Drill-down to source transactions.
- Documented calculation logic.

---

## 26. Phase Twenty — Official Documents and Print Formats

Research the actual official document formats used in Libyan public financial administration.

Build configurable print formats for:

- مشروع الميزانية
- الاعتماد المالي
- التفويض المالي
- إشعار التسييل المالي
- طلب حجز اعتماد
- شهادة توفر الاعتماد المالي
- الارتباط المالي
- طلب الصرف
- أمر الصرف
- سند القبض
- سند الدفع
- المناقلة المالية
- الاعتماد الإضافي
- تسوية العهدة
- شهادة الدفعة للمقاول
- الموقف المالي
- الحساب الختامي
- محضر الإقفال المالي

Support:

- Entity logo.
- Entity name.
- Official document number.
- Date.
- Fiscal year.
- References.
- Arabic amount formatting.
- Amount in words, if needed.
- Supporting document references.
- Applicable signature sections.
- Approval history.
- Print status.
- Page numbering.
- Document verification reference.

Official forms must be verified against authorized samples.

Where no verified template is available, clearly label the print format as a proposed internal template, not an official government form.

Use Frappe Print Format and supported PDF generation mechanisms.

---

## 27. Phase Twenty-One — Financial Closing and Final Accounts

Implement monthly and annual budget closing procedures.

Support:

- Period locking.
- Pending invoice reviews.
- Pending payment reviews.
- Outstanding commitment reviews.
- Revenue reconciliation.
- Bank reconciliation.
- Outstanding advance settlement.
- Asset reconciliation.
- Budget ledger reconciliation.
- General ledger reconciliation.
- Review of unspent appropriations.
- Carry-forward eligibility.
- Development project continuation.
- Final account generation.
- Closing approvals.

Differentiate between ERPNext accounting-period closing and public budget closing.

Do not automatically cancel remaining appropriations or carry forward funds without the applicable legal authority.

Produce a closing checklist and retain evidence of every closing decision.

Prevent unauthorized backdated transactions after a period is closed.

Allow controlled correction procedures only where legally and operationally permitted.

---

## 28. Phase Twenty-Two — Auditability and Financial Governance

Implement full traceability across the system.

Every financial amount should be traceable to:

- Approved appropriation.
- Budget revision.
- Authorization.
- Funding release.
- Reservation.
- Commitment.
- Contract or Purchase Order.
- Invoice.
- Payment Order.
- Payment Entry.
- General Ledger posting.
- Financial approval history.

Maintain:

- Creation and modification history.
- Workflow transition history.
- Supporting evidence.
- Original transaction references.
- Reversal history.
- Amendment history.
- Responsible users.
- Effective financial policies.

Protect audit records from ordinary user modification.

Build reconciliation utilities to detect:

- Orphan budget entries.
- Missing ERPNext source documents.
- Duplicate budget events.
- Unbalanced budget transfers.
- Incorrect commitment settlements.
- Unauthorized spending.
- Negative available balances.
- Cross-company inconsistencies.
- Unmapped accounts.
- Payment mismatches.
- Classification inconsistencies.

Provide exception reports and controlled repair processes.

Do not silently modify submitted financial records.

---

## 29. Phase Twenty-Three — API and Integration Architecture

Expose secure, documented APIs where necessary.

Potential capabilities:

- Retrieve budget classification.
- Retrieve available appropriation.
- Retrieve authorized funding.
- Retrieve commitments.
- Retrieve budget execution.
- Retrieve pending approvals.
- Retrieve expenditure status.
- Retrieve dashboard statistics.
- Validate a proposed transaction.
- Retrieve financial document references.

APIs must:

- Respect authentication and authorization.
- Be company and entity scoped.
- Validate all inputs.
- Enforce document permissions.
- Prevent unauthorized financial changes.
- Support safe pagination.
- Avoid exposing confidential financial or employee information.
- Provide meaningful error messages.
- Use idempotency for externally initiated transactions.

Provide read-oriented interfaces that can later support an authorized AI financial assistant.

Do not allow autonomous AI access to approve or execute financial transactions.

---

## 30. Phase Twenty-Four — Database and Performance

Design for enterprise-scale financial data.

Consider:

- Large numbers of budget lines.
- Multiple companies.
- Multiple government entities.
- Many fiscal years.
- Large procurement volumes.
- Historical reports.
- Concurrent financial transactions.

Implement appropriate:

- Database indexes.
- Unique constraints.
- Efficient aggregations.
- Batched queries.
- Pagination.
- Permission-aware filtering.
- Background processing.
- Cache invalidation.
- Incremental balance projections, if justified.

Avoid N+1 database queries.

Do not implement reports using inefficient per-row document loading.

Financial authorization and budget availability checks must always use authoritative, transactionally consistent data.

Do not rely on stale caches to authorize expenditure.

Test report performance using realistic synthetic datasets.

---

## 31. Phase Twenty-Five — Automated Testing

Implement comprehensive automated tests.

### Unit tests

Test:

- Budget balance calculations.
- Appropriation calculations.
- Authorization limits.
- Funding limits.
- Commitment calculations.
- Budget transfer calculations.
- Revenue calculations.
- Currency precision.
- Accounting mappings.
- Legal policy resolution.
- Hierarchical aggregation.

### Integration tests

Test full workflows involving:

- Material Request.
- Purchase Order.
- Purchase Receipt.
- Purchase Invoice.
- Payment Entry.
- Journal Entry.
- Expense Claim.
- Payroll, if installed.
- Budget transfers.
- Financial authorizations.
- Funding releases.
- Revenue collection.

### Mandatory financial scenarios

Test at least the following:

1. Spending within an approved budget.
2. Spending outside an approved budget.
3. Spending against an unapproved budget.
4. Reservation followed by commitment.
5. Partial commitment settlement.
6. Multiple payments against one invoice.
7. Multiple invoices against one commitment.
8. Purchase Order cancellation.
9. Invoice cancellation.
10. Payment cancellation.
11. Returns and refunds.
12. Budget transfer with sufficient availability.
13. Budget transfer with insufficient availability.
14. Unauthorized cross-chapter transfer.
15. Supplementary appropriation.
16. Financial authorization below the appropriation limit.
17. Payment exceeding released funding.
18. Multi-line documents with different budget classifications.
19. Simultaneous spending requests.
20. Duplicate financial event prevention.
21. Failed ERPNext posting rollback.
22. Closed fiscal period.
23. Unauthorized user attempting approval.
24. Cross-company information leakage.
25. Partial funding release.
26. Multi-year development project.
27. Advance settlement.
28. Budget and GL reconciliation.
29. Foreign currency transactions.
30. Classification version changes.

### Example numerical test

Use the following synthetic scenario:

Original Appropriation: 1,000,000 LYD
Supplementary Appropriation: 100,000 LYD
Transfer In: 50,000 LYD
Transfer Out: 75,000 LYD

Expected Revised Appropriation: 1,075,000 LYD

Assuming a mutually exclusive stage-based control model:

Open Reservations: 50,000 LYD
Outstanding Commitments: 200,000 LYD
Recognized Unpaid Expenditure: 100,000 LYD
Actual Disbursements: 300,000 LYD

Expected Available Appropriation: 425,000 LYD

When 50,000 LYD moves from outstanding commitment to recognized unpaid expenditure:

- Outstanding commitments must decrease by 50,000 LYD.
- Recognized unpaid expenditure must increase by 50,000 LYD.
- Available appropriation must remain unchanged.

When 50,000 LYD of recognized unpaid expenditure is paid:

- Recognized unpaid expenditure must decrease by 50,000 LYD.
- Actual disbursements must increase by 50,000 LYD.
- Available appropriation must remain unchanged.

Verify that no obligation is counted twice.

### Frontend tests

Test:

- Arabic RTL rendering.
- Dashboard loading.
- Filters.
- Budget tree expansion.
- Report drill-down.
- Workflow actions.
- Validation errors.
- Responsive layouts.
- Permissions.
- Print formats.

Whenever browser automation is available, use it to inspect and verify important workflows.

Do not claim a feature works unless it has actually been tested.

---

## 32. Phase Twenty-Six — Configuration and Deployment

All required configuration should be reproducible from the EQAC repository.

Package relevant:

- DocTypes.
- Custom Fields.
- Workflows.
- Roles.
- Permissions.
- Workspaces.
- Reports.
- Print Formats.
- Translations.
- Patches.
- Setup utilities.
- Default configuration.
- Tests.

Ensure setup processes are idempotent.

Support fresh installation and migration of existing EQAC installations.

Investigate deployment requirements using the actual bench environment.

Respect the existing Git repository and uncommitted user changes.

Do not:

- Reset the user's repository.
- Discard existing modifications.
- Modify unrelated applications.
- Run destructive database operations.
- Migrate a production site without authorization.
- Load synthetic fixtures into production.
- Make irreversible accounting changes.

Perform development and testing on a safe development or staging site.

If deployment requires a backup, migration, or production configuration change, document the exact procedure and obtain authorization before executing it.

---

## 33. Phase Twenty-Seven — Data Import and Initial Setup

Build an onboarding process for government entities.

The onboarding process should support:

1. Selecting or creating an existing ERPNext Company.
2. Configuring the fiscal year.
3. Configuring government organizational units.
4. Importing official budget classifications.
5. Configuring account mappings.
6. Importing approved budget appropriations.
7. Importing existing authorizations.
8. Importing funding releases.
9. Importing outstanding commitments.
10. Importing opening advances and balances.
11. Configuring permissions.
12. Configuring financial policies.
13. Validating all imported records.
14. Producing an onboarding reconciliation report.

Provide Excel or CSV import templates.

Import features must support:

- Preview.
- Validation.
- Duplicate detection.
- Error reports.
- Dry run.
- Controlled approval.
- Historical effective dates.
- Reconciliation totals.

Clearly distinguish synthetic demonstration data from verified official reference data.

Never automatically approve imported financial documents unless there is an explicitly authorized migration process.

---

## 34. Phase Twenty-Eight — Required Documentation

Create documentation inside the EQAC repository.

Suggested structure:

docs/public_finance/
    README.md
    ENVIRONMENT_ASSESSMENT.md
    LEGAL_RESEARCH.md
    LEGAL_COMPLIANCE_MATRIX.md
    REQUIREMENTS.md
    ERPNext_REUSE_MATRIX.md
    ARCHITECTURE.md
    DATA_MODEL.md
    ACCOUNTING_INTEGRATION.md
    BUDGET_ENGINE.md
    BUDGET_EVENT_MATRIX.md
    WORKFLOWS.md
    PERMISSIONS.md
    REPORT_CATALOG.md
    PRINT_FORMATS.md
    API_REFERENCE.md
    TEST_PLAN.md
    MIGRATION_GUIDE.md
    DEPLOYMENT_GUIDE.md
    USER_GUIDE_AR.md
    DECISIONS.md
    KNOWN_LIMITATIONS.md
    IMPLEMENTATION_STATUS.md

Document:

- Architecture diagrams.
- Entity relationship diagrams.
- Financial transaction flow diagrams.
- State transitions.
- Event lifecycle matrix.
- Accounting posting matrix.
- Budget consumption matrix.
- Cancellation and reversal matrix.
- Permission matrix.
- Legal requirement traceability.
- Setup instructions.
- User instructions.
- Known limitations.
- Pending legal confirmations.

Use Mermaid diagrams where useful.

Provide an Arabic user guide suitable for financial staff.

---

## 35. Implementation Roadmap

Implement in dependency-aware vertical slices.

### Milestone 0 — Discovery

- Inspect existing EQAC.
- Research legal sources.
- Analyze ERPNext v16.
- Produce gap analysis.

### Milestone 1 — Foundation

- Public finance configuration.
- Budget classification.
- Government entity configuration.
- Account mappings.
- Permissions.
- Initial workspace.

### Milestone 2 — Core Budget Management

- Budget preparation.
- Public budget.
- Appropriations.
- Approvals.
- Initial budget explorer.

### Milestone 3 — Budget Execution Engine

- Reservations.
- Commitments.
- Budget event ledger.
- Availability controls.
- Concurrency protection.
- Automated tests.

### Milestone 4 — Expenditure Integration

- Financial authorizations.
- Funding releases.
- Purchase Order integration.
- Purchase Invoice integration.
- Payment orders.
- Payment Entry integration.
- Cancellation and reversal handling.

### Milestone 5 — Budget Adjustments

- Budget transfers.
- Supplementary appropriations.
- Revision history.
- Approval policy engine.

### Milestone 6 — Treasury and Revenue

- Revenue collection.
- Advances.
- Guarantees.
- Treasury reconciliation.

### Milestone 7 — Procurement and Development

- Government contracts.
- Financial allocation.
- Development projects.
- Multi-year commitments.
- Payroll integration where available.

### Milestone 8 — Financial Interfaces

- Financial dashboard.
- Budget explorer.
- Financial controller cockpit.
- Treasury dashboard.
- Executive dashboard.
- Audit interfaces.

### Milestone 9 — Reports and Documents

- Governmental financial reports.
- Printable financial documents.
- Excel export.
- Arabic translations.

### Milestone 10 — Financial Closing

- Period closing.
- Fiscal year closing.
- Carry-forward.
- Final accounts.
- Reconciliation.

### Milestone 11 — Production Readiness

- Security testing.
- Concurrency testing.
- Performance testing.
- Migration testing.
- Browser verification.
- Documentation.
- Financial acceptance scenarios.

---

## 36. Working Method

Maintain a persistent implementation status file.

For each milestone record:

- Objectives.
- Completed tasks.
- Files created.
- Files modified.
- DocTypes created.
- Existing ERPNext components reused.
- Architecture decisions.
- Legal research findings.
- Tests executed.
- Test results.
- Known issues.
- Next actions.

Continue from the last completed milestone when the session resumes.

Do not repeat completed work unnecessarily.

If a dependency or legal requirement is blocked, document the issue and continue implementing independent, verified functionality.

Request clarification only where a missing decision materially affects financial integrity, legal compliance, data safety, or the existing architecture.

Do not repeatedly stop to request confirmation for ordinary implementation decisions.

---

## 37. Definition of Done

The project is considered technically complete only when:

- Government budget classifications are supported.
- Annual budgets can be prepared and approved.
- Appropriations can be recorded and controlled.
- Financial authorizations and funding releases can be tracked.
- Reservations and commitments work correctly.
- Budget overspending is prevented.
- Unauthorized financial transactions are blocked.
- Budget transfers are traceable.
- Supplementary appropriations are supported.
- ERPNext accounting integration works correctly.
- Payments are reconciled with budget execution.
- Government revenues can be tracked.
- Advances and guarantees can be managed.
- Government contracts and development projects are supported.
- Arabic financial interfaces are usable.
- Required financial reports are available.
- Required print formats are available.
- Fiscal closing and final accounts are supported.
- Financial permissions are enforced.
- Cancellation and reversal scenarios are tested.
- Concurrent transactions cannot cause double spending.
- Financial calculations reconcile correctly.
- Existing EQAC functionality remains intact.
- New functionality is documented.
- Automated tests pass.
- Known limitations are explicitly documented.

Production approval additionally requires review and sign-off by authorized Libyan public finance professionals and the relevant governmental entity.

Technical completion must not be presented as independent legal certification.

---

## 38. Final Instructions

Approach this as the development of a serious national-grade public financial management platform, not a simple ERP customization.

Be ambitious, but remain practical.

Prefer reuse over reinvention.

Prefer financial correctness over visual complexity.

Prefer verified legal requirements over assumptions.

Prefer maintainable architecture over unnecessary abstraction.

Prefer traceable financial events over editable balances.

Prefer server-side enforcement over frontend-only validation.

Understand the existing system first.

Research the applicable Libyan financial regulations thoroughly.

Make architectural decisions based on evidence.

Then design and implement the system incrementally inside `eqac`.

Do not merely provide recommendations or a theoretical roadmap.

Start the discovery and research phase immediately, create the implementation documentation, and proceed with actual development and testing.

Your final objective is to transform EQAC into a robust, secure, auditable and legally configurable Libyan governmental financial management system powered by Frappe v16 and ERPNext v16.
