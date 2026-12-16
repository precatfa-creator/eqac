# Development projects and funding

[Arabic project and funding flow](diagrams/project-scope.html)

## Annual line controls

1. Select a native ERPNext Project on a proposal item when the line is dedicated to that project. Only an open, active project of the same company visible to the acting user is accepted. The funding source is an optional trimmed identifier on the proposal line.
2. The annual appropriation copies the requested amount, project and funding source from the submitted proposal by classification code. The server replaces client values. Both proposed internal print layouts show the assigned identifiers.
3. For an attributed line, a reservation, commitment, authorization or funding release checks the project again. An explicit funding source must match the authorization or release. Transfers cannot change either dimension. Project status checks do not prevent reversal of existing transactions.
4. With native posting enabled, an order line matched to a project commitment must carry the approved project. An invoice line must agree with the linked order item. ERPNext owns the GL entry. The test checks its project reference.
5. Budget position, chapter position and explorer filter by the approved dimensions before aggregation. An exact match excludes lines with no assignment. The report does not infer a source from an individual release. Existing unassigned lines remain visible when filters are empty.

## Multi-year project budget

[Arabic multi-year flow](diagrams/multiyear.html)

1. An EQAC Project Budget records the legally approved total cost of one active ERPNext Project, the issuing authority, a private approval document and one annual ceiling per fiscal year. Annual ceilings may not add up to more than the total cost. A different reviewer submits it. Only one submitted budget may exist per project.
2. Submitting an appropriation that names the project, or a supplementary appropriation on one of its lines, is rejected when the project's revised appropriations for that fiscal year (approved plus net supplementary, across all appropriations) would exceed the year's ceiling. A year without a ceiling has a limit of zero. Because the ceilings add up to no more than the total cost, appropriations over all years cannot exceed the total either. Commitments were already limited to each line's revised appropriation, so they are limited by the project authority as well.
3. A project budget submitted after appropriations exist must already cover them. It cannot be cancelled while a submitted appropriation names the project. Projects without a submitted budget keep only the annual controls.
4. Every path that changes project authority first locks the Project row and then reads usage with locking reads, so concurrent submissions are serialized. A project budget submission racing a supplementary on the same project can deadlock. InnoDB then aborts one side without writing anything.
5. The report المشروعات متعددة السنوات (EQAC Multiyear Projects) shows, for each submitted project budget, the approved total cost, revised appropriations to date over all years up to the selected year, the current year allocation, outstanding commitments, invoiced and paid amounts, future year ceilings, unappropriated cost, ERPNext physical completion (through Project permissions) and financial completion as paid over total cost.

## Boundaries

Approved total cost and annual ceilings are implemented. Cost revisions, contract commitments spanning years, contractor payment certificates, variations, carry-forward (pending verified legislation), project delays and final financial closure are outstanding. The current distinct-code rule allows one project and one funding source per classification in an appropriation. Separate appropriations may share that code. The funding source identifier has no authoritative code registry yet.

Read access to the budget document includes the project identifier on its lines. This does not grant access to the Project document. Project users and reviewers need appropriate project permissions. The app does not assign these roles on production.
