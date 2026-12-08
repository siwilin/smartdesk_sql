# Smart Desk checkpoint

## 2026-12-08: authorised local source/demo commit

- Owner explicitly requested a clean, reproducible local commit. The scope includes
  reviewed SQL, current documentation, local agent instructions/helpers, public tests
  and the independently generated synthetic demo. No push or hosting is authorised.
- Added repository-local line-ending rules: LF for reproducible sources/demo and
  CRLF for the preserved Spanish academic SQL. No global Git settings changed.
- Private CSVs/PDFs, credentials, temporary files, runtime histories and generated
  academic dashboards/evidence remain excluded. New runner live execution remains
  unverified as documented; no DB access or password is required for public checks.
- The staged source snapshot is the reproduction target for the commit: public
  unittest discovery and deterministic demo rebuild must pass before committing.
- The exact staged reproduction exposed Windows newline translation in the HTML
  writer. The builder now writes LF explicitly, matching the repository attributes.
- Final staged checkout passed: 12 public tests (6 private tests explicitly skipped),
  byte-identical demo rebuild, no private source/evidence directories, all ten pinned
  template-file hashes and the original Spanish SQL hash preserved. Index filename
  checks and high-confidence credential-pattern checks found no prohibited entries;
  diff --check passed. These checks do not claim new live PostgreSQL execution.

## 2026-12-08: requested implementation completed; single final evaluation

- Implemented all changes from the readiness review: unified current conclusions,
  independent deterministic synthetic demo, public fixtures/tests, portable commands,
  signed decimal sums, full unit precision, executive findings, three chart views,
  scoped filters/sample counts and secondary methodology details.
- New execution provenance captures SQL before sending, exact transmitted SQL,
  output hashes and one run ID in a per-run directory. Comparison validates the
  manifest and never assigns current SQL hashes to legacy outputs. Legacy outputs
  remain historical; the private dashboard no longer presents them as manifest-bound.
- Checks: isolated candidate-file copy without private sources/evidence reproduced
  the demo byte-for-byte; 12 public tests passed (6 private skipped); optional full
  run passed all 18 tests; 12 decimal browser checks and 50 demo filter combinations
  passed. Mobile 390px geometry showed no page overflow. Academic N/A semantics
  checked in browser. PowerShell syntax parser passed; original SQL hash unchanged.
- The revised runner was not executed against PostgreSQL. End-to-end live runner
  validation remains a stated limit, not a claimed pass. No new password or DB
  connection; no publication, commit, staging, push, global settings or delegation.
- Single final evaluation: PASS for a scoped source/demo commit, with the live-runner
  validation limit and external business unknowns explicitly recorded in
  [release_evaluation.md](docs/release_evaluation.md). Work stopped after this evaluation.

Private data/output exclusions must remain in force in any future publication.

## 2026-12-08: commit-readiness review — REVISE

- Owner authorised a commit only if the portfolio was ready. Decision: not ready
  as a finished public portfolio; no staging, commit, push or publication performed.
  Primary-session review only; no delegation or new database execution.
- Confirmed 41 tracked/untracked candidate files; no source CSV/PDF/ZIP, credential
  filename or raw/log/session directory in that candidate list. Academic CSVs,
  generated dashboard and local PostgreSQL evidence remain ignored. This filename
  inventory is not a comprehensive secret scan or redistribution-rights clearance.
- Blocking documentation issue: README still presents superseded NAM service growth
  in its results paragraph. Findings retains the old 78-day age and interpretations
  claiming different profit/forecast meanings alongside corrections. Publish one
  current account, with clearly separate historical notes.
- Blocking public reproduction issue: no distributable demo dataset or committed
  preview; audit/build and main tests require ignored private CSVs. Documentation
  uses a user-specific Python path and links to ignored evidence. Add independent
  synthetic fixtures and a separately labelled public demo, or obtain source rights;
  do not mix demo findings with academic results.
- Browser edge checks reproduced arithmetic defects in dashboard/template.html:
  amount([{total:'-1.50'}],'total') returns -0.5; units 1.234 return 1.23. Current
  academic inputs do not exercise these cases. Fix signed decimal handling and
  separate money scale from unit precision; add focused regression checks.
- Evidence provenance gap: reconcile_postgres.py computes SQL hashes at comparison
  time rather than capturing executed input in run_postgres_review.ps1. Re-running
  the comparator after editing SQL could relabel old outputs with new SQL hashes.
  Capture a run manifest at execution, bind output digests/run ID and validate it
  without upgrading evidence during offline comparison. Existing 2026-12-04 observed
  executions remain genuine; this gap concerns what the mechanism proves on reuse.
