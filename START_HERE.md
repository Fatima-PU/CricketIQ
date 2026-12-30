# CricketIQ student guide

For the final demonstration, start with the [current setup](README.md#set-up-a-fresh-checkout), [project report](reports/project_report.md), [coverage matrix](reports/coverage.md) and [viva guide](docs/VIVA.md). Use the [local demo](README.md#run-the-react-overview). For the current assistant, follow the [index rebuild and archive rehearsal](docs/PSL.md). Try [Prediction](docs/MODEL_CARD.md) and swap the team selections. [Open CricketIQ](https://cricketiq-production-435498a7.up.railway.app/?v=19#welcome) for the Railway demo. Use the [five-minute walkthrough](docs/DEMO.md) and [hosted checks](docs/PUBLIC.md).

The earlier exercises below document the development sequence. Branch names and file counts in those exercises refer to earlier reviews. Stay on the current checkout for the final demonstration. Use [the board](docs/STATUS.md) for current status.

## Open the right workspace

Select the local CricketIQ folder containing `AGENTS.md`, `requirements.txt` and `docs/` in Codex. For a new chat, ask Codex to read [the project instructions](AGENTS.md) and follow [RESUME](steps/RESUME.md) in read-only mode. Local files and tools can differ from those in a cloud workspace.

## Inspect the local dataset

Run these checks from the repository root. The audit was developed on `feature/data-audit`. Once merged, the same commands work on `main`. Use the [README checks](README.md) with the existing virtual environment. Keep the setup and inspection modules inside the project. Check `git status -sb -uall` and keep the raw CSVs out of version control.

For a manual check, open [the schema report](reports/dataset_schema.md) and find B01. Compare its first record with `Highest individual score.csv`. Confirm that `145*` retains the star. Then check L01 and compare the empty first CSV header with the label assigned by pandas.

For the quality check, open [the data quality report](reports/data_quality.md). In the high-score list B01, count the standalone dashes in `Mins`. There are 54 in 100 records. Compare the third data record in B01 with the sixteenth in B04, excluding headers. Both show RR Rossouw scoring 121 at Rawalpindi on 10 March 2023. This single performance qualifies for both rankings. Leave both records in place.

For Step 02.4, open the [relationship report](reports/relationships.md). Find CA Ingram in B01 and B04 at Sharjah on 24 February 2019. Compare the opponent, runs, balls, fours and sixes. Explain the difference between `127*` and `127` before deciding whether these appear to describe the same innings. Keep both records unchanged.

For Step 02.5, open the [feasibility report](reports/feasibility.md). Check the split by adding 167 and 48, then add the four unresolved ties. This should recover 219 candidate fixtures. The two lists contain 300 innings because some fixtures contribute two rows.

**Viva practice.** Why could a 180 versus 175 match be absent from both team lists even when the winner is clear?

## Check the final dataset audit

Run `python -m analysis.compile_audit --check` in the project environment. In section 3 of the [combined audit](reports/data_audit.md), find the 2018 row. The five dated lists have 33 candidate keys. Remove four player-only keys to get 29 team-list keys, then exclude two ties to get 27 provisional labels. No source rows are deleted by this calculation.

**Viva practice.** Why would a count of 258 candidate fixtures overstate the number of examples with a provisional winner?

## Verify the audit change

Use `git status -sb -uall` to review the branch and changed files. In the original Step 02 review, five documents changed and 26 files were added. Before committing, inspect `git --no-pager diff --cached --stat` and run `git diff --cached --check`. The command `git ls-files --cached --ignored --exclude-standard` should list nothing. Under `data/raw/` only `.gitkeep` belongs in Git.

In the pull request, compare `feature/data-audit` against `main`. Review the scope of the examples, the two different Quetta win counts and the limitation on prediction. The pull request and Git history provide the record of publication and merge.

## Review the cleaning rules

The audit was merged in [pull request 1](https://github.com/Fatima-PU/CricketIQ/pull/1). Work on `feature/cleaning` for Step 03. Start with the [dictionary](docs/DATA_DICTIONARY.md). Reproduce the plan with `python -m analysis.plan_cleaning --check` from the project root using the existing environment.

**Manual check.** Compare B01 and B04 in the dictionary. The 54 and 69 unreported batting durations sum to 123. A dash in minutes supplies no duration. The F02 dismissal total may support a zero for a missing component when the other component already equals the total. Explain why the two cases need different rules.

## Check the cleaned tables

Run `python -m analysis.clean_dataset --check` in the project environment after the [build](README.md#build-the-cleaned-tables). Read the [cleaning report](reports/cleaning.md). The original audit and field checks remain reproducible.

**Manual check.** In `data/processed/v1/T01.csv` the first two data rows should retain scores `262/3` and `253/8`. They share a provisional fixture key at Rawalpindi on 11 March 2023. Both innings remain in the file. In `B01.csv` compare the first two rows with the original list. The second duration stays empty and has an entry in `dash_evidence.csv`.

## Check the shared metrics

The cleaning pipeline was merged in [pull request 2](https://github.com/Fatima-PU/CricketIQ/pull/2). Use `feature/metrics` for Step 04. Read the [metric definitions](docs/METRICS.md) and follow the [verification commands](README.md#verify-the-cricket-metrics).

**Manual check.** In `data/processed/v1/T01.csv`, select Multan Sultans batting in Rawalpindi during calendar year 2023. Check the source row numbers 1, 5 and 32. Convert 19.1 overs to 115 balls. Add all three run counts and ball counts separately, then multiply runs by six and divide by balls. Compare with `python -m analysis.check_metrics --reference`. The other side's innings belong in a fixture search.

**Viva practice.** Why does the average of individual strike rates differ from the strike rate calculated from total runs and balls faced?

## Verify the EDA environment

Run the [plotting check](README.md#verify-plotting-for-eda) and use `python -B -m analysis.check_plotting --preview` with the project interpreter for the local preview. Read the chart from Multan's perspective. The team names at the left identify the opponents.

**Manual check.** On 10 March, Multan scored 244 runs from 115 legal balls. Check that the bar reads 12.73. The dashed line represents 711 runs from all 355 legal balls and should read 12.02. Explain why these selected innings cannot describe the whole season.

## Review the ten EDA figures

Follow the [reproduction steps](README.md#reproduce-the-exploratory-analysis) and open the [report](reports/eda.md) in Markdown preview. Read each question, trace the sample back to its table and explain one finding and one limitation in your own words.

**Manual check.** Find Multan Sultans in `data/processed/v1/T03.csv`. Add 45 ordinary wins, 31 ordinary losses and one tie-break loss. There are 77 decisions. The two no-results stay outside the denominator. Compare 100 × 45 / 77 with Figure 2.

**Viva practice.** What would you need to know before using the spread of selected high scores as a measure of a batter’s career consistency?

## Check the first API routes

Use the [API guide](docs/API.md) to start the local server. Open `/docs`, expand `GET /api/v1/overview` and select **Try it out**. Choose source `T01`, team `Multan Sultans`, venue `Rawalpindi` and year `2023`. Leave the opponent blank. Execute and inspect `filters` and `team_run_rate`.

**Manual check.** Change only the year to 2024. Confirm that the echoed year and sample size change. Compare the first result of 711 runs from 355 legal balls with 428 from 240 in the second. In 2018 the same selection is empty.

**Viva practice.** Why should an empty selection return a null rate instead of zero?

## Check the explorer routes

In the [interactive API](http://127.0.0.1:8000/docs), expand `GET /api/v1/teams/compare` and choose **Try it out**. Enter `Multan Sultans`, `Quetta Gladiators`, `Rawalpindi` and `2023` for team, opponent, venue and year. One provisional fixture contains two batting innings. The first side has 262 runs, the second 253. Swap the sides. The two contributions switch order and the fixture count remains one.

Try `GET /api/v1/stats` with `source=T01`, `metric_id=team_run_rate`, `team=Multan`, `venue=Rawalpindi` and `group_by=year`. Leave the year blank. Compare the 2023 and 2024 entries to the overview. Only calendar years represented in the selection appear.

**Viva practice.** Why group innings by fixture before splitting match results into pages?

## Check the overview screen

Follow the [two-terminal instructions](README.md#run-the-react-overview). Open Data guide for metric definitions and coverage. Check the Network tab for `overview` and both `stats` requests.

Choose **Highest totals**, **Multan Sultans** as the batting team and **Rawalpindi**. Leave the opponent unrestricted. Change only the calendar year.

| Year | Innings | Runs | Legal balls | Runs per over | Wickets lost |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2023 | 3 | 711 | 355 | 12.02 | 14 |
| 2024 | 2 | 428 | 240 | 10.70 | 9 |

The selected year changes the cards, ranking and highlighted point. The chart retains other years for context. Check the tooltip or switch to the table. Try 2018 for an empty result, then reset. Stop the API with Ctrl+C in terminal 1, refresh the dashboard and check the visible error. Restart the API and select Retry.

**Viva practice.** Why divide six times the total runs by the total legal balls when innings lengths differ?

## Check the explorer screens

Start the [API and dashboard](README.md#run-the-react-overview) in separate terminals. Keep both processes running.

1. In Teams, select Multan Sultans and Quetta Gladiators, 2023 and Rawalpindi. Look for one provisional fixture and one Multan win. The table should show 13.10 and 12.65 runs per over in 2023.
2. Choose **View matches** and expand 2023-03-11. Confirm 262/3 and 253/8. Reset to 219 candidates, try oldest first, advance a page and search for the date. An unmatched search should give an empty state.
3. In Rankings, choose Bowling and Economy. Check the minimum of 120 legal balls. Return to Batting, open Babar Azam and compare with Fakhar Zaman. Check runs and innings. Try selecting the first row twice.
4. In Players, switch to Bowling and search for Mohammad Irfan. Check both flagged rows. Reset and repeat the navigation on a narrow screen.

**Viva practice.** What would you report alongside a comparison of a two-innings sample and a forty-innings sample?

## Check the assistant

With the [retrieval index](docs/RAG.md) built, start the [dashboard and API](README.md#run-the-react-overview) and choose **Assistant**. Try “Explain bowling economy and show Rashid Khan’s economy”. Expand the source and check the Definitions heading in docs/METRICS.md. Check W02 row 18 and 6.14 in the numeric card. Ask “Mohammad Irfan wickets” and choose one of the two rows. Ask about PSL 8 points and confirm that the answer explains missing coverage.

## Check integration and Docker

Use the [integration report](reports/testing.md) to compare T01 for Multan Sultans in Rawalpindi. The dashboard and Assistant should show 12.02 in 2023 and 10.70 in 2024. Both show no records in 2018. Follow the [Docker exercise](README.md#test-the-api-with-docker) if a local Linux container engine is available. Record the actual container result separately. Keep prediction and live generation gaps visible.

## Development references

Use one public or instructor-approved GitHub repository. Keep `main` stable and branch from the updated main branch for each task. Follow the [requirements](docs/REQUIREMENTS.md) and use the branch suggestions on the task board. Record commands, actual results and limitations. Review changes through a pull request where useful.

Select one task card at a time. Use [REVIEW](steps/REVIEW.md) for a read-only review, [FIX](steps/FIX.md) to isolate an error and [VIVA](steps/VIVA.md) to practice explaining a change. Never paste credentials or personal paths into a report.

## Data prerequisite

The [source record](docs/DATA_SOURCE.md) documents the assigned archive. Keep it separate from the Cricsheet supplement that powers Prediction. Keep all raw files local. Document unsupported metrics explicitly.
