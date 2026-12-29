# CricketIQ | Evidence against R1–R9

[Course requirements](../docs/REQUIREMENTS.md) · [Project report](project_report.md) · [Reproduction](../README.md) · [Task board](../docs/STATUS.md)

**Evidence cutoff** · Original Windows work through PR 13 (`b679f98`) plus Linux and Windows verification on 29 December 2026. The evidence covers local execution.

| Requirement | Finding | Implementation and recorded output | Check or snapshot | Remaining gap |
| --- | --- | --- | --- | --- |
| R1 · Data and preparation | Verified for assigned archive | [Source and hash](../docs/DATA_SOURCE.md), [audit](data_audit.md), [dictionary](../docs/DATA_DICTIONARY.md), [cleaning](cleaning.md) | [Schema tests](../tests/test_dataset_schema.py), [quality tests](../tests/test_data_quality.py), [relationship tests](../tests/test_dataset_relationships.py), [cleaning tests](../tests/test_cleaning.py), [inventory](schema_inventory.json) | All 1,378 rows retained. Official seasons, complete fixtures and definitive person IDs are unavailable. |
| R2 · Descriptive analysis | Verified within scope | [Statistics](../analysis/eda_stats.py), [plots](../analysis/eda_charts.py), [ten findings](eda.md), [figure manifest](eda_manifest.json) | [EDA tests](../tests/test_eda.py), [plot tests](../tests/test_eda_plotting.py), [coverage](figures/01_fixture_coverage.png), [scores](figures/04_team_totals.png) | No toss decisions. Selected lists cannot estimate league-wide distributions. |
| R3 · Interactive analytics | Partial | [React shell](../frontend/src/main.tsx), [trend chart](../frontend/src/Chart.tsx), [API](../docs/API.md), [shared measures](../backend/metrics.py) | [Overview tests](../frontend/tests/overview.test.mjs), [explorer tests](../frontend/tests/explorer.test.mjs), [API tests](../tests/test_api_explorer.py), [screens](#screen-evidence) | Calendar trends only. Head-to-head uses provisional keys. No official season breakdown or delivery-level matchup. |
| R4 · Baseline and forest | Evaluated | [As-of features](../backend/prematch.py), [training](../scripts/train_forecast.py), [model card](../docs/MODEL_CARD.md) | [Time tests](../tests/test_prematch.py), [holdout scores and errors](model/evaluation.json) | Forest trailed majority by 6 decisions. Small, changing population. |
| R5 · Prediction UI | Verified locally | [Prediction](../frontend/src/Prediction.tsx), [endpoint](../backend/prediction.py) | [Parity](../tests/test_forecast.py), [client tests](../frontend/tests/forecast.test.mjs), [screenshot](../docs/screenshots/prediction.png) | Fixed hypothetical scenario. No calibrated or live forecasts. |
| R6 · Cited assistant | Partial | [Notes](../knowledge/psl_v1.json), [retrieval](../backend/retrieval.py), [routing](../backend/assistant_route.py), [statistics tool](../backend/assistant.py), [assistant evaluation](assistant.md) | [Retrieval tests](../tests/test_retrieval.py), [assistant cases](../tests/test_assistant.py), [client tests](../frontend/tests/assistant.test.mjs), [citation](../docs/screenshots/assistant.png) | [Comparisons, rankings, follow-ups and forecast handoff](../docs/CHAT.md) passed [local tests](../tests/test_conversation.py). Official rules and complete edition summaries are absent. Local extraction tested on five Linux prompts and three Windows preview prompts. Development prompts are not an independent benchmark. |
| R7 · Integration and Docker | Local pass, hosting blocked | [Dockerfile](../Dockerfile), [runtime lock](../requirements-api.lock), [test evidence](testing.md), [deployment constraints](../docs/DEPLOYMENT.md) | [Integration tests](../tests/test_integration.py), [container probe](../scripts/check_container.py), [OpenAPI check](../scripts/check_overview_contract.py), [browser script](../scripts/browser_review.cjs) | The PR 14 container ran on Windows Docker Desktop. Windows host and Docker chat probes passed. The live Qwen trial used the host separately. Hosted origins and delivery of the v1 snapshot still need work. No verified live URL. |
| R8 · Repository practice | Local evidence verified | [One repository](https://github.com/Fatima-PU/CricketIQ), [board](../docs/STATUS.md), [decisions](../docs/DECISIONS.md), [exclusions](../.gitignore), [settings template](../.env.example) | [History screen](../scripts/check_release.py), [screen tests](../tests/test_release.py), [PR 11](https://github.com/Fatima-PU/CricketIQ/pull/11) and [PR 12](https://github.com/Fatima-PU/CricketIQ/pull/12) | Confirm instructor access or public visibility. The scan covers local refs and selected patterns only. |
| R9 · Report and individual demo | Documents prepared | [README](../README.md), [report](project_report.md), [practice guide](../docs/VIVA.md), [student walkthrough](../START_HERE.md) | [Screens](#screen-evidence), [reference check](../analysis/check_metrics.py), [metric tests](../tests/test_metrics.py) | Both members must verify the disclosure and demonstrate their own live changes. No viva result or final submission is claimed. |

## Screen evidence

Each image is an actual Chromium capture of the local React production build and local API. No data was mocked. All files are under `docs/screenshots/`.

| Screen | Observable check |
| --- | --- |
| [Overview](../docs/screenshots/overview.png) | T01, 2023, Multan Sultans, Rawalpindi. Three innings, 711 runs, 355 balls and 12.02 runs per over. |
| [Teams](../docs/screenshots/teams.png) | One provisional meeting. Multan and Quetta scored at 13.10 and 12.65 respectively. The two Quetta win sources remain visible. |
| [Rankings](../docs/screenshots/rankings.png) | B02 ranks Babar Azam first with 3,504 runs. |
| [Players](../docs/screenshots/players.png) | Side-by-side B02 spans show Babar Azam and Fakhar Zaman with 3,504 and 2,525 runs. |
| [Matches](../docs/screenshots/matches.png) | The expanded 11 March 2023 candidate shows 262/3 and 253/8. |
| [Prediction](../docs/screenshots/prediction.png) | Cricsheet snapshot, Multan 68.8%, Quetta 31.2%, 76 test decisions. |
| [Assistant](../docs/screenshots/assistant.png) | W02 row 18 gives 6.14 beside the expanded bowling economy citation. |

## 29 December extension

- **Windows before extension.** Main and origin/main matched at b679f98, with 13 merges. The user verified the previous build, 218 Python tests, 21 client tests and Docker smoke checks.
- **New local Linux extension.** 226 Python tests plus nine subtests, 25 Node tests, type check, build, API, forecast reversal, retrieval and OpenAPI checks passed. Chromium exercised seven pages. Prediction worked at 320, 390, 768, 1120 and 1440 CSS pixels with selection, swap, model unavailable and retry. The Python API tests exercised all 28 pairs in both orders.
- **Windows prediction extension.** All 354 export comparisons, 226 Python tests, nine subtests and 25 frontend tests passed. TypeScript, build, OpenAPI, retrieval and API checks passed. The [Windows Docker probe](testing.md#windows-prediction-verification) verified reversal and the 76-match test size. Separate Windows screenshots show the packaged prediction demo.

## Original verification record

- **Windows, merged main.** The supplied console output showed `main` and `origin/main` at `88fd581`, a clean working tree, 257 Git objects reviewed, 158 historical and 158 working paths. Only data placeholders were tracked under the data and index paths. The scan reported no findings.
- **Fresh isolated Linux reproduction.** A new virtual environment and frontend installation started without raw data, processed tables, an index or a bundle. The assigned ZIP restored all 12 files. The consolidated audit, v1 write and check, metric reference, plotting, ten-figure check, index build, retrieval, API smoke test and contract passed. The EDA inputs, code, report and stored image hashes matched. Different renderers prevented a pixel-by-pixel comparison. The production bundle and real API served the six captured screens. This directory had no project Git history. Docker evidence is from the earlier Windows run.
- **Both environments.** 218 Python tests and nine subtests passed. All 21 frontend tests, TypeScript and the production build passed. The Starlette alias and two lucide-react directives emitted warnings. Retrieval yielded 18/18 first hits, 18/18 top-three hits and 9/9 expected limits. These totals cover the implemented functionality only.