- Dashboard presentation improvements: executive findings first; charts for component
  mix, account bridge and actual/projected profit; per-panel filter scope and sample
  sizes; keep technical audit details in a secondary methodology view. Preserve N/A,
  coverage caveats and the realised/projected distinction.
- Checks this review: git status/diff inventory and diff --check; source inspection;
  browser edge inputs without mutating data or UI values. Did not rerun unchanged
  configuration tests, the stored 129 DB comparisons or request a new password.

Next: resolve the four release issues above, validate public reproduction from a
clean checkout, then reassess a scoped commit. Do not repair academic source data
or require unresolved business semantics to be guessed in order to release code.

## 2026-12-04: PostgreSQL verification completed after one password prompt

- Owner explicitly authorised the pending PostgreSQL work and one password entry.
  Used a masked local Windows dialog once; credentials were kept only in task/child
  process memory, not persisted or printed. No authentication/global settings changed.
- Ran revised validation 01, analysis 02, follow-ups 03 and audit 04/A00-A09 against
  localhost:5432/smart_desk/public on PostgreSQL 18.7. Shared REPEATABLE READ READ ONLY
  transaction, `transaction_read_only=on`, statement timeout and ON_ERROR_STOP;
  successful completion with ROLLBACK. No schema or data changes.
- Ran aggregate export 05 in a second read-only repeatable-read snapshot. Local ignored
  evidence: [review.txt](results/local/postgres/review.txt),
  [reconciliation.json](results/local/postgres/reconciliation.json),
  [verification.json](results/local/postgres/verification.json).
- Reconciled selected DB aggregates to CSV evidence: **129 PASS / 0 FAIL**, including
  current source hashes, context, keys, joins, metrics, quarters, account presence,
  country denominators, forecasts and nulls. This is aggregate verification, not
  byte equality or proof of extraction completeness. SQL hashes recorded.
- Confirmed both missing support inputs, the -1.00 mismatch, 144 fractional-unit
  rows, 7 repeated forecast groups, 72 matched sales / 83 naive joined rows,
  changing account mix, missing quarters and the single strictly matched cell pair.
  A09: all three Desks Commit entries are 383 days old; review them without assuming
  stalling, independent opportunities or calibrated close probabilities.
- Added local masked-password runner and offline reconciliation helper. Two focused
  comparator tests passed, including detecting a deliberately altered aggregate.
  No need to rerun unchanged infrastructure or original data-audit tests.
- Updated documentation and regenerated the dashboard with matching PostgreSQL
  evidence. Source CSVs and original academic Snowflake SQL remain unchanged.
- No delegation, commits, push, publication, reimports, deduplication or constraints.

### Current remaining work

- Ask the data owner for extraction scope, absent-quarter/account meaning and the
  business meaning of the two null support values; PostgreSQL cannot resolve these.
- Obtain durable opportunity IDs, snapshot/stage/outcome history and comparable
  2022 actual profit before forecast accuracy or conversion analysis.
- Confirm ISO currency/FX basis and redistribution rights before any public demo.
- Evaluate the bounded business pilots in the consolidated review after closing
  data coverage and contribution-cost gaps. No intervention impact is measured.

The PostgreSQL execution item in the earlier checkpoint below is now closed.

## 2026-12-04: analytical consolidation and local dashboard

- Reviewed all extracted text from the assignment (14 pages) and report (9 pages),
  with visual checks of the metric definitions and key report tables. Definitions:
  forecast is projected profit in dollars; age is in days. ISO currency/FX remains
  unspecified. See [the consolidated review](docs/consolidated_review.md).
- Fresh evidence: CSV audit using Decimal, not a PostgreSQL execution. Original
  ZIP/CSV byte matches confirmed for all three datasets; source hashes and labelled
  outputs are in ignored [audit.json](results/local/audit.json).
- Confirmed 188/159/135 rows, unique account dimension, no orphan facts, observed
  sales grain unique, 7 repeated forecast candidate groups (14 rows), extended
  observed combination unique. A naive account/category join yields 83 rows for
  72 matching sales rows. No keys, deduplication or source changes applied.
- Quarterly coverage: APAC incomplete, LATAM no baseline; NAM/EMEA have regional
  Q1-Q4 presence but only 2/5 accounts overlap across years. Only one matched
  account/category/quarter-of-year pair exists across the entire comparison.
  Account-presence bridges reconcile exactly; they do not prove acquisition/churn.
