# CricketIQ | PSL dataset audit

Introduction to Data Science · Step 02.6 · Instructor Dr. Muhammad Nadeem Majeed

**Decision.** The assigned archive supports career leaderboards, comparison of reported team spans and exploration of selected innings. It cannot establish complete season totals or reliable winner probabilities for the full PSL schedule. A narrower classroom experiment remains a proposal for the instructor.

| Coverage | Observed | Interpretation |
| --- | ---: | --- |
| CSV files | 12 | Five subject folders, all assigned files readable |
| Source rows | 1,378 | Several units of observation, including careers and cumulative steps |
| Dated records | 2016-02-04 to 2024-03-18 | 9 calendar years, 7 ground labels, no explicit season ID |
| Team summaries | 6 | One span per team, with different starting years |
| Candidate fixtures in team lists | 219 | Provisional groups from 300 selected innings |
| Provisional winner labels | 215 | 4 ties have no linked tie-break winner |

## 1. Source and scope

The student supplied Muhammad Khalid's [Pakistan Super League Datasets](https://www.kaggle.com/datasets/muhammadkhalid/pakistan-super-league-datasets) from the instructor's link. Only this archive was used. The ZIP does not establish the publication version, license terms or download date. The manifest identifies the exact local snapshot by file path and hash.

**Archive SHA-256** · `dd0d9aa53126932f36f1ed8d79ae856317f453482ef8c1f74c42474b34edfd59`

Pandas read each CSV as literal text and separately inferred types. The standard CSV reader confirmed record widths, headers and cell values. Across 133 column positions, Pandas inferred 46 integer, 22 floating-point and 65 text columns. The audit preserved every original value. No rows were cleaned, joined into a new dataset or used for training.

| ID | Original file | Rows × columns | Dashes | Meaning of one row |
| --- | --- | ---: | ---: | --- |
| B01 | Highest individual score.csv | 100 × 11 | 55 | One selected batting innings on the high-score list |
| B02 | Most runs by a player.csv | 150 × 14 | 252 | One listed batter across a reported career span |
| B03 | Most sixes in PSL history.csv | 100 × 15 | 131 | One listed batter across a career span on the sixes list |
| B04 | Most sixes in an innings.csv | 100 × 11 | 73 | One selected batting innings on the sixes list |
| W01 | Best bowling figures in an innings in PSL.csv | 100 × 11 | 86 | One selected bowling performance in an innings |
| W02 | Most wickets in PSL.csv | 100 × 15 | 211 | One listed bowler across a reported career span |
| F01 | Most catches in PSL.csv | 100 × 7 | 0 | One listed fielder across a reported career span |
| F02 | Most dismissals by a Wicket-keeper in PSL.csv | 44 × 9 | 58 | One listed wicketkeeper across a reported career span |
| T01 | Highest totals.csv | 100 × 9 | 0 | One team innings on the high-score list |
| T02 | Lowest totals.csv | 200 × 9 | 0 | One team innings on the low-score list |
| T03 | Result summary of teams.csv | 6 × 15 | 0 | One franchise across a reported span |
| L01 | Most match wins in PSL.csv | 278 × 7 | 0 | One numbered step with six cumulative team win counts |

## 2. Where a simple count goes wrong

**Missingness.** Across 14,232 data cells, 0 were blank and 866 contained a single dash (6.08%). Dashes occur in 21 fields and affect 552 rows (40.06%). B01 has 54 dashes in Mins. An unreported duration cannot safely be treated as zero minutes. Review each field's convention before calculating rates.

**Cricket notation.** Preserve the star in `145*` and distinguish a score such as `262/3` from a bare total with no explicit wicket count. Treat `328.5` overs as 328 completed overs plus five legal balls. Keep the blank first header of L01 distinct from a blank data cell.

