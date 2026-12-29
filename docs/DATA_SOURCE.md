# Data and source record

## Assigned Kaggle dataset

The source for the original analytics and assistant is [Pakistan Super League Datasets](https://www.kaggle.com/datasets/muhammadkhalid/pakistan-super-league-datasets) by Muhammad Khalid. The student confirmed the instructor's URL and supplied `dataset.zip`. Keep the raw files local and unchanged.

| Property | Verification |
| --- | --- |
| Archive | `dataset.zip`, 30,239 bytes |
| SHA-256 | `dd0d9aa53126932f36f1ed8d79ae856317f453482ef8c1f74c42474b34edfd59` |
| Integrity | The exact archive hash, ZIP integrity checks and all 12 expected paths and sizes passed. |
| Local layout | `data/raw/Pakistan Super League Datasets/` with five original subject folders, 82,007 uncompressed bytes |
| Dataset license | The [Kaggle data card](https://www.kaggle.com/datasets/muhammadkhalid/pakistan-super-league-datasets) listed Creative Commons Attribution 4.0 International ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)) on 28 December 2026. |
| Upstream credit | Muhammad Khalid credits [ESPNcricinfo](https://www.espncricinfo.com/) as the source. Only the assigned archive feeds the descriptive analysis. |
| Provenance limits | The archive contains only CSVs. Its checksum identifies the local snapshot. The release version and original download date remain unconfirmed. |
| Scope | The [final dataset audit](../reports/data_audit.md) covers setup, schema, data quality, record relationships and feature feasibility. Only the assigned archive is in scope. |

### What is shared

The audit changes include the source manifest, code, tests, Markdown reports and JSON evidence. The schema report and inventory show the first two rows of each CSV for parser verification. Other reports contain summary counts and selected examples. The original archive and complete tables remain outside Git. CricketIQ reformats examples as Markdown and JSON, calculates counts and rates, and identifies candidate links across tables. It preserves every original CSV.

The license entry records the terms displayed on Kaggle. It does not assign a license to CricketIQ code or establish rights in third-party content beyond the dataset license.

### Extracted files

Paths are relative to the local dataset folder. The sizes below are uncompressed bytes.

| Relative path | Bytes |
| --- | ---: |
| `Batting records/Highest individual score.csv` | 7,158 |
| `Batting records/Most runs by a player.csv` | 10,731 |
| `Batting records/Most sixes in PSL history.csv` | 7,593 |
| `Batting records/Most sixes in an innings.csv` | 7,110 |
| `Bowling records/Best bowling figures in an innings in PSL.csv` | 7,132 |
| `Bowling records/Most wickets in PSL.csv` | 8,189 |
| `Fielding records/Most catches in PSL.csv` | 4,696 |
| `Fielding records/Most dismissals by a Wicket-keeper in PSL.csv` | 2,441 |
| `Team records/Highest totals.csv` | 6,170 |
| `Team records/Lowest totals.csv` | 12,371 |
| `Team records/Result summary of teams.csv` | 507 |
| `Timeline data/Most match wins in PSL.csv` | 7,909 |
| **Total** | **82,007** |

### Reproduction

Download the assigned archive outside the repository. Verify its SHA-256 before extracting. Preserve the directory structure, refuse conflicting files and compare extracted bytes to each ZIP member. Confirm that Git ignores each CSV and tracks only `data/raw/.gitkeep` under the raw directory.

## Schema inspection

The [field report](../reports/dataset_schema.md) shows original headers, inferred type families and the first two records in each table. The [machine-readable inventory](../reports/schema_inventory.json) includes source hashes, file dimensions and examples. Use the [manifest](dataset_manifest.json) to check the assigned input before reading.

The 12 CSVs contain 1,378 rows and 133 column positions across different tables. The units include individual performances, career summaries, team innings, team spans and cumulative timeline steps. See the [README](../README.md) for portable reproduction commands.

## Missing values and duplicates

The [quality report](../reports/data_quality.md) records the Step 02.3 checks. There are no blank data cells in the 12 CSV files. A total of 866 standalone dashes occur in 552 rows. The marker rate is 6.08% of the 14,232 data cells. Its meaning requires a separate decision for each field.

The files contain zero exact duplicates within individual tables. B01 and B04 share 27 exact records across their identical columns. Preserve the source of each ranking. The [JSON results](../reports/data_quality.json) contain counts, rates and matching record numbers.

## Relationships and coverage

The [relationship report](../reports/relationships.md) covers the same twelve CSVs. In the five dated tables, the first and last observed dates are 4 February 2016 and 18 March 2024. These calendar years do not establish complete season coverage.

The team innings lists yield 219 candidate fixture keys from 300 records. Of these, 138 have a single recorded innings and 81 have two. Another 39 candidate keys appear only in the individual performance lists. The provisional key uses a calendar date, ground and unordered pair of teams. No globally unique fixture identifier is present.

The career batting records share 100 matching rows across all 14 common fields. The two innings leaderboards share 44 candidate player performances, including 17 with different star markers. The cumulative timeline cannot be linked to fixtures by row number. Maintain the separate source scopes.

## Reading the consolidated counts

Run `python -m analysis.compile_audit --check` in the project environment. The command verifies both the individual reports and the [combined audit](../reports/data_audit.md). Each ID maps to an exact raw path in the [manifest](dataset_manifest.json).

- The five dated lists have 258 provisional fixture keys. Of these, 39 appear only on player lists.
- The team lists have 219 keys from 300 innings. Four unresolved ties leave 215 provisional winner labels. Grouping relies on date, ground and the unordered team pair.
- Keep the 278 timeline steps separate from those keys. The sequence has no date, opponent or venue for a fixture join.

## Capability check

Use `python -m analysis.audit_feasibility --check` to reproduce the [scope review](../reports/feasibility.md) and [evidence](../reports/feasibility.json). Table IDs, exact file paths, field names and row counts are recorded there. Keep each reported span intact. The dated lists span 2016–2024 with incomplete calendar coverage.

| Capability | Evidence and limits |
| --- | --- |
| Overview and trends · PARTIAL | T03 Team, Span and Mat support comparisons. Use Match Date in B01, B04, W01, T01 and T02 for calendar activity. Complete seasons are unavailable. |
| Selected match explorer · PARTIAL | T01/T02 Match Date, Ground and sorted Team and Opposition identify 219 provisional keys. Group before counting. Use Inns to distinguish perspectives and Result to review winners. |
| Time-aware modeling · PARTIAL | Of 215 provisional labels, 167 precede 1 January 2023. The remaining 48 are later. Four ties have no linked winner. Score selection prevents generalization to all matches. |
| Listed batting spans · SUPPORTED | B02 Player, Span, Runs, BF, SR and Ave. B01/B04 record selected performances. Full consistency is missing and name-only links are uncertain. |
| Listed bowling spans · SUPPORTED | W02 Player, Span, Wkts, Balls, Runs and Econ. Compare W01 best performances separately. |
| Conditions · PARTIAL | T01/T02 Ground, Inns, RR and Overs are present. Toss, extras, ball events and reliable shortened-match flags are missing. |
| Reconciled wins · UNCERTAIN | T03 Won plus Tie+W yields 44 for Quetta. L01 ends at 43. No date or match ID supports resolution. |
| Complete tournament forecast · MISSING | No outcome-independent fixture frame with stable match IDs, chronological coverage and final winner evidence. The selected team scores exclude 165–189 runs. |

This original restriction applied to the initial analysis. See the later modeling and documentary sources below. The instructor question in the feasibility report concerns the limits of an experiment on the assigned archive.

## Original research leads
The [Step 19 catalogue](PSL.md) identifies the exact sources used for original notes. This earlier list recorded possible sources. Record exact sections and check use permissions before including text. Align documents to the question's season. A rules document does not expand the match data.

- [PCB · PSL 8 playing conditions (2023)](https://www.pcb.com.pk/downloads/PSL-8-Playing-Conditions-2023.pdf) — check section 16.10 for standings.
- [PCB · PSL 11 playing conditions update](https://www.pcb.com.pk/press-release-detail/update-on-hbl-psl-11-playing-conditions.html) — example of a season-specific change.
- [Official PSL · qualifier report, 14 March 2024](https://psl-t20.com/sultans-qualify-for-fourth-successive-hbl-psl-final-as-zalmi-fall-flat-in-qualifier/) — example match account, not a full tournament summary.
- Add permitted season summaries, team and player profiles and the project's reviewed data dictionary. Give each document a stable ID, publisher, source URL or repository path, edition, date, locator and usage note.


## Supplement for prediction only

On 29 December the team supplied the instructor's clarification permitting other sports data. [Cricsheet PSL match JSON](https://cricsheet.org/downloads/psl_json.zip) is the only source of prediction histories and labels. It is separate from the 12 Kaggle tables. Cricsheet provides these records under the [Open Data Commons Attribution License 1.0](https://cricsheet.org/licensing/). See the [model card](MODEL_CARD.md) for the exact digest, tie handling and limitations.