- Retained the -1.00 total discrepancy and 144 fractional-unit rows. Found two
  missing support values in NAM 2020; complete service totals/growth are unknown.
  Former NAM +102.75% assumes null-as-zero. Break room max age is 378 days, not 78
  (78 is the forecast entry count). Updated decisions and historical-result caveats.
- Revised PostgreSQL null/denominator/comparability handling and prepared
  [A00-A09 read-only audit](sql/postgres/04_consolidation_audit.sql). These SQL
  changes have NOT been executed. Noninteractive psql authentication failed with
  `fe_sendauth: no password supplied`; stopped DB work without changing credentials.
- Implemented [offline dashboard](dashboard/README.md), built at
  [index.html](dashboard/dist/index.html). No dependencies for audit/build; generated
  academic outputs are ignored. No external assets, publication or raw CSV copies.
- Verification: 5 unittest checks passed; browser checked all 50 filter combinations,
  null services, absent baseline, empty selection, reset, and a 390px mobile viewport
  with no horizontal page overflow. Download control is implemented; an actual
  downloaded file was not inspected. No JavaScript errors observed in exercised flows.
- Preview used the generated local file. HTTP preview was unavailable; the VS Code
  task creation/run call did not return and was cancelled. No task configuration
  was observed on disk. A server is not required for the standalone dashboard.
- Original Snowflake SQL SHA-256 unchanged:
  `15ee62503bdf1f35ba43ee567d9dcc97d6d0d6d33692657032df4ceb6eb63e67`.
  Prior pending edits preserved. No commits, push, publication, global changes or
  delegated work. Infrastructure configuration checks were not repeated.

### Current next actions and unresolved facts

1. In the owner's authenticated DBeaver connection, execute A00-A09 against local
   smart_desk/public in its read-only transaction, then the revised analysis under
   a read-only transaction/role. Save labelled outputs locally and reconcile them
   with CSV evidence; do not reimport the data. Never share credentials.
2. Confirm extraction scope and missing-quarter/account semantics, and whether the
   two absent support values mean zero or unknown. Do not repair by assumption.
3. Confirm stable opportunity IDs, independence/snapshots and stage histories before
   measuring conversion or accuracy; obtain actual 2022 profit for same-year validation.
4. Confirm ISO currency/FX basis and redistribution rights before any public demo.
5. Prioritise reporting integrity, then evaluate the bounded pilots and required
   contribution-profit evidence documented in the review. No business impact measured.

## 2026-12-03: local agent integration completed

- Baseline: clean tracked working tree at `6a7c66ba073b77074837721bade69d853a8f0bbb`.
- Integrated a reviewed subset of Data Project Agent Template 1.0.0 manually.
  The new-project installer was not used. No data, credentials, environments or
  other-project business context were copied.
- Seven native roles configured, at most two active children, medium effort,
  default service tier, three read-only reviewers and one editor per zone.
- Registry/path contract: PASS via `python -B scripts/check_agents.py`.
- Native strict startup: PASS via `python -B scripts/validate_codex.py` on
  Codex `0.173.0-alpha.4.1`, using process-only trust for this project root.
- Native role execution: NOT RUN. No model smoke tests or delegated reviews.
- PostgreSQL/SQL execution: NOT RUN. Existing findings remain prior user-provided
  evidence, not fresh results from this integration.
- Hash checks: all ten selected master source files unchanged; nine existing
  tracked project files unchanged. README and .gitignore received append-only edits.
- No commits, push, scheduled tasks, credentials or global configuration changes.

## Historical integration next action

Open a NEW Codex session in this same project after reviewing these local changes.
Review the host's project-trust prompt if it appears; do not change global trust
to bypass policy. Start with `prompts/kickoff.md` and an explicitly bounded task.
This session's available roles are not proof that the new catalogue was loaded.

For changed configuration, rerun the two documented infrastructure checks.
Do not run a model smoke test merely to repeat an unchanged configuration check.
If native role execution is later requested, record actual spawn metadata and
loaded role instructions separately from parser validation.

## Existing analytical limitations (not addressed in this infrastructure task)

- The original assignment/report review remains incomplete.
- Verify quarter coverage before relying on year-presence labels as comparability.
- Observed extended forecast uniqueness does not establish a permanent business
  key or prove that every entry is an independent opportunity.
- Reconcile documented findings with labelled outputs before claiming new evidence;
  infrastructure checks do not certify numerical or interpretive correctness.
