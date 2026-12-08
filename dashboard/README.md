# Offline commercial dashboard

## Public synthetic demo

Open [demo/index.html](demo/index.html) after downloading the repository. It is standalone and uses original fictional fixtures, never academic records. A visible banner distinguishes it from the private case. No PostgreSQL, credentials, packages or internet access are needed.

```text
python -B scripts/build_dashboard.py --demo
python -B -m unittest discover -s tests -v
```

Use Python 3.11+ (`python3` where appropriate). Public tests use synthetic fixtures and manufactured manifest examples, not private files or a live database. Open [decimal regression checks](../tests/decimal_checks.html) in a browser to exercise the exact JavaScript arithmetic used by the dashboard.

## Private academic snapshot

With authorised source CSVs already present under the ignored `data/raw/` directory, run `python -B scripts/build_dashboard.py`. Open the resulting `dashboard/dist/index.html` locally. This mode never imports or changes PostgreSQL. Generated academic data and evidence remain ignored; do not distribute them without rights.

An execution-time manifest is required for a current PostgreSQL verification badge. The builder validates SQL and output hashes and run identity. Legacy 2026-12-04 evidence is documented as historical, not upgraded into a newly bound execution. No new database execution is implied by rebuilding.

## Views and scopes

- Executive findings and decisions: full dataset, explicitly independent of filters.
- KPI cards and product/services: region/category/year selection.
- Regional comparison: region/category, always both 2020 and 2021.
- Coverage and account contribution chart: region only, all categories and both years.
- Profit comparison: region/category; actual 2021 and projected 2022. The sales-year selector does not apply. Tables show observation counts and opportunity ages.
- Country means: all selected filters, APAC/EMEA only. Display non-null metric denominators and distinct pseudonymous account counts.
- Methodology: secondary disclosure containing definitions, quality checks, provenance and audit download.

Product/services bars retain unknown components rather than drawing a zero. Account contributions are observed-set identities, not acquisition/churn. Actual/projected profit is a planning comparison, not realised growth or forecast accuracy.

Monetary sums use signed integer fixed-point arithmetic and reject nonzero sub-cent inputs without an explicit rounding policy. Unit sums retain all input decimals. Large exact sums are available as decimal strings; chart positions and ratios use display numbers. Dollar denomination does not establish an ISO currency or FX basis.

Academic-only regressions are optional: set `SMART_DESK_ACADEMIC_TESTS=1` before unittest discovery if private files are available. They are skipped in a public checkout. Synthetic and academic outputs are never combined. See [current findings](../docs/findings.md) for the actual case conclusions.
