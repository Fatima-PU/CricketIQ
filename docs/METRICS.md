# CricketIQ metrics | v1

These measures describe the [assigned snapshot](DATA_SOURCE.md). Read the [audit](../reports/data_audit.md) for the sampling limits and the [dictionary](DATA_DICTIONARY.md) for field types and source labels.

## Reproduce one result

From the repository root, run `python -m analysis.check_metrics --reference` with the project interpreter. Use this same case when testing EDA, the API, the dashboard and the statistics tool.

| Input or output | Reference |
| --- | --- |
| Processed version | `v1` from the archive identified in `docs/dataset_manifest.json` |
| Query | `query(tables, "T01", "team_run_rate", Filters(team="Multan Sultans", venue="Rawalpindi", year=2023))` |
| Scope | Multan batting contributions in the highest totals list. All opponents. Calendar year 2023. |
| Source positions | Data rows 1, 5 and 32 in `Highest totals.csv`, excluding the header |
| Runs | 262 + 244 + 205 = 711 |
| Legal balls | 120 + 115 + 120 = 355. The middle innings lasted 19 complete overs and one ball. |
| Expected | 3 usable innings. 6 × 711 / 355 = 12.016901408450705 runs per over. Display **12.02**. |

The checker independently selects the original CSV records and compares their positions and counts with v1. This rate represents three entries selected for high totals. It cannot describe Multan's entire season.

## Selection and identity

Use [filters](../backend/filters.py) and [analytics](../backend/analytics.py) with typed frames keyed by their source IDs. Supply frames from the same verified v1 build. Each source record has an archive hash, a table code and a one-based row number. Reject repeated lineage and repeated candidate keys before filtering. Never pool B01 with B04 or B02 with B03.

| Scope | Selection rule |
| --- | --- |
| Dated performances B01, B04, W01 | `year` uses the calendar date. `venue` uses the exact ground. `team` selects the performer’s side, `opponent` the other side. `player` takes the exact label. |
| Team contributions T01, T02, `team_innings` | The combined source contains just the two team lists. Same date and venue rules. `team` selects only that side's batting rows. `opponent` selects the opposing side. Each recorded innings contributes once. |
| Fixture search | `fixture_summary` searches either side in T01 and T02, keeping every recorded perspective. Pair `opponent` with `team` for an unordered matchup. An unlisted reply remains unknown. |
| Player spans B02, B03, W02, F01, F02 | Exact `player` including any franchise suffix, with optional exact `span`. Neither a shortened name nor a suffix establishes a person's ID or splits totals by team. |
| Team spans T03 | Exact `team` and optional `span`. Always show the recorded range. The teams entered the dataset at different times. |
| Cumulative steps L01 | `timeline_wins(tables, team)` selects the team's column in the greatest numbered step. There is no calendar or opponent filter. |

The canonical team ID is the full franchise name. Accept its exact city and short form from the [alias table](DATA_DICTIONARY.md), and one leading `v ` on an opponent. A player entry is identified within its own table by full label and span, or by label, fixture and side for selected performances. W01 also retains innings order. A label alone cannot verify identity across rankings. A candidate fixture key combines date, exact ground and the sorted team pair. Collisions remain possible.

Filters combine with AND. Omitted filters include all eligible rows. Unsupported dimensions raise an error. There is no verified `season` filter. A valid selection with no rows yields an empty board, a coverage count of zero or a null metric with `no_records`. Unfiltered snapshot cards must stay labelled as such when shown beside filtered panels.

## Definitions

The [calculation code](../backend/metrics.py) owns count and rate formulas. The public `query` function validates the table and filters. For span records, select a single entry or use `leaderboard` to keep entries separate. For dated records sum counts within the selected list. Sum numerators and denominators separately before division. Keep full precision for calculations and sorting. Display counts as integers and rates and spread to two decimal places using Python fixed-point formatting.

