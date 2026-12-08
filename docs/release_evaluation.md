# Final implementation evaluation — 2026-12-08

Decision: **PASS for a scoped source-code and synthetic-demo commit**. No commit,
staging, push, hosting registration or publication was performed. This is the single
final evaluation of this implementation, performed by the primary session after
the checks below; no independent reviewer or delegated role ran.

## Acceptance evidence

| Area | Result |
|---|---|
| Current conclusions | README, findings and review decisions now agree on unknown NAM services, 378-day Break room age and actual/projected profit meaning |
| Public reproduction | Candidate-file copy contained no private CSVs or DB evidence; 12 public tests passed, 6 explicitly private tests skipped; synthetic build succeeded |
| Deterministic demo | Final demo rebuilt byte-identically in that isolated copy |
| Full optional regression | All 18 tests passed locally with academic fixtures enabled; no DB connection |
| Decimal arithmetic | 12 browser regressions passed, covering negative money, exact sums, precise units, unknowns, zero and sub-cent rejection |
| Interaction | 50 region/category/year combinations passed in the synthetic browser view; no observed JS errors in exercised flows |
| Layout and charts | Component, account-contribution and actual/projected charts rendered; 390px viewport had no horizontal page overflow; charts/tables can scroll within their panels |
| Private snapshot | Unknown NAM 2020 services retained; legacy execution evidence not promoted to a manifest-bound badge |
| Provenance mechanism | Fixtures reject changed SQL, changed outputs, incomplete inputs and cross-run aggregates; missing manifest remains legacy |
| Runner syntax | PowerShell parser reported no errors |
| Preservation | Original Spanish Snowflake SQL SHA-256 unchanged: `15ee62503bdf1f35ba43ee567d9dcc97d6d0d6d33692657032df4ceb6eb63e67` |
| Git hygiene | diff --check passed; source CSVs, private dashboard and local DB evidence remain ignored |

## Delivered changes

- [Public demo](../dashboard/demo/index.html) with independent fictional fixtures,
  explicit labels and no academic/DB evidence mixed into its payload.
- [Dashboard template](../dashboard/template.html) with executive findings first,
  scoped filters, sample sizes, charts and secondary methodology disclosure.
- [Fixed-point arithmetic](../dashboard/decimal.js) shared by the dashboard and its
  [browser regression page](../tests/decimal_checks.html).
- [Execution runner](../scripts/run_postgres_review.ps1) captures SQL before sending,
  exact sent SQL, per-run output hashes and a completed run manifest. It keeps the
  target fixed and requests a password once per invocation without persistence.
- [Manifest validator](../scripts/provenance.py), comparator and builder reject
  obsolete/cross-run evidence; legacy comparisons cannot acquire current SQL hashes.
- Portable commands and an independently reproducible [public test suite](../tests/test_public_demo.py).

## Explicit limits

The revised PowerShell runner was **not executed against PostgreSQL in this task**.
Its new end-to-end live authentication/process/manifest path remains unverified;
parser and manufactured-manifest tests do not establish that it ran. The genuine
2026-12-04 observed execution remains historical evidence and is not retroactively
given a manifest. No new password, database write or database execution was requested.

The clean reproduction check copied Git candidate files; it was not a remote clone
because changes have not been committed. Browser checks cover rendered DOM,
interaction and viewport geometry, not an independent screenshot/accessibility audit.

Academic data redistribution rights, extraction completeness, missing-support meaning,
ISO currency/FX and opportunity independence remain documented external unknowns.
They do not require guessing or source repair to release the code and independent demo.
Do not include the ignored academic outputs in a future commit or publication.
