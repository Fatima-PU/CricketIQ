# CricketIQ cleaning and reconciliation

Step 03.3 · [Assigned source](../docs/DATA_SOURCE.md) · [Field definitions](../docs/DATA_DICTIONARY.md) · [Input audit](data_audit.md)

All 1,378 source records remain in 12 separate tables. No rows were dropped or filled with an inferred value. Counts mix different units of observation. Use the named table and its coverage when reporting a result.

## Source and output counts

The last column lists the unique candidate key checked inside each table. The archive hash, source table and one-based data row provide a separate provenance key.

| Table | In | Out | Excluded | Dash cells | Unique candidate key |
| --- | ---: | ---: | ---: | ---: | --- |
| B01 | 100 | 100 | 0 | 55 | fixture_key, team, player_label |
| B02 | 150 | 150 | 0 | 252 | player_label, span |
| B03 | 100 | 100 | 0 | 131 | player_label, span |
| B04 | 100 | 100 | 0 | 73 | fixture_key, team, player_label |
| W01 | 100 | 100 | 0 | 86 | fixture_key, team, player_label, innings_number |
| W02 | 100 | 100 | 0 | 211 | player_label, span |
| F01 | 100 | 100 | 0 | 0 | player_label, span |
| F02 | 44 | 44 | 0 | 58 | player_label, span |
| T01 | 100 | 100 | 0 | 0 | fixture_key, team, innings_number |
| T02 | 200 | 200 | 0 | 0 | fixture_key, team, innings_number |
| T03 | 6 | 6 | 0 | 0 | team, span |
| L01 | 278 | 278 | 0 | 0 | step_number |

## Changes and exceptions

- Converted 600 dates to ISO format from 2016-02-04 to 2024-03-18. Resolved team and opponent labels on those records. Split 500 spans into start and end years. These years do not identify a complete season.
- Stored 866 dashes on 552 source rows as nulls with one evidence entry per cell. 123 durations were unreported and 306 other cells remain unresolved. 437 possible zeros remain null (280 score bounds, 144 bowling bounds and 13 keeper balances). Literal numeric zeros remain zero. Missing measurements must be excluded from rate denominators.
- Converted 500 cricket over strings into legal balls. Preserved 47 visible stars in the two batting innings lists. Left unreported wickets null in 72 bare team scores.
- Flagged 3 rows whose display name has multiple franchise histories. Full labels remain separate. A false flag does not prove identity.
- The assigned snapshot passed parsing and key checks. Invalid dates, malformed counts, invalid overs, unexplained markers and non-unique keys stop publication of a new output directory. Resolve a failure at its source before rerunning.

## Cross-table checks

The team lists contain 219 candidate fixture keys, with 138 single and 81 paired perspectives. The two Rawalpindi scores on 11 March 2023 share one provisional key and retain separate innings. The archive has no authoritative fixture ID.

| Left list | Right list | Cardinality | Matched left | Unmatched left |
| --- | --- | --- | ---: | ---: |
| B01 | T01 + T02 | many to one | 49 | 51 |
| B04 | T01 + T02 | many to one | 50 | 50 |
| W01 | T01 + T02 | many to one | 73 | 27 |
| B01 | B04 | one to one | 44 | 56 |
| B02 | B03 | one to one | 100 | 50 |

The batting side identifies the expected team total. For W01, use the opponent and innings number. A missing link means the relevant total is absent from the selected lists. Keep the performance.

The batting rankings overlap. Compare B01 and B04 using player label, batting side and fixture key. For B02 and B03 use full player label and span. Shared values agree on the common career fields. Never add the two rankings. No join increased the number of left records.

**Unresolved.** Quetta Gladiators has 44 wins including tie-breaks in T03 and 43 in the final L01 step. Preserve both totals and their sources.

These score-selected tables do not support complete season totals or general match forecasting. No winner labels, model features or predictions were generated.

## Reproduction

Use `python -m analysis.clean_dataset --write` and then `python -m analysis.clean_dataset --check` from the project root. The second command rebuilds all expected files in memory and compares every output byte, the manifest and this report. Keep `data/processed/v1/` local.