**Overlapping rankings.** The exact within-file duplicate count after the first occurrence is 0. Joining B01 and B04 by name alone produces 195 pairs. Matching on player, team, opponent, date and ground yields 44 one-to-one candidates. Of these, 27 agree exactly and 17 differ only in the star marker. B02 and B03 share 100 careers across 14 common fields. Adding the two lists would count some runs twice.

**Identity.** The 337 player labels become 223 distinct strings after removing franchise suffixes for comparison. Neither count identifies the number of people. Mohammad Irfan appears with different franchise histories. Preserve both labels and compare career spans before linking. For W01, the relevant batting total belongs to the opponent in the same innings. Only 73 of 100 records have one matching target.

**Validation limits.** The 12 cricket checks reported 0 exceptions among eligible records. For example, only 22 of the 44 wicketkeeping rows have numeric Dis, Ct and St together. The equality check applies only to those rows. Passing checks cannot establish complete scorecards.

## 3. Reconstructing coverage

Use the calendar date, exact ground and alphabetically sorted pair of team labels as a provisional key. Remove the leading `v ` from Opposition only for comparison. Without a match ID or start time, the key could collide. On 11 March 2023 in Rawalpindi, the records for Sultans 262/3 and Gladiators 253/8 describe two perspectives on one candidate fixture.

- **300 innings** = 138 single entries + 2 × 81 paired entries.
- **219 team-list keys** = 138 single entries + 81 pairs.
- **258 keys across all dated lists** = 219 team-list keys + 39 present only in B01, B04 or W01. Those additional keys lack a linked team result.

| Year | All five lists | Team lists | Player lists only | Ties | Provisional winners |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2016 | 23 | 21 | 2 | 0 | 21 |
| 2017 | 21 | 19 | 2 | 0 | 19 |
| 2018 | 33 | 29 | 4 | 2 | 27 |
| 2019 | 33 | 26 | 7 | 0 | 26 |
| 2020 | 28 | 22 | 6 | 1 | 21 |
| 2021 | 32 | 27 | 5 | 0 | 27 |
| 2022 | 32 | 27 | 5 | 1 | 26 |
| 2023 | 30 | 27 | 3 | 0 | 27 |
| 2024 | 26 | 21 | 5 | 0 | 21 |
| **Total** | 258 | 219 | 39 | 4 | 215 |

Rows group by calendar year. Counts measure the scope of the source lists. A year filter cannot recover a season from a career Span.

**Unresolved team totals.** T03 reports 275 ordinary wins and 4 tie-break wins, giving 279 combined. The last L01 step sums to 278. Quetta Gladiators has 44 in T03 and 43 in L01. L01 has no date, opponent or ground to establish the cause. Keep both values with their sources. Never add cumulative steps or allocate tie-breaks to fixtures by row number.

## 4. What the application may report

| Capability | Evidence | Boundary |
| --- | --- | --- |
| Career batting and bowling · SUPPORTED | B02 Player, Span, Runs, Ave, SR, BF and W02 Player, Span, Wkts, Balls, Econ | Rank within the named list and show the recorded span. |
| Team comparison · SUPPORTED | T03 Team, Span, Mat, Won, Lost, Tie+W, Tie+L and NR | Separate ordinary wins from tie-break wins. |
| Overview, trends and explorer · PARTIAL | B01, B04, W01, T01 and T02 Match Date, Ground, Team and Opposition | Filter dated lists by year, ground or either team. Show missing innings explicitly. |
| Profiles and consistency · PARTIAL | B01/B04 Runs, W01 Wkts, F01 Ct and F02 Dis | Compare like records. Selected highs cannot describe typical form or delivery-level head-to-heads. |
| Conditions · PARTIAL | T01/T02 Inns, RR, Overs and Score | Toss choice, extras and a complete ball history are missing. |
| Reconciled wins · UNCERTAIN | T03 Won plus Tie+W versus the last L01 city counts | Preserve the discrepancy and avoid claiming a definitive Quetta figure. |
| Full season totals and general prediction · MISSING | Ranked summaries and outcome-selected team lists | No complete schedule, season key or verified final outcome for every fixture. |

