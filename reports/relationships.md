# CricketIQ | Relationships between PSL records

Step 02.4 · Introduction to Data Science · Dr. Muhammad Nadeem Majeed

[Assigned Kaggle dataset](https://www.kaggle.com/datasets/muhammadkhalid/pakistan-super-league-datasets) · Muhammad Khalid · 12 CSV files

## What can be linked?

| Records | Observed relationship | How to use it |
| --- | --- | --- |
| Batting innings | 44 candidate pairs, including 17 differences in the star marker | Keep both sources and preserve dismissal evidence. |
| Batting careers | 100 rows agree across 14 shared columns | Compare the shared rows once when counting career runs. |
| Team innings | 300 innings produce 219 possible fixtures | Count the groups only as a coverage diagnostic. |
| Cumulative wins | The final timeline row sums to 278. The team summary gives 279 with tie-break wins. | Show the discrepancy and keep the two series separate. |

All links below are diagnostic. The audit wrote no merged data and assigned no permanent identity. It preserved the original files and used the same file IDs as the schema report.

## 1. Why a player's name is insufficient

Matching B01 (highest scores) to B04 (most sixes in an innings) by player alone produces **195 row pairs**. A player can appear on multiple dates. Compare the exact player label, calendar date, ground, team and opponent together.

| Comparison | Count |
| --- | ---: |
| Candidate keys with one row in each list | 44 |
| All original fields identical | 27 |
| Only a trailing star in Runs differs | 17 |
| Other differences among one-to-one pairs | 0 |
| Shared keys with multiple records on either side | 0 |

**Hand check.** Find CA Ingram at Sharjah on 24 February 2019 for Kings against Gladiators. B01 gives `127*` and B04 gives `127`. Both records have 59 balls, 12 fours and 8 sixes. This explains why the exact-match count from Step 02.3 is lower. The missing star in B04 cannot establish that the batter was dismissed.

## 2. Player identities and career spans

The player tables contain 337 distinct source labels. Temporarily removing trailing franchise codes produces 223 base labels and 114 groups with multiple spellings or team suffixes. Neither number is a verified player count. The full variant list is in the JSON report.

**Review Mohammad Irfan.** `Mohammad Irfan (IU/MS/PZ/QG)` and `Mohammad Irfan (KK/LQ/QG)` collapse to the same text. Keep these records separate until identity is resolved.

For careers, compare the full `Player` label and `Span` first. Check the reported match count independently. The units for batting innings, fielding innings and bowling innings differ.

B02 lists batting runs, B03 batting sixes, W02 bowling wickets, F01 catches and F02 wicketkeeper dismissals.

| Tables | Keys unique on both sides | Ambiguous shared keys | Agree on matches |
| --- | ---: | ---: | ---: |
| B02 and B03 | 100 | 0 | 100 |
| B02 and W02 | 44 | 0 | 44 |
| B02 and F01 | 81 | 0 | 81 |
| B02 and F02 | 32 | 0 | 32 |
| B03 and W02 | 34 | 0 | 34 |
| B03 and F01 | 69 | 0 | 69 |
| B03 and F02 | 20 | 0 | 20 |
| W02 and F01 | 53 | 0 | 53 |
| W02 and F02 | 0 | 0 | 0 |
| F01 and F02 | 8 | 0 | 8 |

Absence from a ranked list leaves that value unknown. Career totals cannot be allocated to individual seasons from a span alone.

## 3. A match can have two team rows

The provisional match key uses the parsed calendar day, ground and alphabetically ordered team pair. A leading `v ` is removed from the opponent label for comparison only. There is no stable match ID or start time. A repeated same-day pairing could therefore collide. The submitted order never determines a winner.

T01 and T02 contain 138 groups with one recorded innings and 81 with two. This accounts for 138 + 2 × 81 = 300 innings. The number of candidate fixtures is 138 + 81 = **219**.

Winner labels are consistent or inferable from one perspective for 215 groups. 4 groups are tied without a linked tie-break result. Other unresolved, contradictory or ambiguous groups total 0.

For example, on 11 March 2023 at Rawalpindi, Sultans 262/3 and Gladiators 253/8 have opposite results. Treat these as two perspectives on one candidate fixture.

Scores in the two lists range from 59 to 164 and 190 to 262. A match with both scores in the gap could be absent. This is a selected set of innings.

### Linking individual performances to team innings

| Source | Performance rows | Fixture appears in team lists | One matching batting total | Ambiguous targets |
| --- | ---: | ---: | ---: | ---: |
| B01 | 100 | 72 | 49 | 0 |
| B04 | 100 | 74 | 50 | 0 |
| W01 | 100 | 85 | 73 | 0 |

For a batter, look for the same batting team. For a bowler in W01, look for the opponent batting in the stated innings. On 12 February 2016 at Sharjah, RS Bopara bowled for Kings in innings 2. The corresponding batting total belongs to Qalandars, who scored 151/8.

In 33 linked bowling records, the team score explicitly reports wickets lost. 0 credited wicket counts exceed that figure. Across the three performance tables, 0 linked individual run counts exceed the relevant team total. Rows without a matching total are left unassigned.

## 4. Calendar coverage

The dated records cover 9 calendar years at 7 named grounds. 75 date strings use a single-digit day. For comparison, `8 Mar 2023` and `08 Mar 2023` are the same calendar day. The data contain no explicit season ID.

| List | Rows | Earliest | Latest | Candidate keys | Keys also in T01 or T02 |
| --- | ---: | --- | --- | ---: | ---: |
| B01 | 100 | 2016-02-04 | 2024-03-10 | 89 | 64 |
| B04 | 100 | 2016-02-08 | 2024-03-04 | 77 | 57 |
| W01 | 100 | 2016-02-04 | 2024-03-18 | 92 | 79 |
| T01 | 100 | 2016-02-08 | 2024-03-10 | 67 | 67 |
| T02 | 200 | 2016-02-04 | 2024-03-18 | 169 | 169 |

The five lists together give 258 provisional keys. The player lists contribute 39 beyond the team records. They do not supply fixture winners. The counts below measure presence in the lists. They cannot establish full-season coverage.

| Calendar year | T01 and T02 | All five dated tables |
| --- | ---: | ---: |
| 2016 | 21 | 23 |
| 2017 | 19 | 21 |
| 2018 | 29 | 33 |
| 2019 | 26 | 33 |
| 2020 | 22 | 28 |
| 2021 | 27 | 32 |
| 2022 | 27 | 32 |
| 2023 | 27 | 30 |
| 2024 | 21 | 26 |

## 5. Team labels and the unresolved win difference

Compare the full names in T03 with the short names in the innings lists and city headings in L01. The difference column uses team summary wins including tie-breaks minus final cumulative wins.

| T03 team | Innings label | L01 city | Won + Tie+W | Final L01 row | Difference |
| --- | --- | --- | ---: | ---: | ---: |
| Islamabad United | United | Islamabad | 56 | 56 | 0 |
| Karachi Kings | Kings | Karachi | 37 | 37 | 0 |
| Lahore Qalandars | Qalandars | Lahore | 41 | 41 | 0 |
| Multan Sultans | Sultans | Multan | 45 | 45 | 0 |
| Peshawar Zalmi | Zalmi | Peshawar | 56 | 56 | 0 |
| Quetta Gladiators | Gladiators | Quetta | 44 | 43 | 1 |

Unmatched short labels total 0. The 278 timeline steps have 0 numbering or increment exceptions. T03 lists 275 ordinary wins and 4 tie-break wins. The Quetta difference remains unexplained. L01 has no date, opponent or ground. Do not assign its step numbers to fixtures by row order or add cumulative rows.

## 6. Cricket value checks

These tests check internal consistency. They cannot verify complete coverage or the accuracy of the underlying scorecards.

| Check | Records tested | Exceptions |
| --- | ---: | ---: |
| Batting runs and positive balls faced | 450 | 0 |
| Batting strike rate | 450 | 0 |
| Ordered four-digit span | 500 | 0 |
| Career innings within appearances | 494 | 0 |
| Innings number 1 or 2 | 400 | 0 |
| Wickets in one bowling innings | 100 | 0 |
| Economy | 200 | 0 |
| Career overs agree with balls | 100 | 0 |
| Keeper dismissals equal catches plus stumpings | 22 | 0 |
| Score format and explicit wickets | 300 | 0 |
| Team run rate | 300 | 0 |
| Team outcomes sum to matches | 6 | 0 |

Over notation accepts ball digits 0–5. In W02, Wahab Riaz's 328.5 overs represent 328 × 6 + 5 = 1,973 legal balls. Strike rate uses 100 × batter runs / balls faced. Economy and team run rate use 6 × the relevant runs / legal balls. The comparison allows an absolute difference of 0.01 for printed precision. Keeper checks require three numeric fields. Dashes remain untouched. Malformed dates and over strings stop the audit.

## Reproduce

At the project root run `python -m analysis.audit_relationships --check` with the project interpreter. Use `--write` only to create missing reports. The check compares the two reports and verifies raw hashes before and after reading.

**Archive SHA-256**

`dd0d9aa53126932f36f1ed8d79ae856317f453482ef8c1f74c42474b34edfd59`
