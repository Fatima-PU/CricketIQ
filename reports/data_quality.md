# CricketIQ | Missing values and duplicate records

Step 02.3 · Introduction to Data Science · Dr. Muhammad Nadeem Majeed

Source · [Pakistan Super League Datasets](https://www.kaggle.com/datasets/muhammadkhalid/pakistan-super-league-datasets) · Muhammad Khalid

The 12 CSVs contain **14,232 data cells** across 1,378 records and 133 column positions. Headers are excluded. The records mix careers, individual performances, team totals and cumulative counts.

## Findings

| Check | Result | Interpretation |
| --- | ---: | --- |
| Blank cells | 0 (0.00%) | 0 empty strings and 0 whitespace-only cells |
| Single dashes | 866 (6.08%) | Found in 21 column positions. Their meaning depends on the field. |
| Rows containing a dash | 552 (40.06%) | A row with several dashes counts once. |
| Other possible missing markers | 0 | Exact token list below |
| Nonblank cells with outer whitespace | 0 | Leading or trailing whitespace |
| Cells with repeated internal whitespace | 0 | Two or more adjacent whitespace characters |
| Repeated rows within a file | 0 | Additional occurrences after the first |

**Why the distinction matters.** A blank is observable. A dash can represent an unreported measurement or a count convention. Treating every dash as zero could turn an unreported batting duration into zero minutes. Treating all dashes as missing could also discard valid career records. Keep the original markers for review.

## Results by file

Divide the dash count by all data cells in that file to get its dash percentage. Each affected row counts once.

| ID | File | Rows | Cells | Blanks | Dashes | Dash % | Rows with a dash | Extra copies |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B01 | Highest individual score.csv | 100 | 1,100 | 0 | 55 | 5.00% | 55 | 0 |
| B02 | Most runs by a player.csv | 150 | 2,100 | 0 | 252 | 12.00% | 137 | 0 |
| B03 | Most sixes in PSL history.csv | 100 | 1,500 | 0 | 131 | 8.73% | 88 | 0 |
| B04 | Most sixes in an innings.csv | 100 | 1,100 | 0 | 73 | 6.64% | 69 | 0 |
| W01 | Best bowling figures in an innings in PSL.csv | 100 | 1,100 | 0 | 86 | 7.82% | 86 | 0 |
| W02 | Most wickets in PSL.csv | 100 | 1,500 | 0 | 211 | 14.07% | 95 | 0 |
| F01 | Most catches in PSL.csv | 100 | 700 | 0 | 0 | 0.00% | 0 | 0 |
| F02 | Most dismissals by a Wicket-keeper in PSL.csv | 44 | 396 | 0 | 58 | 14.65% | 22 | 0 |
| T01 | Highest totals.csv | 100 | 900 | 0 | 0 | 0.00% | 0 | 0 |
| T02 | Lowest totals.csv | 200 | 1,800 | 0 | 0 | 0.00% | 0 | 0 |
| T03 | Result summary of teams.csv | 6 | 90 | 0 | 0 | 0.00% | 0 | 0 |
| L01 | Most match wins in PSL.csv | 278 | 1,946 | 0 | 0 | 0.00% | 0 | 0 |

## Fields requiring interpretation

Each denominator is the number of records in that table. A column named `0` is a source header. The list below is limited to columns with a blank or marker. The JSON inventory includes every column.

| ID | Field | Rows | Blank count | Blank % | Dash count | Dash % | Other markers |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B01 | `Mins` | 100 | 0 | 0.00% | 54 | 54.00% | 0 |
| B01 | `6s` | 100 | 0 | 0.00% | 1 | 1.00% | 0 |
| B02 | `NO` | 150 | 0 | 0.00% | 24 | 16.00% | 0 |
| B02 | `100` | 150 | 0 | 0.00% | 135 | 90.00% | 0 |
| B02 | `50` | 150 | 0 | 0.00% | 44 | 29.33% | 0 |
| B02 | `0` | 150 | 0 | 0.00% | 49 | 32.67% | 0 |
| B03 | `NO` | 100 | 0 | 0.00% | 10 | 10.00% | 0 |
| B03 | `100` | 100 | 0 | 0.00% | 86 | 86.00% | 0 |
| B03 | `50` | 100 | 0 | 0.00% | 17 | 17.00% | 0 |
| B03 | `0` | 100 | 0 | 0.00% | 18 | 18.00% | 0 |
| B04 | `Mins` | 100 | 0 | 0.00% | 69 | 69.00% | 0 |
| B04 | `4s` | 100 | 0 | 0.00% | 4 | 4.00% | 0 |
| W01 | `Mdns` | 100 | 0 | 0.00% | 86 | 86.00% | 0 |
| W02 | `Mdns` | 100 | 0 | 0.00% | 60 | 60.00% | 0 |
| W02 | `4` | 100 | 0 | 0.00% | 64 | 64.00% | 0 |
| W02 | `5` | 100 | 0 | 0.00% | 87 | 87.00% | 0 |
| F02 | `Dis` | 44 | 0 | 0.00% | 9 | 20.45% | 0 |
| F02 | `Ct` | 44 | 0 | 0.00% | 10 | 22.73% | 0 |
| F02 | `St` | 44 | 0 | 0.00% | 21 | 47.73% | 0 |
| F02 | `Max Dis Inns` | 44 | 0 | 0.00% | 9 | 20.45% | 0 |
| F02 | `Dis/Inn` | 44 | 0 | 0.00% | 9 | 20.45% | 0 |

The `Mins` field records duration. Fields such as `100`, `Mdns` and `St` record counts. Review the conventions for each field before deciding how to interpret its dashes. A rate or average may also have an undefined denominator.

## Duplicate checks

Within a file, equality requires every original field to match exactly. Case, spaces, leading zeros and stars matter. Across files, the check compares only tables with the same ordered headers. It counts a distinct shared record once even if it appears multiple times in one list.

| File pair | Distinct shared rows | First example by data record |
| --- | ---: | --- |
| B01 and B04 | 27 | B01 record 3 and B04 record 16 |
| T01 and T02 | 0 | None |

Record numbers start at 1 after the header. A performance can qualify for two different rankings. Keep both sources. Do not sum overlapping leaderboards to estimate distinct innings. This test does not identify records with different columns or differently recorded values.

## How to reproduce

1. Run `python -m scripts.setup_dataset` with the project interpreter to verify the raw files.
2. Run `python -m analysis.audit_quality --check` to recompute the report and JSON inventory.
3. Use `python -m analysis.audit_quality --write` only to generate missing outputs. Existing differences stop the command.

The profiler compares stripped, case-folded text with the following review list. Only a standalone hyphen counts in the single-dash category. A hyphen inside a date span has no effect.

`--`, `<na>`, `?`, `n.a.`, `n/a`, `na`, `nan`, `nil`, `none`, `null`, `–`, `—`

Cell percentages use all cells at the stated level. Row percentages use data rows. Whitespace flags can overlap a marker. Blank counts already include whitespace-only cells. Raw files are checked against their original SHA-256 values before and after the audit. No cells were filled, standardized or removed. No records were merged or dropped.

**Original archive SHA-256**

`dd0d9aa53126932f36f1ed8d79ae856317f453482ef8c1f74c42474b34edfd59`