## 5. Pre-toss prediction decision

T02 scores run from 59 to 164 and T01 scores from 190 to 262. A game ending 180 to 175 would be absent from both lists because both scores fall in the 165–189 gap. Entry into the sample depends on what happens during play. Chronological evaluation cannot remove this selection bias.

A `won` row identifies the team and a `lost` row identifies its opponent. Require agreement where two rows exist. Among the 215 provisional labels, 138 rely on a single perspective and 77 have two. Exclude the 4 unresolved ties. Assign A and B by short team name in alphabetical order before inspecting results.

| Proposed window | Labels | A wins | B wins | Both innings visible |
| --- | ---: | ---: | ---: | ---: |
| Earlier · 2016-02-04 to 2022-02-27 | 167 | 84 | 83 | 48 (28.7%) |
| Later · 2023-02-14 to 2024-03-18 | 48 | 21 | 27 | 29 (60.4%) |

The proposed 2023-01-01 boundary reserves the last two observed calendar years. The proportion with both innings visible changes between windows. One changed decision shifts later accuracy by about 2.08 percentage points. These counts measure availability only.

If approved, compare a most-frequent baseline and Random Forest on the same selected cases. Use team identities, with ground only if confirmed before the toss. Use dates for ordering and keep whole dates together. Fit preprocessing on earlier cases only. Exclude scores, innings order, outcomes, list membership, career aggregates, timeline counts and form derived from incomplete records. Report accuracy, precision, recall, F1, a confusion matrix and error analysis. No model has been fitted.

General evaluation would require a complete fixture list with stable IDs, dates, season, participants known before play, result status and confirmed winners including tie resolution. The assigned archive remains the sole dataset.

**Question for the instructor.** May I use the selected cases for a clearly labelled classroom comparison and explain why they cannot support a general PSL win probability?

## 6. Instructor requirements and remaining work

| ID | Audit evidence | Remaining work |
| --- | --- | --- |
| R1 · Data | Source, types, markers, overlaps and candidate keys checked | Define cleaning rules, record exclusions and compare before and after counts. |
| R2 · EDA | 10 chart questions mapped to headers | Produce Matplotlib and Seaborn figures with sample sizes and findings. |
| R3 · Dashboard | Page and filter scopes reviewed | Implement live React and Recharts views through FastAPI. |
| R4 · Model | Provisional labels and time windows counted | Resolve scope before training and evaluation. |
| R5 · Prediction | Reliability limits identified | Keep general predictions unavailable. Explain any approved demonstration and feature importance. |
| R6 · Assistant | Dataset documentation supports scope questions | Route exact statistics to validated queries. Retrieve reviewed documents for rules with citations. |
| R7 · Integration | Audit checks are reproducible | Test APIs and workflows, package with Docker and document deployment. |
| R8 · Git | Source manifest, local task board and exclusion rules | Review the feature branch before staging. |
| R9 · Documentation | Audit and reproduction steps available | Add the final report, screenshots, evaluation and release evidence later. |

## Reproduction and evidence

From the project root, use the existing Python environment and run `python -m analysis.compile_audit --check`. The command checks the manifest, recomputes the four earlier analyses, compares all eight supporting files, checks the arithmetic above and verifies this report. The raw files remain local.

| Repository evidence | Use |
| --- | --- |
| `docs/dataset_manifest.json` | Expected file paths, SHA-256 values and record definitions |
| `reports/dataset_schema.md` and `reports/schema_inventory.json` | Headers, types, examples and shapes |
| `reports/data_quality.md` and `reports/data_quality.json` | Marker rates by field and exact duplicates |
| `reports/relationships.md` and `reports/relationships.json` | Identity checks, provisional links, dates and validation denominators |
| `reports/feasibility.md` and `reports/feasibility.json` | Dashboard, model and assistant boundaries |
