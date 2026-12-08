# Consolidated analytical review

Review date: 2026-12-04. This is a primary-session review; no independent reviewer or delegated role ran.

Implementation update, 2026-12-08: current conclusions are unified in
[findings](findings.md). The public synthetic dashboard is independent of academic
records. The improved execution-time manifest has only been checked offline in this
update; it does not retroactively upgrade the legacy PostgreSQL outputs below.

## PostgreSQL execution completed, 2026-12-04

The previously pending database verification is now complete. Executed the revised
01/02/03 scripts and A00-A09 against `localhost:5432/smart_desk`, schema `public`,
on PostgreSQL 18.7. They ran inside one repeatable-read, explicitly read-only
transaction and ended with ROLLBACK. The aggregate export ran in a second read-only
snapshot immediately afterwards. Both processes exited successfully with stop-on-error
enabled. No schema creation, reimport, update, deduplication or constraints ran.
The existing database uses varchar dimensions and numeric(18,2) units; observed
fractional values are retained and no schema alignment was attempted.

Evidence is saved locally in `results/local/postgres/review.txt` (private local output),
`results/local/postgres/reconciliation.json` (private local output) and
`results/local/postgres/verification.json` (private local output), all ignored by Git.
The automated comparison passed **129 checks with zero failures**, including
current CSV source hashes, database/read-only context, counts, nulls, joins,
forecast keys, regional metrics, coverage, account cohorts, country denominators,
eligible industries, forecast totals/ages and the known mismatch. The old comparator recorded hashes at comparison time; they do not prove which SQL was executed. New runs require an execution-time manifest. This verifies selected aggregate
results; it does not claim byte equality of the database with the CSVs or establish
an extraction-completeness contract.

The human-readable execution also confirms the single matched account/category/
quarter pair (EMEA), zero full-quarter account/category cells, all four academic
queries, and the fractional-unit range. The existing conclusions and unknowns below
are confirmed rather than repaired. A09 additionally identifies all three Desks
Commit entries at 383 days (projected profit total 3,745,905.00), a targeted review
queue rather than evidence of stalling or a calibrated close probability.

The owner entered the password once into a masked local dialog. It was passed only
to the child psql processes in memory, then released. No credential file, password
argument, authentication change or credential output was created. The dashboard
remains a local CSV snapshot and now carries the matching PostgreSQL verification;
it is not a live database dashboard.

## Evidence and execution boundary

The 14-page assignment and 9-page submitted report were fully text-extracted locally. Assignment pages 3, 4 and 7 and report pages 4 and 8 were also visually inspected. Academic PDFs, extracted text, renders and CSVs remain excluded from Git. The original Spanish Snowflake SQL remains byte-for-byte unchanged (SHA-256 `15ee62503bdf1f35ba43ee567d9dcc97d6d0d6d33692657032df4ceb6eb63e67`).

Assignment SHA-256: `fafbfbcfeea463fdb3bee0a50c5a8ffaf7d64d6bb1c69ca15232987886a1fa03`.
Report SHA-256: `a9e49acea47dbb6937c4b44750196cb7e50ad6b386290b091bfa3ef27ce3522e`.
The source assignment is the Enunciado PDF in the original `Tarea bases de datos SQL.zip`; the report is `TRABAJO FINAL SQL CARLOS EDUARDO ALBORNOZ MANZANO.pdf`, both in the owner's local downloaded academic materials outside this repository.

[audit_data.py](../scripts/audit_data.py) reads only the three scoped local CSVs, uses Decimal arithmetic, checks dimension integrity before enrichment and emits labelled `results/local/audit.json` (private local output). Each CSV is byte-identical to the corresponding original ZIP entry. The output includes source hashes, UTC generation time, denominators, null counts and detailed findings. This is separately labelled **fresh CSV evidence**. The first noninteractive PostgreSQL attempt failed with `fe_sendauth: no password supplied`; that attempt stopped without an authentication change. The owner subsequently authorised one local password entry, and the successful PostgreSQL execution is documented above, including [04_consolidation_audit.sql](../sql/postgres/04_consolidation_audit.sql).

## Definitions resolved against the assignment

