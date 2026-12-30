# CricketIQ | Pakistan Super League analytics

**DS-522 · Tools and Techniques in Data Science · Supervisor Dr. Muhammad Nadeem Majeed**

**Project team** · Fatima Ali · Sana Ahmed

[Open CricketIQ](https://cricketiq-production-435498a7.up.railway.app/?v=19#welcome) · [Dashboard](https://cricketiq-production-435498a7.up.railway.app/#dashboard) · [Deployment evidence](docs/PUBLIC.md)

![University of the Punjab project cover](docs/screenshots/welcome.png)

Open the site root to see the University of the Punjab project cover. Select **Explore Dashboard** to open Overview. The CricketIQ logo returns to the cover. A link ending in `#dashboard` opens Overview directly.

How quickly did Multan Sultans score at Rawalpindi? The answer depends on which innings the archive includes. CricketIQ lets a reader choose a score list, inspect the underlying counts and check the result against a cited explanation.

[Project report](reports/project_report.md) · [Evidence by requirement](reports/coverage.md) · [Viva guide](docs/VIVA.md) · [Task board](docs/STATUS.md) · [Release review](docs/DEPLOYMENT.md)

[Quick demo and rehearsal](docs/DEMO.md) · [Prediction setup](#prediction-setup)

**Windows classroom demo with local Qwen.** Rebuild the local index with `python -B -m scripts.check_retrieval --build` in the project environment after this update. From the prepared project root, run `.\.venv\Scripts\python.exe -B -m scripts.classroom --ollama`. This launches the current frontend and API together at http://127.0.0.1:8765/. See [setup and verification](docs/CHAT.md#launch-from-the-installed-project).

**[Ask CricketIQ](docs/CHAT.md).** Type a question, follow up about the last player or team pair, compare results and see a separate forecast. [See the comparison](docs/screenshots/chat.png).

**Railway deployment verified on 30 December 2026.** The application and its API share one public origin. See the [single-service setup](docs/PUBLIC.md). The combined Docker build uses same-origin requests. The local classroom demo is verified. [Prediction](docs/MODEL_CARD.md) uses a separate Cricsheet snapshot. The [assistant](reports/assistant.md) returns retrieved passages and checked statistics. The [PSL archive](docs/PSL.md) covers finals and tournament awards for PSL 1–11 and selected playing conditions for PSL 8, 9 and 11. [View the recap](docs/screenshots/editions.png). Optional Ollama extraction was tested separately on Linux.

![The 2023 Multan Sultans high totals at Rawalpindi show 711 runs from 355 legal balls and a run rate of 12.02](docs/screenshots/overview.png)

## Dataset and interpretation

The original analytics and assistant use Muhammad Khalid's [Pakistan Super League Datasets](https://www.kaggle.com/datasets/muhammadkhalid/pakistan-super-league-datasets), which credits ESPNcricinfo. The [source record](docs/DATA_SOURCE.md) records [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and the [manifest](docs/dataset_manifest.json) identifies the assigned ZIP. CricketIQ normalizes labels and cricket notation, derives metrics and creates charts. Keep the original ZIP, CSVs, processed tables and search index out of Git.

- The [audit](reports/data_audit.md) covers 12 CSVs and 1,378 records of different kinds. The [cleaning pipeline](reports/cleaning.md) retained all rows and stored 866 dash cells as nulls.
- T01 and T02 contain 300 selected team innings and omit scores from 165 through 189. Their 219 candidate fixtures have no official match IDs. Calendar years describe the dates present.
- The combined lists contain 47,997 runs in 35,095 legal balls, or 8.21 runs per over. The dashboard labels 1,428 wickets as a partial count from 228 of 300 innings. The other 72 innings have no explicit count.

## Explore teams, rankings, players and matches

| Screen | Try it | Evidence |
| --- | --- | --- |
| Overview | Select Highest totals, 2023, Multan Sultans and Rawalpindi. Change only the year to 2024 to see 10.70. | [Filtered overview](docs/screenshots/overview.png) |
| Teams | Compare Multan and Quetta in Rawalpindi in 2023. Swap sides and inspect the yearly chart. | [Team comparison](docs/screenshots/teams.png) |
| Rankings | Switch between batting runs and bowling economy. Check the qualification rule. | [Batting leaderboard](docs/screenshots/rankings.png) |
| Players | Compare Babar Azam and Fakhar Zaman in B02. Each card retains the reported span. | [Player comparison](docs/screenshots/players.png) |
| Matches | Open 11 March 2023. Both listed innings belong to one provisional fixture. | [Expanded fixture](docs/screenshots/matches.png) |
| Prediction | Swap Multan and Quetta. The same team retains the same estimate. | [Prediction and evaluation](docs/screenshots/prediction.png) |
| Assistant | Ask for Rashid Khan's economy and expand its definition. Try “Mohammad Irfan wickets” for clarification. | [Answer and source](docs/screenshots/assistant.png) |

Screenshots come from Chromium running the production frontend with the local v1 API. See the [mobile welcome page](docs/screenshots/welcome-mobile.png) and the [unfiltered dashboard](docs/screenshots/overview-default.png). The date, venue and team pair link the two listed scores in the [match example](docs/screenshots/matches.png).

## Architecture

1. [Setup](scripts/setup_dataset.py) checks the assigned archive. [Cleaning](analysis/clean_dataset.py) creates versioned tables under `data/processed/v1`. [EDA](analysis/eda.py) and the API reuse [Python filters](backend/filters.py), [metrics](backend/metrics.py) and [queries](backend/analytics.py).
2. [FastAPI](backend/main.py) loads a snapshot at startup. A [contract check](scripts/check_overview_contract.py) compares OpenAPI with the [TypeScript client types](frontend/src/contract.ts). React and Recharts display the selected data and round rates for presentation.
3. The [assistant router](backend/assistant_route.py) sends numerical questions through the validated statistics endpoint. [Local retrieval](backend/retrieval.py) searches 59 reviewed notes with LangChain, TF-IDF and FAISS. Ambiguity prompts a choice and unsupported requests receive a coverage message.

4. [Prediction](backend/prediction.py) loads a reviewed JSON forest at startup. [Offline training](scripts/train_forecast.py) and API inference share pre-toss history logic. The separate [Cricsheet PSL archive](https://cricsheet.org/downloads/psl_json.zip) is available under [ODC-By 1.0](https://cricsheet.org/licensing/).

## Set up a fresh checkout

Use a complete Git checkout. From its root, use Windows PowerShell with 64-bit Python, Git and Node.js. The Windows setup used Python 3.14.11, Node 24.13.1 and npm 11.8.0. A separate Linux reproduction used Python 3.12.16, Node 24.24.0 and npm 11.21.3. The frontend requires Node 22.18.0 or later. Docker is optional for the host demo. Stop at any failed command. Skip environment creation and installation on an already prepared machine.

```powershell
python -I -B -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install --only-binary=:all: -r requirements.txt -r requirements-rag.txt
& $py -B -m pip check
npm.cmd --prefix frontend ci --ignore-scripts --include=dev --include=optional --no-audit --no-fund
```

On Linux use `python3`, `.venv/bin/python` and `npm` in place of the Windows executables. In a new PowerShell terminal set `$py` again. No virtual environment activation or remote model key is required.

## Set up and inspect the assigned data

The ZIP is separate from Git. Use the original archive named `dataset.zip` in Downloads or set the path to its actual location. The verifier rejects a different snapshot. With verified raw files already present, skip the first line.

```powershell
& $py -B -m scripts.setup_dataset --archive "$HOME\Downloads\dataset.zip"
& $py -B -m scripts.setup_dataset
& $py -B -m analysis.compile_audit --check
```

## Build the cleaned tables

```powershell
& $py -B -m analysis.clean_dataset --write
& $py -B -m analysis.clean_dataset --check
```

The [dictionary](docs/DATA_DICTIONARY.md) defines the fields. A mismatch or partial output requires investigation. Keep local evidence intact.

## Verify the cricket metrics

```powershell
& $py -B -m analysis.check_metrics --check
& $py -B -m analysis.check_metrics --reference
```

## Verify plotting for EDA

```powershell
& $py -B -m analysis.check_plotting --check
```

## Reproduce the exploratory analysis

```powershell
& $py -B -m analysis.eda --check
```

This compares the reproduced analysis with the [ten figures and findings](reports/eda.md) and [manifest](reports/eda_manifest.json). Use `& $py -B -m analysis.eda --write` only to create missing outputs in a separate review copy.

## Build the local search index and check the app

Build the index on a fresh setup. On a prepared machine start with the retrieval check. Complete [prediction setup](#prediction-setup) before the test commands below. Run the full suite after the v1 snapshot and index exist. Check the summary for skipped tests.

```powershell
& $py -B -m scripts.check_retrieval --build
& $py -B -m scripts.check_retrieval --check
& $py -B -m scripts.check_overview_contract --check
& $py -B -m scripts.check_api
& $py -B -m pytest -q -p no:cacheprovider
npm.cmd --prefix frontend run typecheck
npm.cmd --prefix frontend test
$env:VITE_API_BASE_URL = 'http://127.0.0.1:8000'
npm.cmd --prefix frontend run build
```

In a complete Git checkout also run `& $py -B -m scripts.check_release` and review `git status -sb`. The Git check needs local history and cannot guarantee that every credential has been detected.

## Prediction setup

The deployed demo serves a trained snapshot. Local inference needs the exported model under `data/processed/forecast`. Only training requires scikit-learn. The source repository excludes both archives and the model. For a new training environment place the reviewed Cricsheet ZIP in `data/supplement/psl_json.zip` and follow the [model card](docs/MODEL_CARD.md). Run these from the root in PowerShell before running the full suite. Keep the previous successful environment for your live demonstration.

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install --only-binary=:all: -c requirements.txt -r requirements-ml.txt
& $py -B -m scripts.train_forecast --write
& $py -B -m scripts.train_forecast
& $py -B -m pytest tests/test_prematch.py tests/test_forecast.py -q -p no:cacheprovider
```

Check regenerated files before adopting them. Numeric libraries can differ between platforms. The raw archive stays unchanged. The API can still serve analytics without a valid model, and Prediction will return 503.

## Run the React overview

Use two terminals at the project root. [Variable names](.env.example) are documented in the [deployment guide](docs/DEPLOYMENT.md). The backend reads process settings. Use the defaults below for local retrieval. Vite embeds `VITE_API_BASE_URL` at build time. Never put secrets in frontend settings.

**Terminal 1 · FastAPI**

```powershell
$env:DATA_DIR = 'data/processed'
$env:FRONTEND_ORIGIN = 'http://127.0.0.1:5173'
$env:LLM_PROVIDER = ''
$env:LLM_MODEL = ''
.\.venv\Scripts\python.exe -B -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

**Terminal 2 · production assets on loopback**

```powershell
.\.venv\Scripts\python.exe -B -m scripts.check_container --port 8000
.\.venv\Scripts\python.exe -B -m http.server 5173 --bind 127.0.0.1 --directory frontend/dist
```

Open the [dashboard](http://127.0.0.1:5173/) and [interactive API documentation](http://127.0.0.1:8000/docs). For source changes, use `npm.cmd --prefix frontend run dev` instead of the static server. Stop each server with Ctrl+C.

## API examples

While the API runs, use a separate PowerShell terminal. [API reference](docs/API.md) lists the available filters and error conditions.

```powershell
$api = 'http://127.0.0.1:8000'
Invoke-RestMethod "$api/health"
$pair = @{first='Multan Sultans'; second='Quetta Gladiators'} | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri "$api/api/v1/predict" -ContentType 'application/json' -Body $pair
$r = Invoke-RestMethod "$api/api/v1/overview?source=T01&year=2023&team=Multan%20Sultans&venue=Rawalpindi"
$r.team_run_rate | Format-List
$body = @{ question = 'What is batting strike rate?' } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri "$api/api/v1/assistant" -ContentType 'application/json' -Body $body
```

Expect health `ok` with version `v1`, a run-rate numerator of 711 and denominator of 355, and a [Definitions](docs/METRICS.md#definitions) citation. A valid empty query retains a null measure. A season parameter returns 422. A missing snapshot returns 503.

## Test the API with Docker

With Docker Desktop running a Linux engine and the processed v1 folder ready, run `.\.venv\Scripts\python.exe -B -m scripts.check_container --docker`. This builds the linux/amd64 API, checks real HTTP requests and stops its test container. The [offline procedure](docs/DEPLOYMENT.md) keeps a local API running for the UI.

## Evaluation and remaining gaps

| Check | Observed result |
| --- | --- |
| [Final review](reports/testing.md#final-review) | 283 Python tests, 9 subtests, 31 client tests, 354 forecast comparisons and all seven local views passed. |
| Windows after [PR 12](https://github.com/Fatima-PU/CricketIQ/pull/12) | 218 Python tests and 9 subtests passed. 21 frontend tests, type checking, contract and build passed. One Starlette warning and two lucide-react build warnings remained. |
| Fresh Linux reproduction | Same test counts. The API, browser, data checks and ten EDA figures were verified separately from Windows Docker. |
| [PSL archive](docs/PSL.md) on Linux and Windows | Each host passed 277 Python tests, 9 subtests and 30 frontend tests. The [Windows checks](reports/testing.md#step-19--windows-verification) also covered Docker and local Qwen. Rebuild the index after updating. |
| [Retrieval review](docs/RAG.md) | 28/28 expected passages ranked first and 28/28 appeared in the top three. All 11 limit cases passed. Development prompts were used for tuning. |
| [Prediction](docs/FEATURES.md) | 354 decisions. On 76 later matches, forest accuracy was 50.0% and majority accuracy was 57.9%. [Model card](docs/MODEL_CARD.md). |
| [Chat extension](reports/assistant.md) on Linux | 261 Python tests, 9 subtests and 28 client tests passed. Five screen widths and five local Qwen selections checked. The Windows host passed the same test counts. Docker passed API probes. The Windows preview showed three local model extracts. |
| New Linux review after PR 13 | 226 Python tests and 9 subtests passed. 25 client tests, contract, type checking, build and seven local screens passed. |
| [Windows prediction checks](reports/testing.md#windows-prediction-verification) | 354 training and export comparisons, 226 Python tests, 9 subtests and 25 client tests passed. The local Docker API passed prediction reversal, holdout size, health, statistics and citation checks. |
| [Release](docs/DEPLOYMENT.md) | [PR #19](https://github.com/Fatima-PU/CricketIQ/pull/19) merged at [af70339](https://github.com/Fatima-PU/CricketIQ/commit/af703397f4dca053f92018ba9cdb7b21690fdf50). [Railway](docs/PUBLIC.md) served the welcome page, filtered analytics, forecast and cited answers. |

See the [integration report](reports/testing.md), [assistant evaluation](reports/assistant.md), [decisions](docs/DECISIONS.md) and [viva exercises](docs/VIVA.md). Historical test counts in earlier reports refer to their respective development stages.
