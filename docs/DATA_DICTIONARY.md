# CricketIQ data dictionary and cleaning rules

**Step 03.3 · Processed tables v1.** Each source ID maps to its own CSV in `data/processed/v1/`. See the [reconciliation](../reports/cleaning.md). Reproduce this dictionary with `python -m analysis.plan_cleaning --check` from the project root.

**12 tables · 1,378 mixed records · 133 column positions.** These include career spans, selected innings and cumulative steps. The row count cannot be used as a match count.

See the [source and license](DATA_SOURCE.md), [dataset audit](../reports/data_audit.md), [quality report](../reports/data_quality.md) and [relationship checks](../reports/relationships.md).

## 1. How to interpret a dash

Across 14,232 cells, 0 were blank. There are 866 literal dashes across 21 fields and 552 rows. Each cell is counted once. The counts include overlaps between source lists.

| Evidence | Cells | Rule used in v1 |
| --- | ---: | --- |
| `minutes` | 123 | Duration is unreported. Keep minutes unknown. |
| `high_score` | 280 | Highest score is below the milestone threshold. |
| `best_figures` | 144 | Best innings wicket count is below the haul threshold. |
| `keeper` | 13 | Dismissals equal the other recorded component. One component is absent. |
| `unresolved` | 306 | No approved rule establishes a value. Preserve the marker for review. |

Only 437 cells have evidence consistent with zero under the rules below. These are candidates for review. This step changes no source value.

- Preserve the source token. In a typed copy, leave a dash null and record its reason. If a later metric uses an inferred zero, keep it separately labelled and report its count.
- A highest score of `49*` precludes a fifty or a hundred. A score of `115` alone cannot establish how many 50–99 innings the player had. Use the same reported career span.
- Best figures of `4/17` rule out a five-wicket haul. A five-wicket best cannot settle the number of exactly four-wicket innings.
- In F02, if `Dis = Ct + St` and one known component already equals the total, the remaining component is a zero candidate. If all three are dashes, none is established.
- Leave uncertain counts, missing rates and best-performance text unresolved. A rounded average alone cannot establish a missing not-out count. Do not impute a mean.

## 2. Identity, notation and validation

- Use the archive hash, table ID and one-based data row number (header excluded) for lineage. Preserve original columns or provide a reversible reference to the source row. Keep all rows until a specific exclusion is documented with its reason and count.
- Use nullable integers and decimals. Rates and averages retain the published precision in the raw text. Flag invalid tokens instead of silently coercing them. Use ISO calendar dates. Keep a career span separate from season and year filters.
- Keep `145*` as the original score with `runs = 145` and `star_present = true`. An absent star alone does not prove a dismissal. Keep the 17 star-only differences for review.
- Convert `328.5` overs to `328 × 6 + 5 = 1,973` legal balls. Reject a final digit above 5. For `262/3` record 262 runs and three wickets. A bare `59` leaves wickets unknown.
- Keep the complete player label and any franchise suffix. A shortened name is only a search aid. Keep the two coded labels for Mohammad Irfan separate. Do not allocate career totals to each team.
- Build provisional fixture keys from date, ground and the sorted team pair. For team innings include the batting team and innings number. For player performances include the player and side. Check candidate uniqueness and report collisions and unmatched rows.
- B01 and B04 have 44 candidate pairs. Keep both lists for their own rankings. For B02 and B03, compare full player label and span, then validate a one-to-one match before using shared fields. Do not add overlapping career runs. Match W01 to the opposing batting side in the same innings.
- Preserve T03 ordinary wins and tie-break wins separately. L01 is cumulative. Never sum timeline steps, join them to fixtures by order or resolve the Quetta totals (44 in T03 and 43 in L01) by overwriting one source.

## 3. Team aliases

Match only the following observed labels. Remove a single leading `v ` for opponent lookup. Keep unknown labels for review.

| Timeline city | Short team | Full team |
| --- | --- | --- |
| Quetta | Gladiators | Quetta Gladiators |
| Karachi | Kings | Karachi Kings |
| Peshawar | Zalmi | Peshawar Zalmi |
| Islamabad | United | Islamabad United |
| Lahore | Qalandars | Lahore Qalandars |
| Multan | Sultans | Multan Sultans |

## 4. Source columns and cleaned fields