- Page 3: profit means profit after costs; total means income from product, maintenance, parts and support.
- Page 4: forecast means future projected **profit**, denominated in dollars; opportunity age is measured in **days**. The `$`/dollar denomination is established, but no ISO currency code, FX conversion or country-specific currency treatment is supplied. Do not silently label USD or compare converted real purchasing power.
- Page 7 explicitly asks for actual profit 2021 against forecast profit 2022. The two measures share the assignment's profit meaning, but differ in year and realised/projected status. Their difference is a planning gap, not realised growth or forecast accuracy. Accuracy requires a comparable 2022 actual and a forecast snapshot date.
- Forecast stages in the assignment's general dictionary (Best Case/Committed) differ from actual CSV values (Upside/Commit). Preserve original labels; no stage probabilities or equivalence mapping are demonstrated. Question 3 explicitly uses Commit.
- Associated services means maintenance + support + parts. No contract, renewal or recurring-revenue status is available.
- Country averages divide by the count of non-null observations for each metric, not by account count. The original exercise spans all observed years (2019-2021); the dashboard's country view explicitly filters the selected year.

## Coverage and account composition

Sales comprise 38 rows in 2019, 54 in 2020 and 67 in 2021. The regional comparison uses only the last two years.

| Region | 2020 rows / accounts / quarters | 2021 rows / accounts / quarters | Accounts in both years | Interpretation |
|---|---|---|---:|---|
| APAC | 3 / 3 / Q2,Q4 | 6 / 4 / Q1,Q3,Q4 | 1 | Incomplete, different quarterly coverage |
| EMEA | 27 / 19 / Q1-Q4 | 31 / 23 / Q1-Q4 | 5 | Regional quarter presence, changing account mix |
| LATAM | 0 / 0 / none | 4 / 3 / Q1-Q3 | 0 | No baseline |
| NAM | 24 / 19 / Q1-Q4 | 26 / 23 / Q1-Q4 | 2 | Regional quarter presence, changing account mix |

No account-category cell has all four quarters in either year. Matching account + category + quarter-of-year across years produces only **one** observed pair, in EMEA: 2,260,500.00 versus 907,144.00. A controlled regional growth estimate would therefore be unrepresentative. Missing rows do not establish zero sales, reporting failure, acquisition or churn; the extraction/coverage contract remains unknown.

The account-presence bridge exactly reconciles recorded regional sales deltas:

| Region | Overlap-account sales delta | Incoming-account sales | Outgoing-account sales | Net observed delta |
|---|---:|---:|---:|---:|
| APAC | -5,633,048.00 | 7,686,978.00 | 6,831,360.00 | -4,777,430.00 |
| EMEA | -2,288,730.00 | 36,097,595.00 | 25,356,114.00 | 8,452,751.00 |
| NAM | -3,023,027.00 | 42,202,376.00 | 19,403,809.00 | 19,775,540.00 |

Identity: overlap delta + incoming sales - outgoing sales. Incoming/outgoing are extract-presence cohorts, not verified new/lost customers. Even the overlap cohort is not controlled for category or quarter mix. Thus the aggregate positive NAM/EMEA change does not establish improved customer productivity or sustainable growth.

## Grain, cardinality and reconciliation

- 188 account rows, 159 sales rows, 135 forecast rows. No duplicate/blank account identifiers or orphan facts; observed fact-to-account joins are many-to-one without amplification. This does not install a database constraint.
- Sales account/category/quarter has no repeats; year and quarter labels are consistent. It is an observed summary grain, not a transaction ID.
- Forecast account/category/year repeats in **7 groups containing 14 rows**. Adding prediction category and opportunity age distinguishes this extract only. No stable opportunity ID, history or proof of independent opportunities exists; no deduplication was performed.
- A direct account/category fact join produces 83 rows for 72 matching sales rows. It amplifies the matched subset and also excludes unmatched sales. Use EXISTS for eligibility and separate category aggregates with a full join for the 2021/2022 comparison.
- 144 sales rows contain fractional units. Values remain Decimal/numeric; no integer conversion is applied.
- One determinate mismatch: Reidwo Consulting / Break room / 2020 Q4, imported total 6,531,068.00 versus components 6,531,069.00; difference **-1.00 dollar**. Preserve both. APAC's component deltas therefore differ from its total delta by one dollar.
- Two separate rows have missing support: Audio Creative Partners / Desks / 2020 Q3 and Strofan Consulting / Chairs / 2020 Q3, both NAM. Their totals match the known components, but that does not prove support is zero. Strict NAM 2020 services and its growth rate are unknown. Prior +102.75% uses null-as-zero; the report's +106.60% reflects a different omission of incomplete component rows. Neither is adopted as a verified complete service growth rate.
- Other audited fields have no nulls; monetary totals, profit, units, forecast and ages have no negative values. Lack of negative values alone does not establish completeness.

