# Smart Desk SQL Portfolio

A descriptive sales and profit case study, adapted from academic Snowflake SQL to PostgreSQL. The portfolio demonstrates grain checks, join safety, missing-value handling and honest business recommendations.

## Try the synthetic dashboard

Open [the standalone synthetic demo](dashboard/demo/index.html) in a browser after downloading the repository. GitHub displays HTML source rather than running it. No database, credentials, private CSVs, packages or internet connection are required.

To rebuild and test with Python 3.11+ from the repository root:

```text
python -B scripts/build_dashboard.py --demo
python -B -m unittest discover -s tests -v
```

Use `python3` if that is your interpreter command. All public fixtures are created independently in [demo_data.py](scripts/demo_data.py). Synthetic results are fictional and never presented as academic findings. The demo is reproducible and is not deployed or uploaded by this workflow.

## Academic findings and decision

Fresh read-only PostgreSQL execution on 2026-12-04 confirmed 188 accounts, 159 sales rows and 135 forecast entries. The historical comparison passed 129 selected aggregate checks against CSV evidence. It does not prove complete reporting, forecast independence or causal effects.

| Observed result | Decision implication |
|---|---|
| NAM recorded sales increase by 19,775,540.00 dollars; only 2 accounts overlap between years | Validate coverage and customer/category mix before scaling investment |
| EMEA recorded sales increase by 8,452,751.00 dollars; only 5 accounts overlap | Inspect account contribution and reporting consistency |
| APAC recorded sales decrease by 4,777,430.00 dollars; quarterly coverage differs | Diagnose coverage before attributing the contraction to demand |
| LATAM has no 2020 observations | Do not calculate a year-over-year growth rate |
| Two NAM 2020 support inputs are missing | Complete service totals and their growth remain unknown |

There is one -1.00 dollar total/component mismatch and 144 fractional-unit rows. Forecast candidate account/category/year repeats in 7 groups containing 14 rows. Break room's maximum opportunity age is **378 days**; its forecast entry count is 78.

The assignment defines forecast as projected profit in dollars and actual profit as after costs. Actual 2021 versus projected 2022 is a planning comparison, not realised growth or forecast accuracy. Dollar denomination is specified; ISO currency and FX basis are not. Services mean maintenance + support + parts; recurrence is unproven.

See [current findings](docs/findings.md), [the analytical review](docs/consolidated_review.md) and [the data dictionary](docs/data_dictionary.md). Remaining unknowns are documented limitations, not invented explanations.

## SQL reproduction with authorised academic data

Academic CSVs, PDFs and generated private outputs are excluded. Obtain source rights/access independently; the synthetic demo does not populate PostgreSQL or stand in for academic results.

For an existing imported database, do not reload data. Review and run the numbered SELECT scripts in an authenticated PostgreSQL connection. Use a read-only role/transaction. The local runner targets only `localhost:5432/smart_desk/public`.

| Script | Purpose |
|---|---|
| [00_schema.sql](sql/postgres/00_schema.sql) | Create missing tables only for a new, empty reproduction database; not part of an audit |
| [01_validation.sql](sql/postgres/01_validation.sql) | Types, nulls, keys, ranges, relationships |
| [02_analysis.sql](sql/postgres/02_analysis.sql) | Four academic questions and observed regional change |
| [03_followup_checks.sql](sql/postgres/03_followup_checks.sql) | Components, fractional units and services |
| [04_consolidation_audit.sql](sql/postgres/04_consolidation_audit.sql) | Labelled A00-A09 coverage and join audit; explicit read-only transaction |
| [05_reconciliation_export.sql](sql/postgres/05_reconciliation_export.sql) | Aggregate JSON evidence; explicit read-only transaction |

For a new reproduction database, import each authorised CSV once using DBeaver, with headers, comma separator, UTF-8 and dot decimals. Match the schema's column order. See [data provenance](data/README.md).

The optional Windows runner accepts an installed psql path, requests a masked password once, captures SQL before execution, and writes a unique local run directory with sent SQL, output hashes and a manifest. Credentials are not persisted. Reconciliation validates that run without relabelling legacy outputs:

```powershell
powershell -NoProfile -STA -File scripts/run_postgres_review.ps1
python -B scripts/audit_data.py
python -B scripts/reconcile_postgres.py
python -B scripts/build_dashboard.py
```

The private dashboard is generated under `dashboard/dist/`; run evidence is under `results/local/postgres/`. These are intentionally local paths, not public downloadable deliverables. Missing manifests remain legacy evidence; no new execution is claimed.

## Delivery boundaries

No academic data redistribution rights are assumed. The independent synthetic fixtures and demo can be inspected without those materials. Do not commit credentials, academic CSV/PDF/ZIP files or private outputs. The original [Spanish Snowflake submission](sql/snowflake/original_analysis.sql) is preserved byte-for-byte; its historical interpretations are not the current analytical conclusions.

Agent instructions and historical checkpoints are in [AGENTS.md](AGENTS.md), [PROJECT.md](PROJECT.md) and [NEXT.md](NEXT.md). Agent infrastructure does not validate analytical results. See [dashboard usage](dashboard/README.md) for scopes and testing details.

If psql is not on PATH or in the default PostgreSQL 18 Windows location, pass `-PsqlPath` with your installed executable path. The connection target stays fixed.
