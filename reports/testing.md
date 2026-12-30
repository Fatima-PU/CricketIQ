# CricketIQ integration review

## Final review

**30 December 2026.** GitHub main at [af70339](https://github.com/Fatima-PU/CricketIQ/commit/af703397f4dca053f92018ba9cdb7b21690fdf50) contains [PR #19](https://github.com/Fatima-PU/CricketIQ/pull/19). Its source tree matched the reviewed Linux checkout. The frontend used the same-origin configuration for the combined service. Screenshots use real local data. See [Railway observations](../docs/PUBLIC.md) for the separate public checks.

| Check | Result |
| --- | --- |
| Source validation and cleaning | All 12 CSVs passed hash checks. The pipeline retained 1,378 records and classified 866 missing markers. |
| EDA and metrics | All ten saved figure hashes and inputs agreed. The renderer differed, so the comparison excluded newly rendered pixels. Raw and cleaned counts agreed on 711 runs from 355 balls. |
| Forecast | The reviewed Cricsheet archive matched its digest. The training script reproduced all 354 comparisons and the 76-match test results. |
| Retrieval | 59 passages, 447 dimensions, 28 of 28 expected top results and 11 of 11 boundary checks on development questions. |
| Regression | Python 3.12.16 ran 283 tests and 9 subtests. Node 24.24.0 ran 31 frontend tests. All passed. TypeScript, OpenAPI agreement, local HTTP checks and the production build passed. |
| Browser | Chromium checked the cover, keyboard entry, logo return, filter changes, all seven views, forecast reversal and source citations. The mobile cover used a 390 × 844 viewport. |
| Limits | The separate Windows Docker and Qwen results below are historical. This Linux run used the combined launcher directly. No new Docker or Ollama execution, Windows checkout sync or instructor assessment is claimed. |

The first Python run failed the environment-location check. Running the suite from the required project `.venv` fixed it. The initial local web rehearsal used a development API address. Rebuilding with the production same-origin setting restored the dashboard. No tests or thresholds changed. The build still reports two non-blocking lucide-react directive warnings.

## Earlier reviews


**Step 14 · Supported integration and Docker checks passed.** The browser review used a fresh Linux directory and local API. Windows Docker Desktop ran the packaged API with the assigned v1 snapshot. This historical run precedes the prediction extension and live extraction trial. See the [29 December extension](coverage.md#29-december-extension).

## One selection through four layers

The source is v1, T01 highest totals. The batting team is Multan Sultans, the venue is Rawalpindi and any opponent is eligible. Years refer to the calendar. The computation is total runs × 6 / total legal balls. Treat each selection as a group of listed innings.

| Year | Innings | Runs | Legal balls | Python and API | Dashboard | Assistant |
| --- | ---: | ---: | ---: | --- | --- | --- |
| 2023 | 3 | 711 | 355 | 12.016901408450705 | 12.02 | 12.02 |
| 2024 | 2 | 428 | 240 | 10.7 | 10.70 | 10.70 |
| 2018 | 0 | — | — | null, no_records | No listed innings | No listed records |

The [regressions](../tests/test_integration.py) compare the shared Python query, overview, stats and the entire stats object returned by the assistant, including the source, filters and original value. The [browser review](../scripts/browser_review.cjs) checks the displayed values against the same reference cases. The alternate year exercises the available calendar filter. A season request returns 422.

## Coverage and limitations

| Requirement | Result | Evidence |
| --- | --- | --- |
| R1–R2 · Data and EDA | Checked in part | The 12 assigned files matched. Cleaning reproduced 1,378 rows and 866 missing markers. The suite exercised analysis code. This review did not regenerate the ten EDA figures. |
| R3 · Browser analytics | Pass for tested cases | Real API with production React build. Multan and Quetta showed 262 and 253, team swap and match navigation worked. Search covered 2023-03-11 and no match. Rankings led to Babar Azam and Fakhar Zaman comparison at 3,504 and 2,525 runs. |
| R4–R5 · Prediction and order | Blocked at Step 14 | No independent match register or valid pre-toss histories. No model, prediction route, probability or order test. See [data gap](../docs/FEATURES.md). |
| R6 · Assistant | Partial | The browser expanded docs/METRICS.md, Definitions beside Rashid Khan's 6.14. W02 row 48 returned 22 wickets. Row 17 returned 45 in the API test. The assistant declined a PSL 8 rules question. No live model or official edition verification. |
| R7 · Integration | Pass locally | Nine new tests cover values, missing records, invalid team and player IDs, mismatched choice, repeated checks across sources and unsupported season. The full run passed 213 tests and nine subtests with one Starlette deprecation warning. |
| R7 · Docker | Pass on Windows | Docker Desktop built and started the API. Container health and real HTTP checks passed for v1, the overview, numeric assistant response and citation. |
| R8–R9 · Handover | In progress | PR 10 was merged. Step 14 review, final report and publication remain open. |

## Fresh directory run

The isolated run used Linux x86-64, Python 3.12.16 and Node 24.24.0. The directory contained a project source copy and previously verified local raw CSVs. It started without a virtual environment, frontend dependencies, compiled UI, processed snapshot or index. Git cloning and ZIP extraction were outside this check. Use the [Windows setup](../README.md#set-up-a-fresh-checkout) and assigned archive instructions on a new machine. Do not copy credentials or another machine's generated index.

Commands run from the isolated directory, with the focused suite and full suite after adding the integration checks.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --disable-pip-version-check --retries 1 --only-binary=:all: -r requirements.txt -r requirements-rag.txt
npm --prefix frontend ci --ignore-scripts --include=dev --include=optional --no-fund --no-audit --fetch-retries=0
.venv/bin/python -B -m pip check
.venv/bin/python -B -m scripts.setup_dataset
.venv/bin/python -B -m analysis.clean_dataset --write
.venv/bin/python -B -m analysis.clean_dataset --check
.venv/bin/python -B -m scripts.check_retrieval --build
.venv/bin/python -B -m scripts.check_overview_contract --check
.venv/bin/python -B -m scripts.check_api
.venv/bin/python -B -m pytest -q -p no:cacheprovider tests/test_integration.py
.venv/bin/python -B -m pytest -q -p no:cacheprovider
npm --prefix frontend run typecheck
npm --prefix frontend test
npm --prefix frontend run build
```

The retrieval set passed 18/18 first results and 9/9 limits. The contract, API smoke check, type check, all 21 Node tests and the production build passed. Vite reported two lucide-react directive warnings. The Linux npm environment also emitted an http-proxy configuration warning. No provider was configured.

### Browser run

Start Uvicorn and the built UI in separate terminals. Use a third terminal for the review. The run used Playwright 1.62.1 already present in the isolated tool environment and Chromium at /tmp/chromium. The desktop viewport was 1360 × 940. The assistant was also checked at 390 × 844. Both servers stopped after the review.

```bash
.venv/bin/python -B -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
.venv/bin/python -m http.server 5173 --bind 127.0.0.1 -d frontend/dist
CHROMIUM_PATH=/tmp/chromium node scripts/browser_review.cjs
```

For an optional Windows repeat, use the [two local servers](../README.md#run-the-react-overview). If Playwright is absent, these commands install an isolated test dependency and a Chromium browser without modifying the frontend package files. They need network access. Use a new terminal at the project root.

```powershell
npm.cmd install --prefix artifacts/browser-qa --ignore-scripts --no-save --no-audit --no-fund playwright@1.62.1
node .\artifacts\browser-qa\node_modules\playwright\cli.js install chromium
$env:NODE_PATH = (Resolve-Path .\artifacts\browser-qa\node_modules).Path
node scripts/browser_review.cjs
```

### API package and container

The lock covers the API and local retrieval on CPython 3.12 Linux amd64. Each of the 44 packages has a pinned version and wheel SHA-256. The base image uses a Python minor-version tag and may change. To review lock updates, resolve on that platform using the following command. Keep the report outside Git. For each install entry use metadata name and version plus download_info.archive_info.hashes.sha256. Review changes before replacing the lock.

```bash
.venv/bin/python -m pip install --only-binary=:all: --disable-pip-version-check --dry-run --ignore-installed --report ../lock.json -c requirements.txt -r requirements-rag.txt fastapi uvicorn httpx numpy pandas pydantic starlette
```

A second environment in the parent directory installed the lock without the development dependencies. The commands below use the first environment for the local HTTP client. The API server ran from a separate folder containing the paths selected by the Docker allowlist. The processed data stayed in the original clean directory. The retrieval index was built again in the runtime folder.

```bash
python3 -m venv ../runtime
../runtime/bin/python -m pip install --disable-pip-version-check --only-binary=:all: --require-hashes -r requirements-api.lock
../runtime/bin/python -m pip check
# From the sibling directory containing only the selected runtime paths
../runtime/bin/python -B -m scripts.check_retrieval --build
../runtime/bin/python -B -m scripts.check_retrieval --check
DATA_DIR="$(cd ../clean/data/processed && pwd)" ../runtime/bin/python -B -m uvicorn backend.main:app --host 127.0.0.1 --port 18000 --no-access-log
# From the original clean directory
.venv/bin/python -B -m scripts.check_container --port 18000
.venv/bin/python -B -m scripts.check_container --docker
```

The separate Linux host passed the local port check for health, overview, assistant statistics and citation. That environment had no Docker CLI. The Windows run below verified the container.

## Windows verification on the Step 14 branch

The student ran the host checks on `feature/testing-docker` from `6b77a78`. All 12 raw files and 12 processed tables matched the assigned v1 archive. The API smoke test, TypeScript contract, type check, 21 frontend tests and production build passed. The nine integration tests passed both separately and within the 213 passing Python tests. Pytest also reported nine passing subtests and one Starlette deprecation warning. The retrieval check passed 18 first-result cases and nine boundary cases. The Vite build reported two lucide-react directive warnings and a temporary output directory notice.

Docker CLI 29.8.2 and Compose v5.5.1 were installed. The first engine check could not reach the Linux named pipe. Docker Desktop subsequently reported running, and the engine returned `linux`. The checker used Docker directly.

```powershell
docker --version
docker compose version
docker info
.\.venv\Scripts\python.exe -B artifacts\prepare_testing.py
docker desktop start
docker desktop status
docker info --format '{{.OSType}}'
.\.venv\Scripts\python.exe -B -m scripts.check_container --docker
```

The preparation helper is local. The [README](../README.md#test-the-api-with-docker) gives the standalone Docker steps for a fresh checkout.

| Windows Docker check | Result |
| --- | --- |
| Build and startup | Passed on linux/amd64. Image ID `sha256:4dfdbdfdb3698db28b093edd66fd4a4fe35b33c0447952bfa2c2ab0495a0709d`. |
| Container health | Docker reported healthy and GET /health returned HTTP 200 with status ok and data version v1. |
| Overview | The T01 selection for Multan Sultans in Rawalpindi in 2023 returned three innings, 711 runs from 355 legal balls and 12.02 runs per over after rounding. |
| Assistant | The statistics response matched the overview measure and filters. The batting strike rate answer cited the Definitions section of docs/METRICS.md. |

The checker published a temporary loopback port and mounted only the processed v1 folder read-only. It stopped its temporary container after the HTTP checks. The image ID identifies this local build. There was no deployment. Browser results above come from the separate Linux run against a host API. Windows browser automation against this container was not run. This earlier run excluded prediction and live generation.

## Windows prediction verification

On 29 December 2026 the team tested `feature/psl-prediction` from `b679f98` using Python 3.14.11 on Windows. The first run skipped the offline fit. After installation from `requirements-ml.txt`, scikit-learn 1.8.0 reproduced the saved model, manifest and evaluation. All 354 exported predictions agreed with the fitted pipeline. These comparisons check the implementation. The 76 held-out results measure accuracy, with 38 correct for the forest and 44 for the majority classifier.

| Check | Observed result |
| --- | --- |
| Host | 226 Python tests and 9 subtests passed, no skips. One Starlette deprecation warning. |
| Frontend | TypeScript, 25 client tests and production build passed. Two lucide-react directive warnings. |
| Services | The OpenAPI contract, 18 retrieval prompts, 9 boundary cases and local API checks passed. The expected 404 and 422 responses covered invalid selections. |
| Browser | The packaged demo showed Multan at 68.8% against Quetta and 24 prior meetings between Lahore and Karachi. The Windows screenshots were separate from the container test. |
| Container | The Linux engine built image `sha256:ee42ba48302dee2669271ba7aa139754214835e610a92014c3d6a8ec7d5ccb1e`. Health, prediction reversal and the 76-game holdout size passed. |
| HTTP evidence | The overview and assistant agreed on 711 runs, 355 legal balls and 12.02 runs per over. The strike rate answer cited the Definitions section. |

Docker Desktop status reported stopped while the Linux engine responded and completed the checks. The [probe](../scripts/check_container.py) mounted both v1 and forecast folders read-only. No public deployment was tested. See the [setup](../README.md#prediction-setup) and [model card](../docs/MODEL_CARD.md).

To repeat on the prepared checkout, run these commands in PowerShell. The training check preserves the reviewed files.

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py -B -m scripts.train_forecast
& $py -B -m pytest -q -rs -p no:cacheprovider
& $py -B -m scripts.check_container --docker
& $py -B -m scripts.check_api
```

## Windows chat extension

The team’s Windows logs showed 261 Python tests and nine subtests passing with a Starlette deprecation warning. All 28 frontend tests passed. The API contract, build and local release screen passed before the source launcher update. Docker tested the team reversal, holdout size, chat forecast, wicket ranking, player comparison, overview and citation. The local Ollama check ran separately on the host through the ZIP. See [examples](assistant.md#windows-demonstration). The later source launcher was checked on Linux and still needs a Windows rehearsal.

## Step 19 · Edition checks on Linux

The original dataset, audit, cleaning, metrics, EDA, 354 forecast comparisons, API, contract and index checks passed. Pytest passed 277 tests plus nine subtests with one Starlette warning. The client passed 30 tests, type checking and production build with the previous bundler warnings. Chromium exercised the [archive](../docs/PSL.md) at 320, 390, 768, 1120 and 1440 pixels. The host HTTP probe verified the PSL 8 citation. The source launcher verified the PSL 11 recap and PSL 10 boundary alongside three local Qwen excerpts. The Windows results follow.

## Step 19 · Windows verification

The team ran these checks on feature/psl-knowledge from PR 15 (b9ca78a), before staging. The [walkthrough](../docs/PSL.md#check-the-installed-source) lists the commands. The preview also displayed PSL 8 and 11 finals, separate final and tournament awards, PSL 9 playoffs and the PSL 8 league Super Over limit.

| Check | Observed result |
| --- | --- |
| Python and API | pip check passed. Pytest passed 277 tests and nine subtests in 19.91 seconds with one Starlette deprecation warning. The API and OpenAPI contract checks passed, including the expected 404 and 422 cases in the API probe. |
| Frontend | Type checking passed. All 30 tests passed with zero skips. The production build succeeded in 1.41 seconds with two lucide-react directive warnings. The temporary classroom build also reported an output directory notice. |
| Retrieval | 59 notes and 447 TF-IDF dimensions. Expected first and top-three results for 28/28 development questions and 11/11 expected boundaries. |
| Host assistant | qwen2.5:0.5b returned local_extract for strike rate, bowling economy and batting average. W02 row 18 displayed 6.14. The archive returned the PSL 8 rule and PSL 11 recap and withheld the unsupported PSL 10 rule. |
| Docker Desktop | The linux/amd64 API passed health and real HTTP checks, the PSL 8 source, comparison, wicket rankings, forecast reversal, holdout size, chat forecast and the 711 runs from 355 balls reference. The Ollama checks used the host process separately. |

Local Docker image ID from the Windows run was `sha256:2aa3c00350abacaaf6d111a20b9535e030442b27f5e9dbd458ac4bb530616bd7`. A rebuild may produce a different ID. These checks cover local execution only. Public hosting remains unverified.