The previously recorded regional total sales, profit and product changes reconcile to CSV. EMEA and APAC services reconcile with complete component inputs. NAM services require the correction above. LATAM growth remains null. All percentages use decimal division and a nonzero baseline; no missing baseline is converted to zero. Profit margin is ratio of summed profit to summed total, not average row margin.

## Corrected forecast comparison

| Category | Actual profit 2021 | Forecast profit 2022 | Age min/max days | Forecast entries |
|---|---:|---:|---|---:|
| Break room | 22,115,484.00 | 33,107,609.00 | 2 / 378 | 78 |
| Chairs | 2,214,099.00 | 4,343,857.00 | 3 / 173 | 18 |
| Desks | 4,800,070.00 | 8,681,586.00 | 3 / 383 | 17 |
| Electronics | 6,037,529.00 | 9,929,645.00 | 3 / 383 | 22 |

The former finding "maximum opportunity age 78" for Break room was a transcription error: 78 is its forecast row count, while the maximum age is 378 days. The report's age range agrees with the source. Its assertion of moderate relative projected growth for Chairs is unsupported: inspect the actual-to-projected values rather than ranking on absolute size. Old opportunities warrant review; age at an unspecified snapshot does not measure completed sales-cycle duration or establish stagnation. All stages are summed unweighted as required by the exercise; totals are projected entries, not probability-adjusted expected values.

Q1 reproduces Adabs Electronics sales/profit 2,100,000.00 / 756,000.00 and Chairs 1,835,672.00 / 605,772.00, preserving fractional units. Q2 reproduces Singapore 3,415,680.00 (2 rows, 2 accounts across all observed years) and Austria 1,544,030.17 (6 rows, 4 accounts). These small, unequal samples cannot establish national market potential. Q3 reproduces Consulting 1,846,700.00, Retail 1,381,959.00, Technology 1,309,161.00 and Healthcare 1,168,570.00. These are historical profits of eligible accounts across all sales years, not expected future profit or measured conversion probability.

## Business recommendations and future potential

| Priority / area | Supported signal | Recommended next action | Evidence needed / success measure |
|---|---|---|---|
| First: reporting integrity | Sparse quarters, changing account presence, two unknown service values | Establish extraction scope, reconcile missing support and the one-dollar mismatch with the owner | Documented coverage calendar, missingness policy and signed reconciliation; retain originals |
| NAM | Largest recorded aggregate increase, weak account overlap | Validate account history and profitability before scaling sales resources; then run a limited acquisition/attachment pilot | Comparable quarters, customer IDs, acquisition costs, delivery costs; incremental contribution profit against a control |
| EMEA | Aggregate growth alongside declining overlap-account sales | Investigate category and customer mix, concentration and account-level contribution | Complete account-quarter history; contribution margin and repeat purchasing by cohort |
| APAC | Product contributes most of the recorded contraction | Diagnose missing quarters and account history before changing product acquisition strategy | Comparable coverage, lost-deal reasons, pricing and competitor evidence; comparable product contribution |
| LATAM | Only 2021 observations | Build a baseline and monitor economics before setting YoY targets | Complete successive periods and account coverage; contribution profit and acquisition payback |
| Services | Associated-service revenue exists; recurrence is unproven | Test demand for support/maintenance bundles and collect contract/renewal data | Attachment rate with explicit eligible denominator, delivery costs, renewal and retention outcomes |
| Forecast governance | Repeated candidate keys and ages up to 383 days | Add durable opportunity IDs, snapshot dates, stage history and won/lost outcomes; review old entries | Empirical conversion by stage and age; forecast bias/absolute error on same-period actuals |
| Portfolio / countries | Category totals and small country samples differ | Use observed rankings as investigation queues, not budget allocation rules | Addressable market, customer concentration, comparable samples and marginal profitability |

No causal effect, ROI, market maturity, recurrence, calibrated close probability or intervention impact is inferred. A support absence does not prove that adding support will improve margin. Historical open-opportunity ages do not prove current commercial activity in 2026.

## Dashboard and remaining acceptance

The [local dashboard](../dashboard/README.md) exposes filters, observed regional totals, component completeness, quarter coverage, account bridges, country denominators, actual/projected profit and evidence limits. It uses no external services/assets and includes no contact or executive details. Generated academic outputs are ignored. Publication and source redistribution are not authorised by this task.

Still pending: confirmation of extraction completeness and missing-support semantics; stable forecast identifiers and snapshot/outcome evidence; ISO currency/FX basis; redistribution rights. These external facts cannot be closed by successful PostgreSQL execution, CSV checks or interface implementation. The database execution and selected aggregate reconciliation are now complete.
