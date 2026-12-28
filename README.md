# CricketIQ | PSL Cricket Performance & Match Intelligence

**Introduction to Data Science · Individual semester project**

Instructor — Dr. Muhammad Nadeem Majeed

CricketIQ aims to help fans compare Pakistan Super League teams and players, interpret a pre-match forecast and find evidence for season-specific rules. The overview and four explorer pages read statistics from the local Python API. The assistant combines local citations with verified statistics from that API.

**Current scope.** The [consolidated dataset audit](reports/data_audit.md) explains what the twelve assigned files support. The records cover selected innings, rankings, team spans and cumulative steps. Complete seasons and general winner probabilities remain unsupported. See the [task board](docs/STATUS.md) for progress on the application and prediction scope.

## Release status

The [release review](docs/DEPLOYMENT.md) covers the offline demo, Git history screen, hosting limits and rollback. The dashboard runs locally. Public deployment is blocked by loopback-only origins and the missing hosted v1 bootstrap. No live URL has been verified.

## Test the API with Docker

Use a local Docker engine in Linux container mode with amd64 support. Start from the repository root with the [v1 tables](#build-the-cleaned-tables) already checked. The first build downloads a base image and pinned wheels. To build, start, check the container health and verify real responses in one run, use the project virtual environment.

```powershell
.\.venv\Scripts\python.exe -B -m scripts.check_container --docker
```

The checker uses an ephemeral host port, binds the v1 folder read-only, stops its own container and leaves the built image in the local cache. To keep the API running for the dashboard, stop any process using host port 8000, then run these commands instead.

```powershell
$v1 = (Resolve-Path .\data\processed\v1).Path
docker build --platform linux/amd64 -t cricketiq-api:step14 .
docker run --rm --platform linux/amd64 --read-only --tmpfs /tmp:rw,nosuid,size=64m -p 127.0.0.1:8000:8000 --mount "type=bind,src=$v1,dst=/app/data/processed/v1,readonly" cricketiq-api:step14
```

In a second terminal run `.\.venv\Scripts\python.exe -B -m scripts.check_container --port 8000`, then `npm.cmd --prefix frontend run dev`. Open [the dashboard](http://127.0.0.1:5173/). Use Ctrl+C in each terminal when finished.

The API listens on 0.0.0.0 inside the container. The host browser uses http://127.0.0.1:8000 and the allowed UI origins are loopback port 5173. The image uses DATA_DIR=/app/data/processed and appends v1. Missing or invalid tables produce HTTP 503. Check Docker Desktop folder sharing and read permissions for UID 10001. Restart after changing the snapshot.

The build context excludes raw and processed data, local settings, credentials, frontend assets and the host index. The image builds and verifies its own tiny index in /app/knowledge/index from the reviewed v1 notes. No prediction artifact, provider key or hosted generation is used. The optional local extract provider is a host-only setup. Container loopback refers to the container itself. See [the testing report](reports/testing.md) for the actual checks, lock and remaining gaps.

## Check an existing Windows setup

Open PowerShell in the folder containing `AGENTS.md` and `requirements.txt`. If the project already has a working `.venv`, use these commands directly.

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -v
```

The original Windows foundation check reported no broken requirements and two passing [smoke tests](tests/test_smoke.py). The Step 02.6 Windows run passed 48 tests and four subtests, including the two smoke tests. The regression suite uses isolated examples. Run the separate archive check below to verify the actual dataset and reports.

## Set up a fresh checkout

The reference system used Windows x64, Git 2.53.0, Python 3.14.11 from Conda and pip 26.3 in the project environment. Run this block **only in a checkout without an existing environment**. Check the first command selects the intended interpreter.

```powershell
python --version
python -I -B -m venv .venv
.\.venv\Scripts\python.exe -m pip --isolated --require-virtualenv install --only-binary=:all: -r requirements.txt
```

Then run the two checks above. Using the executable directly avoids activation scripts and PowerShell policy changes.

[requirements.txt](requirements.txt) pins the analysis packages, test tools and local API dependencies verified in the project environment. The [Linux clean setup](reports/testing.md) used the development and retrieval requirements together. Transitive development dependencies may vary.

## Set up and inspect the assigned data

Use [Muhammad Khalid's Pakistan Super League Datasets](https://www.kaggle.com/datasets/muhammadkhalid/pakistan-super-league-datasets). Keep the original ZIP outside Git. The [source record](docs/DATA_SOURCE.md) identifies the exact edition by archive hash. The [manifest](docs/dataset_manifest.json) lists each file hash and the meaning of one row.

For a fresh checkout, provide the path to the original download once. The script creates missing files and preserves identical files. A different archive or a conflicting file stops extraction.

```powershell
.\.venv\Scripts\python.exe -m scripts.setup_dataset --archive "$HOME\Downloads\dataset.zip"
```

For an existing checkout, run these commands from the project root. No archive is needed when all extracted files are present.

```powershell
.\.venv\Scripts\python.exe -m scripts.setup_dataset
.\.venv\Scripts\python.exe -B -m analysis.compile_audit --check
.\.venv\Scripts\python.exe -m pytest -q
```

The [consolidation script](analysis/compile_audit.py) reruns the schema, quality, relationship and feasibility checks against the original CSVs. It compares four report pairs, checks the consistency of the counts, then verifies the consolidated Markdown. Its `--write` option only creates the final report if missing. A changed supporting file stops the check. Run the [audit tests](tests/test_dataset_audit.py) with the rest of the suite.

For a focused check, `python -m analysis.inspect_dataset --check` verifies the [schema report](reports/dataset_schema.md) and [JSON inventory](reports/schema_inventory.json). The four individual modules accept `--write` to create absent reports. Review any differences before proceeding.

## How to review the audit

Start with section 3 of the [audit](reports/data_audit.md). The five dated lists have 258 candidate keys. Of those, 219 appear in a team list, and 215 have provisional winner labels. These populations apply to the selected records only. Quetta wins remain inconsistent across two sources. No prediction model has been trained.

## Dataset attribution

Muhammad Khalid published [Pakistan Super League Datasets](https://www.kaggle.com/datasets/muhammadkhalid/pakistan-super-league-datasets) on Kaggle under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The dataset page credits [ESPNcricinfo](https://www.espncricinfo.com/).

CricketIQ reformats two example records per CSV in the schema reports and derives counts, comparisons and candidate links from the selected records. The original files remain unchanged and outside Git. See the [source record](docs/DATA_SOURCE.md) for details.

## Check data quality

The [quality report](reports/data_quality.md) summarizes blanks, whitespace, literal dashes, possible missing-value markers and exact duplicates. Its [JSON companion](reports/data_quality.json) covers all 133 column positions. The [profiler](analysis/audit_quality.py) reads text as supplied and verifies all file hashes before and after inspection.

From the project environment, run `python -m analysis.audit_quality` for a console summary. Use `--check` to reproduce and compare the reports or `--write` to create missing reports. Existing differences are preserved for review. A dash has no uniform interpretation across these files. No values were imputed and no rows were removed.

## Check relationships between tables

The [relationship report](reports/relationships.md) covers calendar dates, labels, candidate joins, cricket value checks and the win discrepancy. Its [JSON companion](reports/relationships.json) includes per-table, per-year and identity diagnostics. The [audit module](analysis/audit_relationships.py) compares the source tables in memory. It leaves each original record in its own file.

From the project environment, run `python -m analysis.audit_relationships` for a summary. Use `--check` to compare the generated reports or `--write` to create absent reports. A passing reproduction check can include a review warning. Quetta has 44 wins in the team summary and 43 at the last timeline step. The record lists cannot resolve that difference.

## Ask CricketIQ

Start the [local dashboard](#run-the-react-overview) with the [retrieval index](docs/RAG.md) built. Choose **Assistant**. Try “Multan Sultans run rate in Rawalpindi 2023 T01” or “Explain strike rate and show Babar Azam's strike rate”. Open the source or calculation below the reply. See [verification and limits](reports/assistant.md). Document responses default to retrieved passages. Official edition rules and forecasting remain unavailable.

## Search the assigned PSL records

The [local evidence search](docs/RAG.md) covers selected player and team comparisons, metric definitions and limits of the dataset. It requires the optional retrieval packages. No official rules, verified season summaries or chat answers are included.

## Check dashboard and prediction feasibility

**Step 09 is blocked.** The [pre-toss data review](docs/FEATURES.md) explains why 215 provisional winners cannot establish all-match coverage and lists the evidence needed to resume prediction.

The [feasibility report](reports/feasibility.md) maps proposed KPIs, ten EDA questions, filter limits and assistant routes to the assigned files. The [JSON companion](reports/feasibility.json) provides the counts and checked headers. Use `python -m analysis.audit_feasibility --check` to reproduce both, or `--write` to create missing reports. Existing differences require review.

The two team lists contain 300 innings. Of 219 candidate fixtures, 215 have a provisional winner and four are tied. The records omit the middle of the score distribution. The proposed 167 earlier and 48 later cases illustrate a possible classroom split. These counts establish neither accuracy nor a general PSL forecast.

## Build the cleaned tables

Run the following from the project root after the raw setup. The existing environment already contains the required dependencies.

```powershell
.\.venv\Scripts\python.exe -B -m analysis.clean_dataset --write
.\.venv\Scripts\python.exe -B -m analysis.clean_dataset --check
```

The first command builds twelve local CSVs plus a dash evidence file and a manifest in `data/processed/v1/`. A repeated write accepts identical outputs. A changed or incomplete directory stops the run for review. The second command reproduces the results in memory, checks hashes, restores types and verifies [the report](reports/cleaning.md).

The [dictionary](docs/DATA_DICTIONARY.md) maps each field and explains the derived columns. In Python, use `from analysis.clean_dataset import load_table` and `load_table("B01")` for a typed copy of one list. A null cell with a possible zero flag remains null. Keep the overlapping rankings separate. No records were removed.

## Verify the cricket metrics

After checking the cleaned tables, run these commands from the same project root.

```powershell
.\.venv\Scripts\python.exe -B -m analysis.check_metrics --check
.\.venv\Scripts\python.exe -B -m analysis.check_metrics --reference
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider
```

The [shared queries](backend/analytics.py) apply the [filters](backend/filters.py) and [metric definitions](docs/METRICS.md) to typed v1 tables. The reference uses three Multan Sultans innings in the 2023 Rawalpindi high-score list. The original rows yield 711 runs from 355 legal balls, or 12.02 runs per over. Keep this selection visible whenever reproducing the result.

## Verify plotting for EDA

Use the existing project environment with the versions in [requirements.txt](requirements.txt) and the verified v1 tables. Run from the project root.

```powershell
.\.venv\Scripts\python.exe -B -m analysis.check_plotting --check
.\.venv\Scripts\python.exe -B -m analysis.check_plotting --preview
```

The [plotting check](analysis/check_plotting.py) compares the three selected innings with the [reference calculation](docs/METRICS.md#reproduce-one-result). The first command renders and decodes a PNG in memory. The second saves `reports/generated/eda_preview.png` locally. A different existing image is preserved. Review it before regenerating the preview on another system. This diagnostic chart is separate from the analytical figures.

## Reproduce the exploratory analysis

Read [ten questions about the PSL records](reports/eda.md). The charts compare provisional fixture coverage, team decisions, batting, team scores, wickets and bowling. The only input is the assigned dataset. Build v1 first, then use the project interpreter.

```powershell
.\.venv\Scripts\python.exe -B -m analysis.clean_dataset --check
.\.venv\Scripts\python.exe -B -m analysis.eda --write
.\.venv\Scripts\python.exe -B -m analysis.eda --check
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider
```

The [analysis](analysis/eda.py) uses the shared queries and verifies the reference selection. The write command creates only missing outputs. It preserves different files. The check command rebuilds in memory and checks the numbers, analysis code, report and saved PNG hashes against [the manifest](reports/eda_manifest.json). It also checks regenerated PNG bytes when the renderer matches. Investigate any differences before replacing reviewed work.

The ten figures belong in `reports/figures/`. The separate plotting preview stays local. Review the [tests](tests/test_eda.py) and [analysis decisions](docs/DECISIONS.md) alongside the report.

## Run the local analytics API

The local service provides an assistant POST and 11 GET routes for readiness, filters, overview, team spans, head-to-head scores, leaderboards, player search and profiles, player comparison, provisional fixtures and statistics. Use the [local API guide](docs/API.md) to reproduce the Multan Sultans query, compare calendar years and interpret empty selections. Run from the project root after building v1.

```powershell
.\.venv\Scripts\python.exe -B -m scripts.check_api
.\.venv\Scripts\python.exe -B -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open [interactive documentation](http://127.0.0.1:8000/docs) while the server is running. Stop it with Ctrl+C. The [OpenAPI schema](http://127.0.0.1:8000/openapi.json) is the contract for the React client.

For a first check, open [this team pairing](http://127.0.0.1:8000/api/v1/teams/compare?team=Multan&opponent=Quetta&year=2023&venue=Rawalpindi). One provisional fixture has both innings listed. The [route guide](docs/API.md#explore-the-lists) includes the expected scores, supported metrics and pagination rules. A missing reply stays unknown. No route accepts SQL or custom formulas.

## Run the React overview

Use the verified local v1 tables and Node 24. Open two PowerShell terminals at the repository root. Keep both running during browser review.

**Terminal 1** starts the API.

```powershell
.\.venv\Scripts\python.exe -B -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

**Terminal 2** starts the dashboard. On a fresh checkout, install the locked dependencies once with `npm.cmd ci --ignore-scripts` inside `frontend`. Skip installation when the local setup already installed them.

```powershell
Set-Location .\frontend
npm.cmd run dev
```

Open [the dashboard](http://127.0.0.1:5173/). The API defaults to `http://127.0.0.1:8000`. To change it, set `VITE_API_BASE_URL` in `frontend/.env.local` to the public base URL without `/api/v1` and restart Vite. Keep secrets out of the frontend. Both loopback origins on port 5173 are allowed by default. If overriding `FRONTEND_ORIGIN` in the backend process, include `http://127.0.0.1:5173`.

**Repeatable checks** run from the project root. The contract check compares the tracked TypeScript types against the FastAPI schema for the assistant POST and all ten analytics GET routes, including profile path parameters. Use `--write` only after reviewing an intentional contract change.

```powershell
.\.venv\Scripts\python.exe -B -m scripts.check_overview_contract --check
npm.cmd --prefix frontend run typecheck
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run build
```

See [the browser exercise](START_HERE.md#check-the-overview-screen). The dashboard covers selected records. Fixture identities are provisional and calendar years may be incomplete.

## Explore teams, rankings, players and matches

Use the same two terminals as the overview. Restart an older API process before testing. The new responses require API 1.2.0 and all twelve verified v1 tables. The dependency lock is unchanged.

| Page | What to try | Scope |
| --- | --- | --- |
| Teams | Select a pair, venue and year. Swap sides, switch the chart to a table or open the selected matches. | Cards count each candidate once. The trend keeps all calendar years. Team records cover independent T03 spans. |
| Rankings | Switch between batting and bowling, select a metric and open a ranked row. | The API applies thresholds before search and paging. Economy ranks lower values first. |
| Players | Search a list, open a profile and choose **Compare players**. | Compare two distinct rows in the same list. Check the full label, span and sample size. No delivery records support direct encounters. |
| Matches | Search a team, venue or ISO date, sort by date and expand an entry. | T01 and T02 can contribute one or both scores to a provisional fixture. |

Follow the [explorer exercise](START_HERE.md#check-the-explorer-screens) to reproduce the reference cases. The client has no verified season, toss or delivery filters.

## Repository layout

| Location | Role |
| --- | --- |
| `backend/` and `tests/` | Shared statistics, FastAPI routes, data checks and tests |
| `scripts/` | Local archive extraction, file verification, API and contract checks |
| `frontend/` | React overview, explorer screens, generated types, API client and tests |
| `analysis/` | CSV inspection, cleaning, reconciliation and exploratory analysis |
| `data/raw/` and `data/processed/` | Local inputs and derived tables. Only the placeholders belong in Git. |
| `reports/` | Reviewed outputs. Temporary figures under `reports/generated/` stay local. |
| `docs/` and `steps/` | Project records and student task cards |
| `.env.example` | Host settings and optional local provider names |

## Planned design

- The dashboard uses the [FastAPI contract](docs/API.md) for the analytics screens and assistant.
- Prediction is blocked under the [assigned-data restriction](docs/FEATURES.md). The selected records do not support reliable pre-toss evaluation.
- LangChain and FAISS retrieve local evidence. Use the analytics API for supported exact statistics and explain gaps in season coverage.

## Project records

See the [student guide](START_HERE.md), [requirements](docs/REQUIREMENTS.md), [decisions](docs/DECISIONS.md), [source record](docs/DATA_SOURCE.md) and [metric definitions](docs/METRICS.md). The audit is consolidated. Only the assigned dataset is permitted.
