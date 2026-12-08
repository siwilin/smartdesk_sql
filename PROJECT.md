# Smart Desk project brief

- Project: Smart Desk SQL portfolio for Data Analyst / Business Analyst roles.
- Goal: maintain a reproducible PostgreSQL adaptation of the academic Snowflake
  sales, profit and forecast analysis, centred on 2020-2021 regional growth and
  product versus associated services. Preserve the original academic SQL.
- Audience: recruiters and interviewers; explainable analytical decisions,
  reproducibility and honest evidence, not invented business impact.
- Runtime: PostgreSQL and DBeaver; VS Code and Git for code and documentation.
  Agent validation uses Python 3.11+ standard library only, not a business pipeline.
  The local CSV audit and offline dashboard builder also use Python standard library;
  they do not execute SQL or replace the PostgreSQL analysis.
- Sources: academic Accounts, Sales and Forecasts CSVs, excluded from Git.
  Redistribution rights remain unresolved. An independent synthetic demo and public
  test fixtures are now provided; their results are separate from academic evidence.
- Provenance: see [data/README.md](data/README.md) and
  [review notes](docs/review_notes.md). Do not read raw data or PDFs for agent setup.
- Existing database: `localhost:5432`, database `smart_desk`, schema `public`.
  Owner reported using `postgres` during setup; no password is supplied or stored.
  Do not connect during infrastructure work or alter authentication.

## Analytical contract

- `accounts`: account dimension; account uniqueness was reported by the owner.
- `sales`: candidate account/category/quarter grain. Preserve monetary values
  and fractional `units_sold`. Do not impose unverified keys.
- `forecasts`: account/category/year is not unique. The owner reported no repeats
  after adding prediction category and opportunity age; this is observed uniqueness,
  not proof of a stable business identifier or independent opportunities.
- Revenue components: product, maintenance, parts, support; `total` is imported.
  Services are maintenance + support + parts; missing components remain unknown.
  Assignment review confirms dollars ($), but not an ISO currency or FX basis.
- Country averages are per sales row, not per account. Percentages need a nonzero
  baseline and decimal division. Missing data must not silently become zero.
- Compare 2020 and 2021 only with an explicit coverage check. Current presence-of-
  year labels are insufficient evidence of comparable periods or account mix.
- Assignment pages 3-4 and 7 define actual 2021 profit versus projected 2022 profit.
  This is a planning comparison, not realised growth or forecast accuracy.
- Historical findings are owner-provided DBeaver outputs. Fresh 2026-12-04 CSV
  evidence is separately labelled in [the consolidated review](docs/consolidated_review.md).
  Fresh PostgreSQL read-only execution subsequently confirmed the selected
  aggregates (129 checks passed, zero differences). Known issues include the one-dollar
  mismatch, two missing support values, fractional units, repeated forecast
  candidate keys and sparse/unbalanced account-quarter coverage.

## Reproduction and acceptance

Use the existing [README](README.md) workflow: new database if needed,
[schema](sql/postgres/00_schema.sql), CSV import once, then
[validation](sql/postgres/01_validation.sql), [analysis](sql/postgres/02_analysis.sql)
and [follow-up checks](sql/postgres/03_followup_checks.sql). These are SQL files
for DBeaver, not automatically executed pipelines. No DB tests run during setup.

Infrastructure acceptance: seven valid roles and distinct in-project paths,
two-child limit, medium effort, default service tier, three read-only reviewers,
native strict parser acceptance, original SQL/configuration preserved, no secrets
or raw data copied. Live native spawning is optional and NOT RUN for this task.

## Boundaries

Do not build an app, install database dependencies, load data, train a model,
recalculate findings, publish, schedule work or modify the master template as part
of agent integration. Do not treat unresolved analytical limitations as closed.