The last column counts reasons for dash cells only. A zero dash count does not mean the field value is zero. The source order follows the manifest.

### B01 · Highest individual score.csv

One selected batting innings on the high-score list. The source contains 100 rows.

| Source header | Output field | Type | Definition | Dash evidence |
| --- | --- | --- | --- | --- |
| `Player` | `player_label` | string | Full source label including any franchise suffix. | 0 |
| `Runs` | `runs_text` | string | Retain the star. Derive runs and star_present. | 0 |
| `Mins` | `minutes` | Int64 | Reported innings duration in minutes. | minutes (54) |
| `Balls` | `balls_faced` | Int64 | Deliveries faced by the batter. | 0 |
| `4s` | `fours` | Int64 | Fours hit. | 0 |
| `6s` | `sixes` | Int64 | Sixes hit. | unresolved (1) |
| `SR` | `batting_strike_rate` | Float64 | Reported runs per 100 balls faced. | 0 |
| `Team` | `team_label` | string | Preserve the source team. Resolve only listed aliases. | 0 |
| `Opposition` | `opponent_label` | string | Keep original text. Strip only leading 'v ' for lookup. | 0 |
| `Ground` | `ground` | string | Exact ground label, including qualifiers. | 0 |
| `Match Date` | `match_date` | date | English day, month and year to ISO date. | 0 |

### B02 · Most runs by a player.csv

One listed batter across a reported career span. The source contains 150 rows.

| Source header | Output field | Type | Definition | Dash evidence |
| --- | --- | --- | --- | --- |
| `Player` | `player_label` | string | Full source label including any franchise suffix. | 0 |
| `Span` | `span` | string | Reported range. Derive start_year and end_year, inclusive. | 0 |
| `Mat` | `matches` | Int64 | Matches in the reported span. | 0 |
| `Inns` | `innings` | Int64 | Innings in the indicated role across the span. | 0 |
| `NO` | `not_outs` | Int64 | Not-out innings. | unresolved (24) |
| `Runs` | `runs` | Int64 | Runs scored across the reported span. | 0 |
| `HS` | `high_score_text` | string | Derive highest_runs and high_score_star_present. | 0 |
| `Ave` | `batting_average` | Float64 | Reported runs per dismissal. | 0 |
| `BF` | `balls_faced` | Int64 | Deliveries faced by the batter. | 0 |
| `SR` | `batting_strike_rate` | Float64 | Reported runs per 100 balls faced. | 0 |
| `100` | `hundreds` | Int64 | Innings of 100 or more runs. | high_score (135) |
| `50` | `fifties` | Int64 | Innings of 50 to 99 runs. | high_score (43), unresolved (1) |
| `0` | `ducks` | Int64 | Recorded ducks. The header is a literal zero. | unresolved (49) |
| `4s` | `fours` | Int64 | Fours hit. | 0 |

### B03 · Most sixes in PSL history.csv

One listed batter across a career span on the sixes list. The source contains 100 rows.

| Source header | Output field | Type | Definition | Dash evidence |
| --- | --- | --- | --- | --- |
| `Player` | `player_label` | string | Full source label including any franchise suffix. | 0 |
| `Span` | `span` | string | Reported range. Derive start_year and end_year, inclusive. | 0 |
| `Mat` | `matches` | Int64 | Matches in the reported span. | 0 |
| `Inns` | `innings` | Int64 | Innings in the indicated role across the span. | 0 |
| `NO` | `not_outs` | Int64 | Not-out innings. | unresolved (10) |
| `Runs` | `runs` | Int64 | Runs scored across the reported span. | 0 |
| `HS` | `high_score_text` | string | Derive highest_runs and high_score_star_present. | 0 |
| `Ave` | `batting_average` | Float64 | Reported runs per dismissal. | 0 |
| `BF` | `balls_faced` | Int64 | Deliveries faced by the batter. | 0 |
| `SR` | `batting_strike_rate` | Float64 | Reported runs per 100 balls faced. | 0 |
| `100` | `hundreds` | Int64 | Innings of 100 or more runs. | high_score (86) |
| `50` | `fifties` | Int64 | Innings of 50 to 99 runs. | high_score (16), unresolved (1) |
| `0` | `ducks` | Int64 | Recorded ducks. The header is a literal zero. | unresolved (18) |
| `4s` | `fours` | Int64 | Fours hit. | 0 |
| `6s` | `sixes` | Int64 | Sixes hit. | 0 |