| Metric ID | Source and unit | Calculation and limits |
| --- | --- | --- |
| `bat_runs` | B01/B04 innings or B02/B03 span, batter runs | Recorded `runs` within one list. Excludes team extras. |
| `bat_sr` | Same batting lists, runs per 100 balls | 100 × runs / balls faced. Rank spans from 100 balls faced. |
| `bat_avg` | B02 or B03 span, runs per dismissal | Runs / (innings − not-outs). Rank from 10 dismissals. Missing not-outs keep the computed rate unavailable. Keep source `batting_average` separate. |
| `bat_sixes` | B03 span or B04 selected innings, sixes | Recorded sixes within that list. |
| `bowl_wickets` | W01 performance or W02 span, credited wickets | Recorded bowler wickets. Team wickets lost have a different meaning. |
| `bowl_economy` | Same bowling lists, runs charged per over | 6 × runs conceded / legal balls. Rank W02 from 120 legal balls, lowest first. |
| `field_catches` | F01 span, catches | Recorded fielding catches. Keep the keeper list separate. |
| `keeper_dismissals`, `keeper_catches`, `keeper_stumpings` | F02 span, events | Use each reported field separately. No inferred components. |
| `team_runs` | T01, T02 or `team_innings`, runs | Team score run component. Includes only observed contributions. |
| `team_wickets_lost` | Same team lists, wickets | Require an explicit count for every selected row. Only 228 of the 300 scores supply one. |
| `team_run_rate` | Same team lists, team runs per over | 6 × team runs / legal balls actually recorded, including shorter innings. No target or net run rate adjustment. |
| `span_matches` | T03, team appearances | Use the single team's recorded match count. Summing across teams can count a game twice. |
| `ordinary_wins`, `tiebreak_wins` | T03, wins | Keep `wins` and `tie_break_wins` distinct. |
| `decided_wins` | T03, wins | Ordinary wins plus tie-break wins. |
| `decided_win_pct` | T03, percent | 100 × decided wins / (ordinary wins + ordinary losses + tie-break wins + tie-break losses). Exclude draws, unresolved ties and no-results. The source `%` has an unconfirmed definition. |
| `timeline_wins` | L01, cumulative wins | Read the last step once. Quetta has 43 here and 44 in T03. Preserve both with their source. |

### Coverage and variation

| ID in the result | Rule |
| --- | --- |
| `years`, `grounds` | `coverage` returns distinct calendar years and exact ground labels across B01, B04, W01, T01 and T02. Count the returned labels. |
| `summary_teams` | Distinct full team labels in T03. |
| `selected_innings`, `candidate_fixtures` | Count observed team rows and distinct provisional keys separately. `single_innings` and `paired_innings` count keys with one and two recorded perspectives. |
| `median_runs`, `iqr_runs` | `score_spread` uses one label in B01 or B04. Median and 75th minus 25th percentile use linear interpolation in runs. Require at least three selected scores and show the sample size. This describes a selected tail only. |

### Availability and ranking

- Counts require one observed value. Rate calculations require a positive combined denominator. A measured zero stays zero. Keep `value` null for `no_records`, `missing_input` or `zero_denominator`. Return selected and usable row counts. An incomplete total is suppressed. Invalid counts and conflicting keys stop the query.
- The spread also reports `small_sample` or `identity_review`. These records remain available for individual inspection.
- Rank only entries in a single named span list. Count rankings require one reported record. The higher rate thresholds above are project choices to limit very small samples. Profiles retain defined values below these thresholds. Show the threshold and counts excluded for missing values and small samples. Higher values rank first except for economy. Equal unrounded values share a rank and stay together at the limit.
- A printed rate can differ from the computed value by up to 0.01 because of source precision. Each comparison uses the unrounded calculation. In B02 and B03, 24 and 10 entries respectively lack not-outs. These lists overlap.

## Hand checks for tests

The two practice innings of 30 from 20 dismissed and 10 from 10 unbeaten yield 40 runs from 30 balls and one dismissal. Combined strike rate is 133.33 and average is 40.00. A simple mean of the two strike rates gives 125 and weights different exposures equally. In the audited six-ball notation, 3.4 overs represent 22 legal balls. Charging 22 runs gives an economy of 6.00. A final digit of 6 is invalid.

## Unsupported claims

Complete PSL season or tournament totals, verified match IDs, toss choices, delivery-level matchups and typical player form are unavailable. An absent star does not prove dismissal. Keep the two observed Quetta totals separate. No model, API, UI or assistant is validated by these checks.

See [MCC Law 17](https://www.lords.org/getattachment/MCC/All-Laws/2nd-Edition-of-the-2017-code-2019.pdf?lang=en-US#page=27) for the original project reference on overs. The source checks validate the notation in this archive.
