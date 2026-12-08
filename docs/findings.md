# Current findings

## Evidence

The academic CSV audit and the observed PostgreSQL read-only execution on 2026-12-04 are separate evidence types. The latter confirmed 129 selected aggregate comparisons without differences. Legacy outputs lack an execution-time manifest: their observed execution remains documented, but their old SQL hashes must not be presented as a proof of binding to executed inputs. See [the review](consolidated_review.md).

The public [synthetic demo](../dashboard/demo/index.html) contains independently created fictional data. Its values are not findings about the academic case and were not executed in PostgreSQL.

## Data quality and structure

- 188 account rows, 159 sales rows and 135 forecast entries. No duplicate account identifiers or orphan facts were observed; fact-to-account joins do not amplify rows.
- Account/category/quarter is unique in the observed sales extract. It is not a transaction ID or a proof of complete reporting.
- Forecast account/category/year repeats in 7 groups containing 14 rows. Adding prediction category and age distinguishes this import, but does not establish a stable business key or independent opportunities.
- A direct account/category fact join produces 83 rows for 72 matching sales rows. Use EXISTS for eligibility and aggregate facts before comparison.
- 144 sales rows contain fractional units. No integer conversion is applied.
- Imported total differs from its components by -1.00 dollar in Reidwo Consulting / Break room / 2020 Q4: 6,531,068.00 versus 6,531,069.00. Preserve the source.
- Two NAM 2020 support values are null. Complete associated services and their growth are unknown. Neither treating null as zero nor dropping incomplete rows is an accepted complete estimate.

## Descriptive results

| Region | Recorded sales 2020 | Recorded sales 2021 | Recorded delta | Coverage limitation |
|---|---:|---:|---:|---|
| NAM | 24,403,809.00 | 44,179,349.00 | 19,775,540.00 | Only 2 overlapping accounts |
| EMEA | 35,375,010.00 | 43,827,761.00 | 8,452,751.00 | Only 5 overlapping accounts |
| APAC | 13,362,428.00 | 8,584,998.00 | -4,777,430.00 | Different, incomplete quarter coverage |
| LATAM | Unknown | 4,248,702.00 | Unknown | No baseline |

No account/category cell covers all four quarters in either comparison year. Only one account/category/quarter-of-year cell is observed in both years. Incoming/outgoing account presence in this extract does not establish acquisition or churn. Regional changes cannot establish sustainable growth or improved customer productivity.

Adabs Entertainment 2020 sales/profit reproduce Electronics 2,100,000.00 / 756,000.00 and Chairs 1,835,672.00 / 605,772.00. Country means are per non-null sales row across 2019-2021 in the academic query; Singapore's 3,415,680.00 average comes from 2 rows and Austria's 1,544,030.17 from 6. These are not country market-potential estimates.

For accounts eligible through a Commit forecast above 500,000, historical profit totals are Consulting 1,846,700.00, Retail 1,381,959.00, Technology 1,309,161.00 and Healthcare 1,168,570.00. These do not measure future returns or conversion probability.

Break room actual profit 2021 is 22,115,484.00 versus projected profit 2022 of 33,107,609.00. Its oldest entry is **378 days**, and it has **78 forecast entries**. Both measures represent profit under the assignment; their years and realised/projected status differ. They do not measure forecast accuracy. All forecast stages are summed unweighted.

## Decisions and limits

Prioritise reporting integrity, then examine account/category economics before scaling NAM or EMEA. Diagnose APAC coverage before changing acquisition strategy. Build a comparable LATAM baseline. Review aged opportunities using stable identifiers, snapshots and outcomes. Test service attachment with delivery costs and contract data; do not infer recurrence.

Currency is denominated in dollars with ISO code/FX basis unspecified. Missing component semantics, extraction completeness, opportunity independence and redistribution rights remain unresolved. These limitations can be documented without inventing repairs or impacts.

## Historical corrections

Earlier notes confused Break room entry count with age, treated absent support as zero, and described actual/projected profit as unrelated metric types. The current definitions and values above supersede those interpretations. The original academic submission remains unchanged as historical evidence.