### B04 · Most sixes in an innings.csv

One selected batting innings on the sixes list. The source contains 100 rows.

| Source header | Output field | Type | Definition | Dash evidence |
| --- | --- | --- | --- | --- |
| `Player` | `player_label` | string | Full source label including any franchise suffix. | 0 |
| `Runs` | `runs_text` | string | Retain the star. Derive runs and star_present. | 0 |
| `Mins` | `minutes` | Int64 | Reported innings duration in minutes. | minutes (69) |
| `Balls` | `balls_faced` | Int64 | Deliveries faced by the batter. | 0 |
| `4s` | `fours` | Int64 | Fours hit. | unresolved (4) |
| `6s` | `sixes` | Int64 | Sixes hit. | 0 |
| `SR` | `batting_strike_rate` | Float64 | Reported runs per 100 balls faced. | 0 |
| `Team` | `team_label` | string | Preserve the source team. Resolve only listed aliases. | 0 |
| `Opposition` | `opponent_label` | string | Keep original text. Strip only leading 'v ' for lookup. | 0 |
| `Ground` | `ground` | string | Exact ground label, including qualifiers. | 0 |
| `Match Date` | `match_date` | date | English day, month and year to ISO date. | 0 |

### W01 · Best bowling figures in an innings in PSL.csv

One selected bowling performance in an innings. The source contains 100 rows.

| Source header | Output field | Type | Definition | Dash evidence |
| --- | --- | --- | --- | --- |
| `Player` | `player_label` | string | Full source label including any franchise suffix. | 0 |
| `Overs` | `overs_text` | string | Completed overs and legal balls. Derive legal_balls separately. | 0 |
| `Mdns` | `maidens` | Int64 | Maiden overs bowled. | unresolved (86) |
| `Runs` | `runs_conceded` | Int64 | Runs conceded by the bowler. | 0 |
| `Wkts` | `wickets` | Int64 | Wickets credited to the bowler. | 0 |
| `Econ` | `economy` | Float64 | Reported runs conceded per six legal balls. | 0 |
| `Team` | `team_label` | string | Preserve the source team. Resolve only listed aliases. | 0 |
| `Inns` | `innings_number` | Int64 | Innings order in the match, 1 or 2. | 0 |
| `Opposition` | `opponent_label` | string | Keep original text. Strip only leading 'v ' for lookup. | 0 |
| `Ground` | `ground` | string | Exact ground label, including qualifiers. | 0 |
| `Match Date` | `match_date` | date | English day, month and year to ISO date. | 0 |

### W02 · Most wickets in PSL.csv

One listed bowler across a reported career span. The source contains 100 rows.

| Source header | Output field | Type | Definition | Dash evidence |
| --- | --- | --- | --- | --- |
| `Player` | `player_label` | string | Full source label including any franchise suffix. | 0 |
| `Span` | `span` | string | Reported range. Derive start_year and end_year, inclusive. | 0 |
| `Mat` | `matches` | Int64 | Matches in the reported span. | 0 |
| `Inns` | `innings` | Int64 | Innings in the indicated role across the span. | 0 |
| `Balls` | `balls_bowled` | Int64 | Reported legal deliveries bowled. | 0 |
| `Overs` | `overs_text` | string | Completed overs and legal balls. Derive legal_balls separately. | 0 |
| `Mdns` | `maidens` | Int64 | Maiden overs bowled. | unresolved (60) |
| `Runs` | `runs_conceded` | Int64 | Runs conceded by the bowler. | 0 |
| `Wkts` | `wickets` | Int64 | Wickets credited to the bowler. | 0 |
| `BBI` | `best_figures` | string | Best innings figures in wickets/runs format. | 0 |
| `Ave` | `bowling_average` | Float64 | Reported runs conceded per wicket. | 0 |
| `Econ` | `economy` | Float64 | Reported runs conceded per six legal balls. | 0 |
| `SR` | `bowling_strike_rate` | Float64 | Reported balls per wicket. | 0 |
| `4` | `four_wicket_innings` | Int64 | Reported four-wicket innings. | best_figures (57), unresolved (7) |
| `5` | `five_wicket_innings` | Int64 | Reported five-wicket hauls. | best_figures (87) |

