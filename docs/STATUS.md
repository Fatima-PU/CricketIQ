# CricketIQ task board

**30 December 2026 · Railway deployment verified · Submission materials prepared**

The [assigned archive](DATA_SOURCE.md) is set up. The [consolidated audit](../reports/data_audit.md) is verified. The [dictionary](DATA_DICTIONARY.md) and [cleaning report](../reports/cleaning.md) cover all 12 tables. The [metric definitions](METRICS.md) describe the supported selections and remaining limits.

| Step | Work | Suggested branch | State | Evidence |
| --- | --- | --- | --- | --- |
| 00 | [Environment check](../steps/00-preflight.md) | Read only | VERIFIED | Windows toolchain confirmed |
| 01 | [Project foundation](../steps/01-foundation.md) | main | VERIFIED | Two tests passed, 12 exclusions and 39 included paths checked |
| 02 | [Dataset audit](../steps/02-audit.md) | feature/data-audit | VERIFIED | Audit merged in [PR 1](https://github.com/Fatima-PU/CricketIQ/pull/1). |
| 02.1 | [Dataset setup](DATA_SOURCE.md) | feature/data-audit | VERIFIED | Local feature branch and 12 CSVs verified |
| 02.2 | [CSV loading and schema](../reports/dataset_schema.md) | feature/data-audit | VERIFIED | 12 tables, source hashes and both reports verified |
| 02.3 | [Missing values and duplicates](../reports/data_quality.md) | feature/data-audit | VERIFIED | All 12 files checked, 866 dash markers, no exact within-file duplicates |
| 02.4 | [Data relationships](../reports/relationships.md) | feature/data-audit | VERIFIED | 44 candidate batting pairs and 219 provisional fixtures. Quetta discrepancy recorded. |
| 02.5 | [Dashboard and ML feasibility](../reports/feasibility.md) | feature/data-audit | VERIFIED | 215 provisional winner labels. General prediction unsupported. Teaching scope pending review. |
| 02.6 | [Consolidated dataset audit](../reports/data_audit.md) | feature/data-audit | VERIFIED | Four analyses reproduced and eight supporting files checked. R1–R9 mapped. |
| 02.7 | Git review of dataset audit | feature/data-audit | VERIFIED | Merge `17c4ca9` and local main verified after PR 1. |
| 03 | [Cleaning and data dictionary](../steps/03-clean.md) | feature/cleaning | VERIFIED | Cleaning merged in [PR 2](https://github.com/Fatima-PU/CricketIQ/pull/2). |
| 03.1 | Branch preparation | feature/cleaning | VERIFIED | Started at the Step 02 merge. |
| 03.2 | [Field mapping and cleaning rules](DATA_DICTIONARY.md) | feature/cleaning | VERIFIED | 133 column positions mapped. All 866 dashes classified without replacing values. |
| 03.3 | [Typed tables and reconciliation](../reports/cleaning.md) | feature/cleaning | VERIFIED | 1,378 rows preserved. Rebuild and join checks passed locally. |
| 03.4 | Manual cleaning checks | feature/cleaning | VERIFIED | Score examples, missing markers and Git exclusions reviewed. |
| 03.5 | Merge and verification | feature/cleaning | VERIFIED | Merge `bccaa27` checked on local main. |
| 04 | [Shared cricket metrics](../steps/04-metrics.md) | feature/metrics | VERIFIED | Merged in [PR 3](https://github.com/Fatima-PU/CricketIQ/pull/3) and checked on main. |
| 04.1 | Branch preparation | feature/metrics | VERIFIED | Based on the verified Step 03 merge. |
| 04.2 | [Metric formulas and filters](METRICS.md) | feature/metrics | VERIFIED | Reference, rate comparisons and test suite passed locally. |
| 04.3 | Manual reference | feature/metrics | VERIFIED | The independent PowerShell calculation matched 12.02 runs per over. |
| 04.4 | Merge and verification | feature/metrics | VERIFIED | The student verified `fab2409` on main and origin/main. |
| 05 | [Exploratory analysis](../steps/05-eda.md) | feature/eda | VERIFIED | [PR 4](https://github.com/Fatima-PU/CricketIQ/pull/4) merged and checked on main. |
| 05.1 | Branch and dependency inspection | feature/eda | VERIFIED | Clean branch from the metrics merge. Initial dependency check passed. |
| 05.2 | [Plotting environment](../analysis/check_plotting.py) | feature/eda | VERIFIED | PNG and reference verified locally. Regression suite passed. |
| 05.3 | [Figures and findings](../reports/eda.md) | feature/eda | VERIFIED | Ten figures, report, raw cross-checks and regression suite passed locally. |
| 05.4–05.10 | EDA review and merge | feature/eda | VERIFIED | Ten plots reviewed, 58.44% reproduced, merge `36e3cc6` verified. |
| 06 | [FastAPI analytics](../steps/06-api.md) | feature/analytics-api | VERIFIED | [PR 5](https://github.com/Fatima-PU/CricketIQ/pull/5) merged at `f7a5fda`. HTTP and regression checks passed on main. |
| 06.1 | Branch and environment | feature/analytics-api | VERIFIED | Clean branch from `36e3cc6`. Initial package check passed. |
| 06.2 | [Local API](API.md) | feature/analytics-api | VERIFIED | Three routes, OpenAPI, local HTTP check and automated tests passed. |
| 06.3 | Manual check in Swagger | feature/analytics-api | VERIFIED | Student confirmed health, filters, overview and two calendar years. |
| 06.4 | [Explorer and statistics](API.md) | feature/analytics-api | VERIFIED | Eight more read-only routes. Loopback and regression checks passed. |
| 07 | [React overview](../steps/07-overview.md) | feature/overview | VERIFIED | PR 6 merged at `3170846`. Windows post-merge checks passed. |
| 07.1 | Branch and tools | feature/overview | VERIFIED | Clean branch from `f7a5fda`. Windows Node 24.13.1 and npm 11.8.0. |
| 07.2 | [Dashboard and API types](../README.md#run-the-react-overview) | feature/overview | VERIFIED | Contract, type check, client tests and production build passed. |
| 07.3–07.11 | Windows browser and staging checks | feature/overview | VERIFIED | Filtered values, empty selection, reset, recovery and 19 staged paths reviewed. |
| 08 | [Teams, players and matches](../steps/08-explorer.md) | feature/explorer | Merged | PR 7 merged at `c4afc76`. |
| 08.1 | Branch and dependencies | feature/explorer | VERIFIED | Clean branch from `3170846`. Frontend packages listed and pip check passed on Windows. |
| 08.2 | [Explorer](../README.md#explore-teams-rankings-players-and-matches) | feature/explorer | VERIFIED | API, contract, backend tests, TypeScript, client tests and build passed. |
| 08.3 | Browser and API evidence | feature/explorer | Reviewed | Windows Overview and isolated desktop and mobile checks recorded. |
| 08.4 | Working tree and exclusions | feature/explorer | VERIFIED | 26 expected paths before staging. Only data placeholders tracked. |
| 09 | Pre-toss features | feature/psl-prediction | VERIFIED locally | [Prior-only feature and leakage checks](FEATURES.md) |
| 10 | Baseline and Random Forest | feature/psl-prediction | VERIFIED locally | [Evaluation on 76 later decisions](MODEL_CARD.md) |
| 11 | Prediction | feature/psl-prediction | VERIFIED locally | [Local browser snapshot](screenshots/prediction.png) |
| 12 | [Document retrieval](../steps/12-retrieval.md) | feature/retrieval | PARTIAL | [Local search](RAG.md) tested. See [Step 19](PSL.md) for later edition coverage. |
| 13 | [Cited assistant](../steps/13-assistant.md) | feature/assistant | PARTIAL | [Assistant evaluation](../reports/assistant.md). Ollama trial recorded separately. Selected editions added in Step 19. |
| 13.1–13.2 | Branch and Windows checks | feature/assistant | VERIFIED | Base `7ec12c5`. API checks, retrieval, tests, TypeScript and build passed. |
| 13.3–13.4 | Windows browser review | feature/assistant | Reviewed | Rashid Khan economy, two Mohammad Irfan entries and missing edition coverage. |
| 13.5 | Pre-staging review | feature/assistant | VERIFIED | 11 modified and eight new paths. No tracked data or generated index files. |
| 14 | [Integration tests and Docker](../steps/14-qa-docker.md) | feature/testing-docker | VERIFIED for supported workflows | [Host integration, browser and Docker evidence](../reports/testing.md). Forecast reversal verified separately after PR 13. |
| 14.1–14.2 | Host integration | feature/testing-docker | VERIFIED | Windows and Linux tests passed. The browser review used Linux. |
| 14.3–14.4 | Docker Desktop and API container | feature/testing-docker | VERIFIED | Linux engine, build, health, overview, assistant and citation passed on Windows. |
| 15 | [Release and deployment](../steps/15-release.md) | feature/release | VERIFIED | [Combined Railway service](PUBLIC.md) checked on 30 December. |
| 15.1 | Merge and branch | feature/release | VERIFIED | PR 11 merged at `d874acb`. Clean branch and Windows type check confirmed. |
| 15.2 | Release checks | feature/release | Reviewed locally | History screen and focused Windows tests passed during preparation. Visibility and account limits remain unverified. |
| 15.3–15.8 | Release review merge | feature/release | VERIFIED locally | PR 12 merged at `88fd581`. The earlier review covered local execution. |
| 16 | [Report and individual evaluation](../steps/16-report.md) | feature/report | DOCUMENTED | [Report](../reports/project_report.md), [coverage](../reports/coverage.md) and [viva](VIVA.md). Individual assessment pending. |
| 17 | Prediction integration | feature/psl-prediction | VERIFIED locally | [Windows reproduction and Docker](../reports/testing.md#windows-prediction-verification). See Step 20 for the public API check. |
| 18 | [Conversational assistant](CHAT.md) | feature/advanced-assistant | Local pass | Windows host, Docker probe and three local model excerpts verified. PR 15 merged at b9ca78a. |
| 19 | [PSL archive](PSL.md) | feature/psl-knowledge | Local pass | 11 final recaps and awards, selected rules for 8, 9 and 11. [Windows verification](../reports/testing.md#step-19--windows-verification). |
| 20 | Public deployment | feature/public-deployment | VERIFIED | [Hosted checks](PUBLIC.md) and real API responses. |
| 21 | University welcome page | feature/welcome-page | VERIFIED | [PR #19](https://github.com/Fatima-PU/CricketIQ/pull/19), [af70339](https://github.com/Fatima-PU/CricketIQ/commit/af703397f4dca053f92018ba9cdb7b21690fdf50), desktop and phone entry. |
| 22 | Final evidence | Documentation | PREPARED | [Results](../reports/testing.md#final-review), [report](../reports/project_report.md) and [individual rehearsal](VIVA.md). |

## Evidence log

### 27 December 2026 · Initial setup

The initial Windows review identified PowerShell, Git 2.53.0, a 64-bit Python 3.14.11 interpreter, pip 26.3, venv and ensurepip. It also recorded Node.js 24.13.1 and npm 11.8.0. The project had no parent repository or raw files.

The local setup initialized `main`, created a project environment, confirmed interpreter isolation and installed the three direct dependencies. A shell startup problem interrupted the first verification attempt. The later manual checks below resolved that gap.

### Student verification on Windows PowerShell

| Check | Reported result |
| --- | --- |
| Interpreter | Isolated project `.venv`, Python 3.14.11, 64-bit, pip 26.3 |
| Direct package versions | pandas 3.1.2, NumPy 2.5.5 and pytest 9.2.0 |
| `python -m pip check` with the project interpreter | No broken requirements found. |
| `python -m pytest -v` with the project interpreter | `test_project_environment` and `test_numerical_operations` both passed in 4.59 seconds. |
| `git status -sb` | Branch `main`, no commits. The ownership issue was resolved with a repository-specific trust exception. |
| `git check-ignore -q --no-index` | 12 of 12 sample paths were ignored. |
| `git status -sb -uall` | All 39 expected paths were untracked on `main`, including four placeholders. |
| `git ls-files --cached --ignored --exclude-standard` | No paths were printed. The pasted Windows transcript did not include the numeric exit code. |

The twelve probes were `.venv/Scripts/python.exe`, `.env`, `.env.local`, `credentials.json`, `kaggle.json`, `private.key`, `data/raw/sample.csv`, `data/processed/sample.csv`, `artifacts/model/model.joblib`, `knowledge/index/index.faiss`, `.pytest_cache/test` and `reports/generated/chart.png`.

### 27 December 2026 · Independent review of the uploaded copy

- Reviewed [Step 01](../steps/01-foundation.md), the Python source, both smoke tests, the environment template and supporting documentation. The environment metadata showed Python 3.14.11 and disabled system site packages. The three requirements matched the distribution metadata and the student's package list.
- Ran `git status -sb -uall` against a local review copy with the archived branch, repository settings and exclusions. Git returned exit code 0, no commits on `main` and exactly 39 untracked paths. The list matched the Windows transcript.
- Ran `git ls-files --cached --ignored --exclude-standard`. It returned exit code 0 and no paths. The index was empty. Separate `git check-ignore --no-index` checks confirmed that all 12 probe paths were excluded and none of the 39 required paths was ignored.
- Confirmed the four placeholders in `analysis/`, `reports/`, `data/raw/` and `data/processed/`. Both Python files parsed successfully. No duplicate non-empty files or broken relative documentation links were found.

The Windows runtime results above come from the student. The review used the uploaded files on Linux and did not run Windows executables, rebuild the environment or reinstall dependencies.

### 2026-12-27 · Dataset setup

The local checkout was clean before setup. The initial commit `00299b0` was verified on main with 39 paths. Both origin URLs point to `Fatima-PU/CricketIQ`. The active branch is `feature/data-audit`. Only `data/raw/.gitkeep` is tracked under the raw directory. No ignored files were tracked and no changes were staged.

The assigned archive matched its expected SHA-256 and passed the ZIP integrity check. All 12 original CSVs matched the archive byte for byte, all 12 paths passed Git ignore checks and the existing placeholder remained unchanged. The original archive was preserved.

### 2026-12-27 · CSV loading and schema inspection

- The local setup check verified all 12 raw file hashes. The inspection counted 1,378 mixed-grain rows and 133 column positions. The [schema inventory](../reports/schema_inventory.json) preserves the ordered headers, examples and type families.
- `python -m analysis.inspect_dataset --check` reproduced both reports. File hashes matched before and after inspection.
- The project interpreter passed `python -m pytest -q -p no:cacheprovider`, including both foundation checks and the focused dataset tests. Git ignored all 12 CSV paths. Only the placeholder was tracked inside `data/raw/`.

### 2026-12-27 · Missing values and duplicates

- `python -m scripts.setup_dataset` verified all 12 CSVs against the original hashes. The schema comparison passed. `python -m analysis.audit_quality --check` reproduced both quality reports.
- Across 14,232 cells, 866 standalone dashes occurred in 552 records. No blank cells, outer whitespace, repeated internal whitespace or additional review markers were detected.
- No exact row repeated inside one CSV. B01 and B04 shared 27 distinct exact records. T01 and T02 shared none. The pairwise check requires identical ordered headers.
- The project interpreter passed `python -m pytest -q -p no:cacheprovider`. Raw hashes remained unchanged and Git ignored all twelve CSV paths.

### 2026-12-27 · Relationships and cricket value checks

- The local dataset, schema and quality checks passed. `python -m analysis.audit_relationships --check` reproduced the relationship reports from the assigned files. All 12 source hashes were preserved.
- The two batting lists have 27 exact shared rows and 17 additional candidate pairs that differ by a star. Of 100 bowling records, 73 have one matching batting total for the opposing team in that innings.
- The 300 team innings grouped into 219 possible fixtures. Seven ground labels and nine calendar years were observed across the five dated tables. The team summary and timeline differ by one win for Quetta. That issue remains open.
- The project interpreter passed `python -m pytest -q -p no:cacheprovider`. Git ignored all 12 raw CSVs. The passing checks establish reproducibility and preserve the documented limitations.

### 2026-12-27 · Dashboard and model feasibility

- The setup, schema, quality, relationship and feasibility checks passed. The archive contains 12 assigned CSVs. Git ignored all 12 raw paths and the project interpreter passed `python -m pytest -q -p no:cacheprovider`.
- The [report](../reports/feasibility.md) covers seven proposed KPIs, ten chart questions, page and filter limits, prediction scope and assistant routing. `python -m analysis.audit_feasibility --check` reproduced the report and its JSON companion.
- The team lists yield 219 candidate fixtures, including four unresolved ties. The proposed split groups 167 earlier and 48 later labels by date. This is an availability check. No model was trained or evaluated.

### 2026-12-28 · Consolidated dataset audit

- The student reported 38 tests and four subtests passing at the end of Step 02.5 on Windows. The current checks are recorded separately below.
- The Step 02.6 runner verified the assigned files, checked all 12 raw paths against Git exclusions and confirmed that the new report, code and tests are visible to Git.
- `python -m analysis.compile_audit --check` reproduced the eight supporting reports and the consolidated audit. The project interpreter passed `python -m pytest -q -p no:cacheprovider` before this update.
- The audit distinguishes 258 dated candidate keys, 219 team-list keys and 215 provisional winner labels. Quetta wins still differ across T03 and L01. The instructor's decision on a limited model comparison remains open.

### 2026-12-28 · Local review of the dataset audit

- The Step 02.6 Windows run passed 48 tests and four subtests in 1.19 seconds. The source files matched the manifest and the consolidated report agreed with the eight supporting reports.
- The local Step 02.7 review repeated the package consistency check, input verification, combined audit and test suite. The intended change includes 31 paths. All twelve raw CSVs were ignored. Only the placeholder was tracked under `data/raw/`.
- The 26 additions comprise nine analysis files, two setup files, five test modules, one manifest and nine reports. The five edited documents explain reproduction, publication scope and known limitations.

### 2026-12-28 · Step 02.7D · Dataset credit

- The student's Windows check verified commit `6c60a9d` on `feature/data-audit`. All 31 reviewed paths matched. The run passed 48 tests and four subtests.
- The [source record](DATA_SOURCE.md) identifies the Kaggle author, license, upstream credit and use of examples. The README includes the attribution. GitHub publication and merge require separate verification.

### Step 02.7F · Merge verification

- The student verified `main` and `origin/main` at `17c4ca9` after merging PR 1. The Windows run passed 48 tests and four subtests. The audit confirmed 31 paths and the original 12 CSVs.

### Step 03.1–03.2 · Branch and rules

- The branch was created from the verified merge. The local setup checked the original archive contents against the manifest, reproduced the audit, validated the field plan and ran the test suite.
- The plan classifies 123 unreported durations, 437 possible zeros and 306 other unresolved markers. It writes no processed data.

### Step 03.3 · Cleaning and verification

- The student's Step 03.2 Windows run passed 62 tests and four subtests. The subsequent cleaning checks reproduced the source audit, tested the parsers, built v1, reloaded its types and compared the output with an independent rebuild.
- The 12 source tables retain 1,378 rows. The 866 dash cells have separate evidence. Seventy-two bare scores omit wickets. The observed team lists form 219 provisional fixture keys. See the [report](../reports/cleaning.md) for unmatched counts and key checks.

### 2026-12-28 · Steps 03.4–03.5 · Cleaning review and merge

- The student checked the first batting and team score examples and the five dash categories on Windows. Only the two placeholders were tracked under the data folders.
- PR 2 merged cleaning commit `f650503` into `main`. The student's PowerShell output showed `main` and `origin/main` at `bccaa27`. The cleaned build passed verification and the suite passed 78 tests and four subtests.

### Steps 04.1–04.2 · Shared analytics

- The local run checked the metrics branch, exclusions, dependencies, assigned files and processed v1 build. It ran `python -m analysis.check_metrics --check` and `python -m pytest -q -p no:cacheprovider` successfully.
- The T01 selection reconciled three Rawalpindi high totals for Multan Sultans in 2023. The 711 runs from 355 legal balls give 12.02 runs per over. The check compared 1,166 rates with printed values. Another 34 batting averages across overlapping lists lacked a reported not-out count.
- The team lists retain 300 innings and 219 candidate keys. Team summary and timeline wins for Quetta still differ. Sample and coverage limits remain in [METRICS.md](METRICS.md).

### Steps 04.3–04.4 · Metrics review and merge

The student's PowerShell review confirmed T01 rows 1, 5 and 32. The three Multan Sultans scores in Rawalpindi give 711 runs from 355 legal balls. PR 3 merged `99629c9`. On `main` at `fab2409` the student reported 108 tests and four subtests passing. The cleaned tables and metric checks passed. Only placeholders were tracked under the data folders.

### Steps 05.1–05.2 · Plotting readiness

The student created `feature/eda` from the merged metrics branch. The initial environment had pandas, NumPy and pytest. Matplotlib and Seaborn were missing.

The local setup verified the current environment, the v1 data and the shared metrics. With Matplotlib 3.11.2 and Seaborn 0.13.2, `python -m analysis.check_plotting --preview` rendered a PNG for the three selected innings and matched the combined 12.02 runs per over. The dependency check and `python -m pytest -q -p no:cacheprovider` passed. The preview stays in the ignored output folder.

### Step 05.3 · Exploration of the selected records

The Step 05.2 Windows run passed 112 tests and four subtests. The preview showed the three innings and the 12.02 combined rate. The diagnostic preview remains excluded from Git.

The local analysis ran `python -m analysis.eda --write` and `python -m analysis.eda --check`. The ten figures and Markdown report passed verification. The test suite ran with `python -m pytest -q -p no:cacheprovider`. The raw records and processed tables remained local.

There are 219 provisional pairings across 300 listed innings. Only 228 scores give explicit wicket counts. The high list has no entry for 2018. The report documents sample bias, missing toss and season fields and the different Quetta totals.

### Steps 05.4–05.10 · EDA review and merge

The manual check reproduced 45 / 77 × 100 = 58.44% for Multan. PR 4 merged `316c0eb` at `36e3cc6`. The student's Windows output showed local main and origin/main together. All ten figures matched. The suite passed 128 tests and four subtests. Both data directories tracked only their placeholders.

### Steps 06.1–06.2 · Local service

The student started `feature/analytics-api` from `36e3cc6` with Python 3.14.11 and a clean package check. The API setup checked the assigned data, v1 build and EDA outputs. It preserved installed versions and recorded the verified API dependencies.

The local `python -m scripts.check_api` check returned 200 for health, filter options and the overview. The Multan Sultans selection in Rawalpindi gave 12.02 runs per over in 2023 and 10.70 in 2024. The 2018 selection returned an empty result. A season parameter returned 422. The automated suite passed, including tests of unavailable input (503).

### Step 06.3 · Student review on Windows

The first API run passed 145 tests and four subtests with two dependency deprecation warnings in the TestClient stack. The interpreter reported no broken requirements. Swagger returned HTTP 200 for readiness, filter options and both T01 queries. For Multan Sultans in Rawalpindi, the 2023 response contained 3 innings, 711 runs, 355 legal balls and 14 wickets lost. Changing only the year to 2024 returned 2 innings, 428 runs, 240 legal balls and 9 wickets lost.

### Step 06.4 · Explorer and statistics

The extended `python -m scripts.check_api` check verified the OpenAPI paths and live HTTP results. It found 262 and 253 runs in one provisional pairing, separate Quetta win totals of 44 and 43, distinct W02 entries and the two grouped rates of 12.02 and 10.70. A missing player row returned 404. Invalid grouping and an excessive page size returned 422.

The local `python -m pytest -q -p no:cacheprovider` suite passed, including checks for a missing table (503), a valid empty result (200), invalid filters, tied ranks and stable pagination. The remaining coverage limits include incomplete seasons, provisional keys, missing wicket counts, ambiguous player identities and no toss choices.

### Step 06 · Merge and Windows verification

After PR 5, `main` and `origin/main` matched at `f7a5fda`. The API check passed for all eleven routes. Pytest reported 163 passes, four passing subtests and two TestClient dependency deprecation warnings. Only the two placeholders were tracked in the raw and processed directories.

### Step 07.2 · Overview verification

The OpenAPI comparison, TypeScript check, eight Node tests and production build passed. With the v1 API and Vite running in an isolated Linux checkout, Chromium showed 711 runs at 12.02 in 2023 and 428 at 10.70 in 2024 for T01, Multan Sultans, Rawalpindi. The 2018 empty state, reset, chart and table controls, narrow screens and retry after simulated connection refusal were checked. The client test suite exercises late responses.

### Step 07.3–07.11 · Windows overview review

The student reviewed the React dashboard against the local v1 API on Windows. Both lists together showed 47,997 runs from 35,095 legal balls at 8.21 runs per over, six batting sides and 219 provisional fixtures. Only 228 of 300 innings reported wickets. The total wickets card showed a dash.

For Highest totals (T01), Multan Sultans batting in Rawalpindi against all opponents, the dashboard matched the reference API results.

| Calendar year | Listed innings | Runs | Legal balls | Runs per over | Wickets lost |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2023 | 3 | 711 | 355 | 12.02 | 14 |
| 2024 | 2 | 428 | 240 | 10.70 | 9 |

The same selection in 2018 showed “No listed innings”. Reset restored the default totals. With Uvicorn stopped, the dashboard showed “Data unavailable” and a Retry button. After restarting the API, the connected dashboard and default cards returned.

The OpenAPI contract check and TypeScript check passed. Pytest reported 163 passing tests, four passing subtests and two TestClient deprecation warnings. All eight frontend tests passed. The production build succeeded with two bundler warnings about the `use client` directive in `lucide-react`.

The initial staged review included 19 paths. The cached whitespace check and tracked ignored-file check returned no findings. Only the two placeholders were tracked under the raw and processed data directories.

### Step 07 · Merge verification

The student merged PR 6 and fast-forwarded local main to `3170846`. Windows reported 163 Python tests and four subtests passed, eight client tests passed, a clean contract check, type check and successful production build. Two TestClient deprecation warnings and two lucide-react directive warnings remained. Only the two placeholders were tracked under raw and processed data. Git status was clean.

### Step 08.2 · Explorer implementation and isolated review

The isolated Linux check used the assigned v1 tables, a local FastAPI process and a production build in Chromium. The HTTP and OpenAPI checks, 168 unittest cases across data, cleaning, metrics, EDA and API suites, TypeScript, 16 Node tests and the build passed. The project-environment smoke tests belong to the student checkout.

- Multan Sultans and Quetta Gladiators in Rawalpindi in 2023 returned one candidate with one Multan win. The table showed 13.10 and 12.65. Opening 2023-03-11 showed 262/3 and 253/8. Switching sides, reset, sorting, pagination, date search and a no-result search were exercised.
- Bowling economy showed Rashid Khan at 6.14 from 666 legal balls. B02 profiles showed Babar Azam with 3,504 runs in 88 innings and Fakhar Zaman with 2,525 in 84. The first row was disabled as a second choice. Two Mohammad Irfan entries remained separate in W02.
- The browser checked all five pages at 390 CSS pixels. This does not establish support on every device. Verified season IDs and direct delivery matchups remain unavailable.

### Step 08.3 · Windows checks and independent verification

On Windows, the API check and OpenAPI comparison passed for the updated service. Pytest reported 170 passing tests and nine passing subtests. TypeScript and all 16 client tests passed. Vite built the client in a temporary directory. The two TestClient deprecation warnings, two lucide-react directive warnings and temporary output directory notice did not stop the checks.

The Windows screenshot showed all five navigation tabs and the connected Overview with 47,997 runs, 35,095 legal balls, 8.21 runs per over, 219 provisional fixtures and six teams. Wickets were reported for 228 of 300 innings. Only Overview was confirmed visually on Windows. The other browser checks were performed in the isolated environment described above.

An independent API check covered all 15 team pairs in both orders. The 219 provisional fixtures included 81 with both scores listed. Four had tied result markers. Both date orders reconciled to the same 300 innings. Checks also covered six ranking metrics, profiles and comparisons across five player lists, repeated-row rejection and an empty match search. A fresh build matched the files used for the isolated browser review.

### Step 08.4 · Pre-staging review

On feature/explorer at 3170846, Git listed 17 modified and nine new files. The unstaged whitespace check and tracked ignored-file check returned no findings. Only the two .gitkeep placeholders were tracked under data/raw and data/processed. The staged diff needs its own whitespace check, including the new files.

### Step 08 · Merge verification

PR 7 merged at `c4afc76`. Local main and origin/main matched when the student created feature/prematch-features. The working tree was clean.

### Step 09 · Prediction data review

The relationship, feasibility and consolidated audit checks reproduced the reports. All 30 focused audit tests passed. The 300 selected innings yield 219 provisional keys, 215 provisional winners and four unresolved ties. T02 rows 37 and 39 both record a tie in Sharjah on 2018-03-02.

The [data gap](FEATURES.md) prevents verified pre-toss histories and an independent evaluation sample. No feature function, split or model was built. Leakage and split tests remain unrun. R4 and R5 remain open.

### Step 09 · Merge verification

PR 8 merged at `5f2470a`. The Windows feasibility and consolidated audit checks passed. Pytest reported 170 passes, nine passing subtests and two warnings. Only the two data placeholders were tracked. The assigned dataset remains the sole allowed source. Steps 09–11 remain blocked for prediction.

### Step 12 · Retrieval review

A separate Linux checkout used 19 project notes grounded in the assigned archive. All 18 answerable development questions retrieved the expected passage first, and nine limit checks passed. The full suite reported 180 passes, nine passing subtests and one warning. This verifies retrieval only. No generated replies or chat interface were tested. See [the review](RAG.md) for limitations and reproduction.

### Step 12 · Merge verification

PR 9 merged at `7ec12c5`. On Windows the 19 passages produced 18/18 top-one hits and nine passing boundary checks. All 180 Python tests and nine subtests passed with one warning. Local main matched origin/main and no generated index files were tracked.

### Step 13 · Assistant implementation

The isolated Linux run passed 204 Python tests, nine subtests, 21 Node tests, type checking, contract comparison and production build. Chromium exercised the assigned v1 API at three widths. [Evidence](../reports/assistant.md) distinguishes actual retrieval and stats from mocked model calls.

### Step 13.1–13.5 · Windows checks before staging

The student created `feature/assistant` from `7ec12c5`. On Windows, `pip check`, the API smoke test and the OpenAPI comparison passed. Retrieval matched 18/18 first results and 9/9 boundary cases. Pytest passed 204 tests and nine subtests with one Starlette deprecation warning. TypeScript, 21 client tests and the temporary production build passed. Vite reported two lucide-react directive warnings and a temporary output directory notice.

The Windows browser showed the bowling economy formula and 6.14 runs charged per over for Rashid Khan (W02 row 18, 2021–2023). It offered separate choices for Mohammad Irfan (W02 rows 17 and 48). For PSL 8 standings on equal points, it explained that the archive lacks verified editions. The Windows evidence covers the choices and the displayed passage. The separate Linux review covered citation expansion and row selection.

A separate Linux API check matched both selected rows to the assigned W02 table. Row 17 had 45 wickets and row 48 had 22. The API also returned 3,504 runs for Babar Azam and 12.02 runs per over on display for Multan Sultans in Rawalpindi in 2023 (T01, 711 runs from 355 legal balls). Live model generation remains unverified. The document response used retrieval only.

Before staging, `git status -sb -uall` listed 11 modified and eight new files. The unstaged whitespace check found no issues in tracked changes. Git listed no tracked ignored files, only the two data placeholders and no files under `knowledge/index`.

### Step 13 · Merge verification

PR 10 merged at `6b77a78`. Windows main and origin/main matched. The dependency check, 18 retrieval cases, nine limits, API, OpenAPI, 204 Python tests, nine subtests, TypeScript, 21 frontend tests and production build passed. One Starlette warning and two bundler warnings remained. Only the data placeholders were tracked. Live generation and official edition evidence remain open.

### Step 14 · Integration review

In a fresh Linux directory, dependencies installed from project files and the assigned CSVs reproduced 12 tables. The API, Python query, React dashboard and assistant agreed for the reference year, alternate year and empty selection. The full run passed 213 Python tests, nine subtests and 21 frontend tests. The separate minimal runtime passed the loopback smoke test. See [testing](../reports/testing.md) for browser coverage, warnings, lock details and limitations. Docker was unavailable in that environment.

### Step 14 · Windows host and container verification

The Windows host passed 213 Python tests including nine integration cases, nine subtests, 21 frontend tests, API and contract checks, type checking and the production build. The Docker Desktop Linux engine became reachable after the initial connection error. The linux/amd64 build passed its health check. HTTP requests verified the v1 overview and matching assistant statistics for Multan Sultans in Rawalpindi in 2023 (T01, 711 runs, 355 legal balls and 12.02 runs per over). The assistant returned the expected batting strike rate citation. The [testing report](../reports/testing.md) records the commands, image ID and separate browser coverage. Prediction order remains blocked and live generation remains unverified.

### Step 14 · Merge verification

[PR 11](https://github.com/Fatima-PU/CricketIQ/pull/11) merged `0cd322f` at `d874acb`. The supplied Windows results show 213 passing Python tests, nine passing subtests, one Starlette warning, 21 frontend tests and a successful production build with two bundler warnings. Docker passed health, the 711-run overview, assistant agreement and citation checks. Dependency, OpenAPI and retrieval checks passed. Only the two data placeholders were tracked across the data and generated index directories.

### Step 15 · Release evidence

The Windows branch began clean at the PR 11 merge. The preparation check reviewed 24 reachable commits and 11 first-parent merges on main, verified the PR 11 parents and checked local refs, index and visible files with the [release screen](../scripts/check_release.py). The five focused release tests and nine integration tests passed. This is a pattern-based review of the local checkout. Remote visibility, unfetched objects and final staged changes require separate review.

In an isolated Linux copy the v1 check, contract, type check, build, API smoke test and Chromium review passed. Missing tables returned 503 and a hosted frontend origin was rejected. The [deployment guide](DEPLOYMENT.md) records the measurements, official documentation, offline commands and remaining checks. No hosted test ran. Prediction remains blocked, official editions are unavailable and live generation is unverified.

### Step 15 · Post-merge evidence

[PR 12](https://github.com/Fatima-PU/CricketIQ/pull/12) merged `40ba16f`. The student's Windows log shows a clean main matching origin/main at `88fd581`. The local screen checked 257 objects and 158 historical paths. No ignored files were tracked. Only the two data placeholders were tracked in the raw, processed and index locations. All 218 Python tests and nine subtests passed, with one deprecation warning. All 21 frontend tests, type checking, OpenAPI and the production build passed. Two lucide-react warnings remained. Retrieval matched 18/18 first results and all nine limits. Remote visibility and public deployment remain unverified.

### Step 16 · Final evidence review

A fresh Linux project copy used Python 3.12.16, Node 24.24.0 and npm 11.21.3. A new environment, locked frontend install, extraction of the assigned ZIP, audit, v1 build, metrics, plotting, ten-figure verification, retrieval index, API smoke check and OpenAPI comparison passed. Python and client test counts matched Windows. The production build served the [six screen captures](../reports/coverage.md#screen-evidence) with the real local API. The browser verified the opponent filter and 13.10 for Quetta as opponent. The local copy lacked the student's Git history and Docker engine. Git and container evidence use the separate Windows logs.

The [evidence matrix](../reports/coverage.md) distinguishes demonstrated results from gaps. At that review prediction was blocked and edition coverage incomplete. The following update supersedes the prediction and live model status. The project has two members. Both must verify the report and rehearse the individual viva exercises.

### Post-PR 13 · New model and screen

Windows main matched origin/main at b679f98 before these changes. Instructor clarification allowed the supplementary match data. In an isolated Linux copy, 226 Python tests and nine subtests, 25 client tests, the production build and seven screen checks passed. The [model card](MODEL_CARD.md) records the baseline advantage. A real [local Ollama trial](../reports/assistant.md) accepted two extracts in five prompts. Earlier blocked entries describe the Kaggle-only stage. No deployment or push is implied.

### Step 17 · Windows verification

The team applied the prediction extension on `feature/psl-prediction` from `b679f98`. The packaged browser demo showed the Multan–Quetta estimate and the Lahore–Karachi history. The integrated checkout reproduced all 354 predictions with scikit-learn 1.8.0. All 226 Python tests, nine subtests and 25 frontend tests passed. The contract, build, API and [Docker checks](../reports/testing.md#windows-prediction-verification) passed. The initial Git screen found no tracked data beyond the placeholders. The forecast and supplementary archive stay local.

### Step 18 · Assistant follow-ups and tools

PR 14 merged at 556afb7. The Windows post-merge log records 226 Python tests, nine subtests, 25 client tests, a clean build and 354 forecast parity checks. The team started feature/advanced-assistant from that merge.

The separate Linux review passed 261 Python tests, nine subtests and 28 frontend tests. Type checking, build, the OpenAPI check, source audit, cleaning, metrics, EDA, retrieval, forecast parity and host HTTP checks passed. Chromium exercised all seven views and checked chat at five widths. Five live local selections matched their sources. See [results](../reports/assistant.md) and the [rehearsal](CHAT.md). The subsequent Windows checks are recorded below. No hosted result is claimed.

### Step 18.4 · Windows evidence and source launcher

The Windows host passed 261 Python tests, nine subtests and 28 frontend tests. The Docker probe checked rankings, comparisons, forecast parity and citations. In the separate Windows preview, Ollama 0.40.26 with qwen2.5:0.5b returned three verified local excerpts. The assistant displayed 6.14 for Rashid Khan from W02 row 18. See the [standalone comparison](../reports/assistant.md#windows-demonstration).

The [source launcher](CHAT.md#launch-from-the-installed-project) passed a Linux check of the three formulas, source references and economy value. Chromium verified the three local model labels. Repeat the launcher check in the Windows checkout before submission.

### Step 19 · PSL archive

The Windows source launcher passed the three local Qwen excerpts before PR 15. The new clean branch started at b9ca78a with 19 passages, 18/18 first hits and 9/9 boundaries. The isolated Linux review passed 28/28 first hits and 11/11 boundaries across 59 passages. See [tests](../reports/testing.md#step-19--edition-checks-on-linux). No remote change was made by this review.

### Step 19.3 · Windows verification

The team rebuilt the local index from 59 passages in 447 dimensions. Retrieval matched 28/28 first results and 11/11 limits. The [installed source checks](PSL.md#check-the-installed-source) passed, including the host Qwen checks and the separate Docker API probe. The local Git scan found no flagged content. It cannot guarantee that every credential would be detected. Only the two data placeholders were tracked under the checked data and index folders.

### Step 19.4 · Overview detail

The Kaggle credit and coverage notes now appear in Data guide. The overview distinguishes partial wicket counts from complete totals. Its default card shows 1,428 wickets from 228 reporting innings. Missing scores do not contribute a zero. Using a negative top margin for the header overlap leaves 48 CSS pixels of bottom padding. The updated Linux build passed 279 Python tests, nine subtests, 30 frontend tests and the contract check. Chromium verified both lists, each list alone and the end spacing at five widths. Recheck this follow-up on Windows before committing.

### Step 20 · Public deployment preparation

Windows main and origin/main matched PR 17 at 17b59ee. The classroom build passed the local Qwen, archive and forecast checks. The separate combined service on Linux passed 283 Python tests, nine subtests, 31 frontend tests, type checking, the API contract, 28 retrieval hits and 11 boundary checks. The isolated runtime served React and real API calls on one loopback port with only the selected runtime inputs. Chromium checked all seven views. No Docker daemon was available in that Linux environment.

## Final review on 30 December 2026

[Open CricketIQ](https://cricketiq-production-435498a7.up.railway.app/?v=19#welcome). GitHub main showed [af70339](https://github.com/Fatima-PU/CricketIQ/commit/af703397f4dca053f92018ba9cdb7b21690fdf50) after [PR #19](https://github.com/Fatima-PU/CricketIQ/pull/19). The public application served the new cover and public API checks passed. The [evidence matrix](../reports/coverage.md) distinguishes source limitations from implementation results. The [latest screenshots](../reports/coverage.md#screen-evidence) use the locally reproduced production build with actual project data.

The earlier dated notes describe the state at each review. Fatima and Sana still need to rehearse their own changes and confirm their individual contributions. Course submission and assessment are separate from this technical review.
