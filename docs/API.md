# CricketIQ Analytics API

The local service exposes eleven GET routes and one read-only assistant POST for the assigned PSL records, plus a separate pre-toss prediction POST. The [generated OpenAPI document](http://127.0.0.1:8000/openapi.json) defines the interface. Use its query fields, response types and error codes when building clients. The [interactive documentation](http://127.0.0.1:8000/docs) uses the same schema.

## Run on Windows

Start at the repository root with the project interpreter. Complete the [data setup](../README.md#set-up-and-inspect-the-assigned-data) and [v1 build](../README.md#build-the-cleaned-tables) first. These commands check the processed inputs, exercise a temporary local server and start a persistent development server.

```powershell
.\.venv\Scripts\python.exe -B -m analysis.clean_dataset --check
.\.venv\Scripts\python.exe -B -m scripts.check_api
.\.venv\Scripts\python.exe -B -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

The temporary check chooses a free loopback port and stops after the checks. Leave the final command running for browser use. Press Ctrl+C to stop it. Use a second PowerShell terminal for the requests below.

| Route | Result |
| --- | --- |
| `GET /health` | Data readiness and loaded version. Returns 503 if the required snapshot failed to load. |
| `GET /api/v1/filters` | Observed calendar years, canonical team labels, exact venues, source labels and unsupported dimensions across T01 and T02. |
| `GET /api/v1/overview` | Batting innings, candidate keys, runs, pooled run rate and wickets lost for the applied selection. |

## Try one selection and change its year

```powershell
$base = 'http://127.0.0.1:8000'
Invoke-RestMethod "$base/health"
Invoke-RestMethod "$base/api/v1/filters"
$query = "$base/api/v1/overview?source=T01&team=Multan%20Sultans&venue=Rawalpindi"
$first = Invoke-RestMethod "$query&year=2023"
$first.filters
$first.team_run_rate
$second = Invoke-RestMethod "$query&year=2024"
$second.filters
$second.team_run_rate
```

| Calendar year | Selected innings | Runs | Legal balls | Runs per over |
| ---: | ---: | ---: | ---: | ---: |
| 2023 | 3 | 711 | 355 | 12.02 |
| 2024 | 2 | 428 | 240 | 10.70 |

For 2023 the `team_run_rate` object contains the following fields. The client may round for display. The API preserves calculation precision.

```json
{
  "metric_id": "team_run_rate",
  "unit": "team runs per over",
  "rows": 3,
  "usable_rows": 3,
  "numerator": 711,
  "denominator": 355,
  "value": 12.016901408450705,
  "reason": null
}
```

See the [independent calculation](METRICS.md#reproduce-one-result). A pooled rate uses six times the runs divided by legal balls. Never average per-innings rates. Keep the high-list selection visible.

## Selection and interpretation

- Health and filter options take no parameters. The rules below describe the overview. Each name may appear once. Combine filters with AND. `source` defaults to `team_innings`, the two lists combined. Choose `T01` for highest totals or `T02` for lowest totals.
- `team` selects the batting side and `opponent` selects the other side. Use the full names from the filters route. The [shared filters](../backend/filters.py) resolve known aliases to canonical names and reject identical sides. `venue` must match the ground label. `year` is a four-digit calendar year present in either team list.
- The response echoes `source` and the applied `filters`. Candidate fixtures are distinct date, ground and team-pair keys among selected innings. A key can have one or two batting records. Full match counts, season totals and toss decisions remain unavailable.
- With both lists and no filters, 300 rows represent 219 candidate keys. Only 228 scores include a wicket count. The aggregate `team_wickets_lost.value` stays null with `missing_input` and `usable_rows` of 228. The separate overview field `reported_wickets_lost` sums only explicit counts in the current filters. It returns 1,428 for both lists, 494 for T01 and 934 for T02 with no other filters. If no counts are reported it returns null. A recorded zero is valid. A rate with a zero denominator has reason `zero_denominator` under the shared metric rules.

## Explore the lists

All examples below use GET with the prefix `/api/v1`. Responses identify the source, version, scope and applied filters. A source row is one-based within a particular list and snapshot. Use the source and row together. All date filters use calendar years.

| Route and example | What to read |
| --- | --- |
| `/teams?team=Quetta` | T03 team summaries sorted by team and span. Omit the team for all six. The wins including tie-breaks and the separate L01 final step give 44 and 43. `wins_disagree` flags the difference. |
| `/teams/compare?team=Multan&opponent=Quetta&year=2023&venue=Rawalpindi` | The two sides are required. Year and venue are optional. Look for one provisional fixture with two selected batting rows, 262 for Multan and 253 for Quetta. Reversing the sides reverses their order. |
| `/leaderboards?source=W02&metric_id=bowl_economy&page_size=5` | One span list and a compatible metric are required. Economy ranks low to high. The best qualifying row has an economy of 6.14 across at least 120 legal balls. |
| `/players?source=W02&search=Mohammad%20Irfan` | Discover two separate flagged entries. The default list is B02. Use `sort=name` or `sort=row`. |
| `/players/B02/1` | A single span, full label and measures. Babar Azam has 3,504 B02 runs. Missing inputs produce null measures. No query parameters. |
| `/comparison?source=B02&left=1&right=2` | Compare profiles from two different row numbers in one span list. Labels and reported periods remain visible. No delivery-level matchup is implied. |
| `/matches?team=Multan&year=2023&venue=Rawalpindi&sort=newest` | Search either side of the combined T01/T02 lists. Add `opponent` only with `team`. The default is newest first. `sort=oldest` reverses date order. Fixture key breaks date ties. |
| `/stats?source=T01&metric_id=team_run_rate&team=Multan&venue=Rawalpindi&group_by=year` | One summary and observed groups. Compare 2023 and 2024 to the manual overview check. |

### Explorer response fields in API 1.2.0

`GET /api/v1/teams/compare` includes `outcomes`. A candidate contributes once to `team_wins`, `opponent_wins`, `tied` or `unresolved`. Each batting marker is read from the batting side's perspective. Unsupported or conflicting markers leave the candidate unresolved. Scores never determine the winner. The sum of the four counts equals `candidate_fixtures`.

`GET /api/v1/players/{source}/{source_row}` includes `distribution` with a metric, unit, total spans, usable spans and inclusive integer bins. Each bin gives `low`, `high`, `frequency` and `selected`. Widths are 500 runs in B02, 15 sixes in B03, 15 wickets in W02, 6 catches in F01 and 12 dismissals in F02. Unavailable counts have no selected bin.

The separate nullable `examples` field lists dated high performances by exact display name only. B02 uses B01, B03 uses B04 and W02 uses W01. Fielding and keeping return null. Ambiguous labels suppress examples. Only selected batting scores with enough usable evidence support a median and interquartile range. These points cannot establish a career history or link identities across lists.

Run these requests in a second PowerShell terminal with the service running.

```powershell
$api = 'http://127.0.0.1:8000/api/v1'
$pair = Invoke-RestMethod "$api/teams/compare?team=Multan&opponent=Quetta&year=2023&venue=Rawalpindi"
$pair.candidate_fixtures
$pair.sides | ForEach-Object { $_.team_runs.value }
$stats = Invoke-RestMethod "$api/stats?source=T01&metric_id=team_run_rate&team=Multan&venue=Rawalpindi&group_by=year"
$stats.groups | ForEach-Object { [PSCustomObject]@{ Year = $_.key; Rate = $_.measure.value } }
(Invoke-RestMethod "$api/players?source=W02&search=Irfan").items
```

### Reading list responses

- Players, matches and leaderboards support `page` from 1 to 10,000 and `page_size` from 1 to 50. Defaults are 1 and 10. `total` counts results after search, before paging. An empty or out-of-range page has an empty `items` list. Use `search` for a case-insensitive literal substring of a label or a fixture's side, venue or ISO date.
- Rank only within one list. Use `eligible`, `unavailable`, `below_minimum` and the minimum exposure to explain exclusions. Ranks precede search and pagination. Tied values share a rank. Bounded pages may split ties. Label, span and source row give deterministic tie order. A profile keeps defined results below the ranking threshold.
- Matches group batting rows before pagination. `selected_innings` counts listed rows across the full filtered result. A fixture with `both_listed=false` has no recorded reply or no recorded first innings. Use only the supplied innings. Each contains runs, legal balls, explicit wickets or null, the recorded result from that batting side, list and row. The fixture identifier is provisional.

## Supported statistics

`GET /api/v1/stats` requires one `source` and one `metric_id`. Only these combinations are accepted. The span rows and T03 also support leaderboards. For the exact formulas see [metrics](METRICS.md).

| Source | Metric IDs | Selection for stats |
| --- | --- | --- |
| `T01`, `T02`, `team_innings` | `team_runs`, `team_run_rate`, `team_wickets_lost` | Optional batting `team`, `opponent`, `year` and `venue`. Optional `group_by` takes one of these four names. |
| `T03` | `span_matches`, `ordinary_wins`, `tiebreak_wins`, `decided_wins`, `decided_win_pct` | Exactly one `team`. The span accompanies the result. |
| `B02`, `B03` | `bat_runs`, `bat_sr`, `bat_avg` and, for B03 only, `bat_sixes` | One `source_row`. |
| `W02` | `bowl_wickets`, `bowl_economy` | One `source_row`. |
| `F01` | `field_catches` | One `source_row`. |
| `F02` | `keeper_dismissals`, `keeper_catches`, `keeper_stumpings` | One `source_row`. |

The `summary` reports the pooled result with units, numerator, denominator, counts and missing reason. `groups` contains only observed keys, sorted ascending. Without grouping the array is empty. If the selection is empty, the summary has `value=null` and `reason=no_records`. A valid missing input keeps its own reason. Do not fill absent years or unknown wicket counts with zeros.

Each query parameter may appear once. The service rejects unsupported fields, expressions as metrics, arbitrary groupings, year filters on career spans, identical opposing teams and comparisons of a row with itself. The data cannot establish full season statistics or toss decisions. A franchise suffix provides context only.

## Responses and failures

| HTTP | Example | Client action |
| --- | --- | --- |
| 200 | T01 with the same team and venue in 2018 | Display the empty state. Counts are zero and metric values are null with reason `no_records`. |
| 404 | `GET /api/v1/players/B02/99999` or an unknown path | Check the path and use an existing source row. |
| 405 | `POST /api/v1/overview` | Use GET. |
| 422 | `season=2023`, an invalid team, a duplicate filter or an unsupported parameter | Correct the request using the filter list. Error responses omit the supplied values. |
| 503 | Missing, mismatched or unreadable inputs | Check the local v1 build, then restart the server. Health reports `status=unavailable`. Data routes return `detail=data_unavailable`. |

## Local settings

The server reads process environment variables on startup. The example file is a reference. Set variables in the same terminal before starting Uvicorn. Defaults work from the project root.

| Variable | Default | Meaning |
| --- | --- | --- |
| `DATA_DIR` | `data/processed` | Directory containing `v1/`. Relative paths resolve from the repository root. |
| `FRONTEND_ORIGIN` | `http://localhost:5173,http://127.0.0.1:5173` | Comma-separated local browser origins. Wildcards and non-local hosts are rejected. |

The process reads the assigned manifest and loads T01, T02, T03, L01, B01, B02, B03, B04, W01, W02, F01 and F02 once per startup. Readiness requires all twelve. The loader checks archive identity, processed hashes, keys and score inputs. Changes on disk require a restart. The full cleaning verification checks all tables separately. No API key or external dataset is required.

## Ask CricketIQ

`POST /api/v1/assistant` accepts JSON with a question of 1–320 characters and an optional integer `choice` from a prior clarification. Resubmit the same question with the selected source row. Query parameters and extra body fields return 422. Missing data or an unverifiable stats response returns 503. The response identifies the route and mode, message, citations, choices and the optional full Stats reply. See the [evaluation](../reports/assistant.md).

```powershell
$url = 'http://127.0.0.1:8000/api/v1/assistant'
$body = @{question='Multan Sultans run rate in Rawalpindi 2023 T01'} | ConvertTo-Json
Invoke-RestMethod -Uri $url -Method Post -ContentType 'application/json' -Body $body
$body = @{question='Mohammad Irfan wickets'; choice=17} | ConvertTo-Json
Invoke-RestMethod -Uri $url -Method Post -ContentType 'application/json' -Body $body
```

For [chat](CHAT.md) the optional fields include table (title, headers, rows, source, note), teams (resolved pair) and forecast (the typed prediction response). Comparison and ranking replies use the comparison, teams, teams/compare and leaderboards endpoints. Prediction replies use the same pre-toss endpoint as the dashboard. The browser resolves short follow-ups locally and shows the expanded wording. The API receives one question per request. Clients should use the response mode, preserve row identities and avoid treating an empty result as zero.

Default document mode is `retrieval_only`. Optional extractive generation uses a locally running Ollama service at `127.0.0.1:11434`. Set backend process variables `LLM_PROVIDER=ollama` and `LLM_MODEL` to the name of an already installed local model. Leave both unset for evidence only. No model is installed or downloaded by CricketIQ. When a provider is offline or returns an unverified excerpt the full passage remains visible. No credentials or provider settings belong in the React bundle.

## Verification and remaining scope

Run `python -m pytest -q tests/test_api.py tests/test_api_explorer.py -p no:cacheprovider` with the project interpreter. [Tests](../tests/test_api.py) use isolated fixtures and the local v1 reference when present. The [HTTP check](../scripts/check_api.py) requires the assigned files.

The [extended tests](../tests/test_api_explorer.py) cover comparisons, search, pagination, nulls, read-only behavior and the statistics allowlist. The [overview](../README.md#run-the-react-overview) consumes filters, overview and grouped stats. The explorer also uses team summaries, team comparisons, rankings, player search, profiles, comparisons and matches. Run `python -m scripts.check_overview_contract --check` to compare the ten analytics GET routes and assistant POST with OpenAPI. The service has no general expression or SQL interface.

## Predict a hypothetical next meeting

`POST /api/v1/predict` accepts only `{"first":"Multan Sultans","second":"Quetta Gladiators"}`. Exact names come from the [reviewed list](../backend/prematch.py). The reply includes both teams and probabilities, history, dates, test results, importance and snapshot version. The scenario is fixed to 4 May 2026. Unsupported teams, duplicate names, query strings, custom dates and extra fields such as toss or scores return 422. An absent or mismatched model returns 503. The API reads `DATA_DIR/forecast/forest.json` once at startup. Restart after restoring it. See [the model card](MODEL_CARD.md).

## Edition answers

Send `{"question":"PSL 8 standings on equal points"}` to `POST /api/v1/assistant`. A supported reply sets `route=document` and `mode=edition`. Each citation includes season, topic, publisher, source_date, section, url and the line in [the catalogue](../knowledge/editions.json). A recap has two citations. Unsupported rules or conflicting dates return a notice without citations. A damaged catalogue or stale index returns HTTP 503 for a supported request. A browser follow-up such as “And PSL 10?” is resolved before sending. See [coverage](PSL.md).