### F01 · Most catches in PSL.csv

One listed fielder across a reported career span. The source contains 100 rows.

| Source header | Output field | Type | Definition | Dash evidence |
| --- | --- | --- | --- | --- |
| `Player` | `player_label` | string | Full source label including any franchise suffix. | 0 |
| `Span` | `span` | string | Reported range. Derive start_year and end_year, inclusive. | 0 |
| `Mat` | `matches` | Int64 | Matches in the reported span. | 0 |
| `Inns` | `innings` | Int64 | Innings in the indicated role across the span. | 0 |
| `Ct` | `catches` | Int64 | Catches on the fielding list. | 0 |
| `Max` | `max_catches` | Int64 | Most catches in an innings. | 0 |
| `Ct/Inn` | `catches_per_innings` | Float64 | Reported catches per innings. | 0 |

### F02 · Most dismissals by a Wicket-keeper in PSL.csv

One listed wicketkeeper across a reported career span. The source contains 44 rows.

| Source header | Output field | Type | Definition | Dash evidence |
| --- | --- | --- | --- | --- |
| `Player` | `player_label` | string | Full source label including any franchise suffix. | 0 |
| `Span` | `span` | string | Reported range. Derive start_year and end_year, inclusive. | 0 |
| `Mat` | `matches` | Int64 | Matches in the reported span. | 0 |
| `Inns` | `innings` | Int64 | Innings in the indicated role across the span. | 0 |
| `Dis` | `dismissals` | Int64 | Wicketkeeper dismissals. | unresolved (9) |
| `Ct` | `keeper_catches` | Int64 | Catches as wicketkeeper. | keeper (1), unresolved (9) |
| `St` | `stumpings` | Int64 | Stumpings as wicketkeeper. | keeper (12), unresolved (9) |
| `Max Dis Inns` | `max_dismissals_text` | string | Maximum in an innings with catch/stumping split. | unresolved (9) |
| `Dis/Inn` | `dismissals_per_innings` | Float64 | Reported dismissals per keeping innings. | unresolved (9) |

### T01 · Highest totals.csv

One team innings on the high-score list. The source contains 100 rows.

| Source header | Output field | Type | Definition | Dash evidence |
| --- | --- | --- | --- | --- |
| `Team` | `team_label` | string | Preserve the source team. Resolve only listed aliases. | 0 |
| `Score` | `score_text` | string | Derive team_runs and explicit wickets_lost only. | 0 |
| `Overs` | `overs_text` | string | Completed overs and legal balls. Derive legal_balls separately. | 0 |
| `RR` | `run_rate` | Float64 | Reported team runs per over. | 0 |
| `Inns` | `innings_number` | Int64 | Innings order in the match, 1 or 2. | 0 |
| `Opposition` | `opponent_label` | string | Keep original text. Strip only leading 'v ' for lookup. | 0 |
| `Ground` | `ground` | string | Exact ground label, including qualifiers. | 0 |
| `Result` | `result` | string | Outcome from this team's perspective. | 0 |
| `Match Date` | `match_date` | date | English day, month and year to ISO date. | 0 |

### T02 · Lowest totals.csv

One team innings on the low-score list. The source contains 200 rows.

| Source header | Output field | Type | Definition | Dash evidence |
| --- | --- | --- | --- | --- |
| `Team` | `team_label` | string | Preserve the source team. Resolve only listed aliases. | 0 |
| `Score` | `score_text` | string | Derive team_runs and explicit wickets_lost only. | 0 |
| `Overs` | `overs_text` | string | Completed overs and legal balls. Derive legal_balls separately. | 0 |
| `RR` | `run_rate` | Float64 | Reported team runs per over. | 0 |
| `Inns` | `innings_number` | Int64 | Innings order in the match, 1 or 2. | 0 |
| `Opposition` | `opponent_label` | string | Keep original text. Strip only leading 'v ' for lookup. | 0 |
| `Ground` | `ground` | string | Exact ground label, including qualifiers. | 0 |
| `Result` | `result` | string | Outcome from this team's perspective. | 0 |
| `Match Date` | `match_date` | date | English day, month and year to ISO date. | 0 |

### T03 · Result summary of teams.csv

One franchise across a reported span. The source contains 6 rows.

