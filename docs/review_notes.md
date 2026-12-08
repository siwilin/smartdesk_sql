# Review decisions

Current conclusions are maintained in [findings](findings.md); the detailed source
review and historical execution record are in [consolidated_review.md](consolidated_review.md).

## Sources and execution

The original academic Snowflake SQL is preserved byte-for-byte. The assignment
(14 pages) and report (9 pages) were text-extracted locally in the 2026-12-04 review,
with selected definition/result pages visually inspected. Academic materials remain
private. CSVs match their original archive entries. The observed read-only PostgreSQL
execution confirmed the selected aggregates in 129 checks, with zero differences.

Legacy outputs did not capture an execution-time manifest. Their observed execution
is historical evidence; old SQL hashes were calculated during comparison and do not
bind the original executed input. The revised runner captures SQL before sending it,
records actual sent SQL and hashes each output under a unique run ID. Offline
comparison rejects changed SQL, changed outputs and mismatched run IDs. No revised
runner execution is claimed until it actually runs against PostgreSQL.

## SQL and metric decisions

- PostgreSQL adaptation removes Snowflake context commands without modifying the original.
- EXISTS filters eligible accounts without multiplying sales through forecasts.
- Facts are aggregated independently before the actual/projected profit full join.
- Missing values remain NULL. Complete services are unknown if any component is absent.
- Decimal division and NULLIF protect percentage denominators.
- Country averages report their non-null row denominator and observed account count.
- Sales grain is observed account/category/quarter. Forecast candidate account/category/year
  repeats in 7 groups containing 14 rows. Extended uniqueness is observed only.
- Forecast means projected profit in dollars; age is in days. Actual/projected years
  differ. This is not realised growth, revenue recurrence or forecast accuracy.
- No data repair, keys, constraints, reimports or deduplication were performed.

## Public demonstration

The synthetic generator contains independent fictional records and tests unknown
components, missing baselines, repeated forecast candidates, negative adjustments
and precise fractional units. No academic source values populate the public demo.
See [dashboard usage](../dashboard/README.md) for portable commands and scopes.
