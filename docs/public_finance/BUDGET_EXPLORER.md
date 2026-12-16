# Budget explorer

Open مستكشف الميزانية under الميزانية وتنفيذها. Supply an entity, fiscal year and cutoff. Limit to one department if required. Search matches a whole path by code, Arabic name or English name. Matching a parent includes its descendants. Matching an item recalculates visible subtotals from the matches only.

[Arabic example](diagrams/explorer.html)

## Reconciliation

- Read submitted annual appropriations effective by the cutoff and replay their submitted events through that date using the budget position report. Both reports use the same company, department and document permissions. Each classification profile also requires read access.
- Each approved line contributes once to every ancestor. Keys contain classification profile, currency and code. A repeated child in different appropriations remains separately linked. Unallocated branches do not appear.
- Each group is a subtotal. Sum only the top level or only rows with an appropriation reference. Summing every row in the tree or a hierarchical export would count the same money more than once. The flat budget position report provides individual lines for unrestricted summing.
- Execution rate is 100 times disbursed divided by revised allocation, rounded to two decimals after aggregation. A zero denominator has no rate. Status describes availability, without inferring approval or release.
- Optional earlier cutoff shows earlier available and disbursed values plus changes. A line not yet effective contributes zero at the earlier cutoff. These figures replay currently submitted records. They do not reconstruct the previous state of subsequently cancelled records.

## Lab reproduction

After the initial training seed, run `env/bin/python apps/eqac/scripts/seed_report_preview.py --chapters` once from the isolated lab. It creates a separate 2025 training year with DEMO codes, five roots, five intermediate groups and ten expense lines. These codes have no official standing. The total is 22,500 LYD. Use the 2025-12-31 cutoff and compare with the flat budget position. The 2026 unassigned example remains separate.

Remaining verification includes large data sets, exported files and Arabic accessibility. Project and funding filters now use the [approved annual line](PROJECTS.md). Funding on an authorization alone cannot establish the source of every expense.