| Source header | Output field | Type | Definition | Dash evidence |
| --- | --- | --- | --- | --- |
| `Team` | `team_label` | string | Preserve the source team. Resolve only listed aliases. | 0 |
| `Span` | `span` | string | Reported range. Derive start_year and end_year, inclusive. | 0 |
| `Mat` | `matches` | Int64 | Matches in the reported span. | 0 |
| `Won` | `wins` | Int64 | Ordinary wins. | 0 |
| `Lost` | `losses` | Int64 | Ordinary losses. | 0 |
| `Draw` | `draws` | Int64 | Recorded draws. | 0 |
| `Tied` | `ties` | Int64 | Recorded ties. | 0 |
| `Tie+W` | `tie_break_wins` | Int64 | Tie-break wins. | 0 |
| `Tie+L` | `tie_break_losses` | Int64 | Tie-break losses. | 0 |
| `NR` | `no_results` | Int64 | Matches without a result. | 0 |
| `W/L` | `win_loss_ratio` | Float64 | Reported ratio of wins to losses. | 0 |
| `%W` | `win_pct` | Float64 | Reported win percentage. | 0 |
| `%L` | `loss_pct` | Float64 | Reported loss percentage. | 0 |
| `%D` | `draw_pct` | Float64 | Reported draw percentage. | 0 |
| `%` | `reported_pct` | Float64 | Source percentage. Formula remains unconfirmed. | 0 |

### L01 · Most match wins in PSL.csv

One numbered step with six cumulative team win counts. The source contains 278 rows.

| Source header | Output field | Type | Definition | Dash evidence |
| --- | --- | --- | --- | --- |
| *(empty header)* | `step_label` | string | Unnamed header. Derive step_number from Match # n. | 0 |
| `Quetta` | `quetta_wins` | Int64 | Cumulative wins for Quetta Gladiators. | 0 |
| `Karachi` | `karachi_wins` | Int64 | Cumulative wins for Karachi Kings. | 0 |
| `Peshawar` | `peshawar_wins` | Int64 | Cumulative wins for Peshawar Zalmi. | 0 |
| `Islamabad` | `islamabad_wins` | Int64 | Cumulative wins for Islamabad United. | 0 |
| `Lahore` | `lahore_wins` | Int64 | Cumulative wins for Lahore Qalandars. | 0 |
| `Multan` | `multan_wins` | Int64 | Cumulative wins for Multan Sultans. | 0 |

## 5. Additional columns in v1

Use `analysis.clean_dataset.load_table` with a table ID to restore nullable types and dates. An empty CSV field represents null. `manifest.json` records the input archive, output types, hashes and row counts. Keep raw and processed files outside Git.

| Tables | Output columns | Interpretation |
| --- | --- | --- |
| All | `source_table`, `source_row` | Table ID and integer row number starting at 1 after the header. |
| Player lists | `player_display`, `franchise_codes`, `review_identity` | Search label, optional suffix and flag for multiple coded histories. Use full labels for evidence. |
| Dated lists | `team`, `opponent`, `fixture_key` | Exact franchise labels and a provisional key from ISO date, ground and a sorted pair of full team names. |
| T03 | `team` | Verified full franchise label. |
| Span lists | `start_year`, `end_year` | Integer inclusive bounds only. |
| B01, B04 | `runs`, `star_present` | Batting runs and a boolean recording a visible star. |
| B02, B03 | `highest_runs`, `high_score_star_present` | Highest score and its star marker. |
| W01, W02, T01, T02 | `legal_balls` | Integer number of legal deliveries. |
| W02 | `best_wickets`, `best_runs_conceded` | Integer parts of best bowling figures. |
| F02 | `max_dismissals`, `catches_at_max`, `stumpings_at_max` | Nullable integer components of the same best innings. |
| T01, T02 | `team_runs`, `wickets_lost` | Team runs and explicit wickets. Bare totals have unknown wickets. |
| L01 | `step_number` | Cumulative step order. No fixture identity is inferred. |

## 6. Evidence for missing tokens

Each `dash_evidence.csv` row identifies one dash by `source_table`, `source_row` and `source_header`. `clean_field` names the nullable column. `token` retains the source literal. `reason` is defined in section 1. `zero_candidate` is a review flag only. A row may have several markers. Aggregate markers by record before joining to avoid multiplying rows.
