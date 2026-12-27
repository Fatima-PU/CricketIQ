# CricketIQ task board

**Step 01 · VERIFIED · 27 December 2026**

The foundation is ready for the student's first commit review. No staging, commit or push was performed during this review. Step 02 has not started.

| Step | Work | Suggested branch | State | Evidence |
| --- | --- | --- | --- | --- |
| 00 | [Environment check](../steps/00-preflight.md) | Read only | VERIFIED | Windows toolchain confirmed |
| 01 | [Project foundation](../steps/01-foundation.md) | main | VERIFIED | Two tests passed, 12 exclusions and 39 included paths checked |
| 02 | [Dataset audit](../steps/02-audit.md) | feature/data-audit | Planned | — |
| 03 | [Cleaning and data dictionary](../steps/03-clean.md) | feature/cleaning | Planned | — |
| 04 | [Shared cricket metrics](../steps/04-metrics.md) | feature/metrics | Planned | — |
| 05 | [Exploratory analysis](../steps/05-eda.md) | feature/eda | Planned | — |
| 06 | [FastAPI analytics](../steps/06-api.md) | feature/analytics-api | Planned | — |
| 07 | [React overview](../steps/07-overview.md) | feature/overview | Planned | — |
| 08 | [Teams, players and matches](../steps/08-explorer.md) | feature/explorer | Planned | — |
| 09 | [Pre-match features](../steps/09-features.md) | feature/prematch-features | Planned | — |
| 10 | [Baseline and Random Forest](../steps/10-model.md) | feature/model | Planned | — |
| 11 | [Prediction page](../steps/11-prediction.md) | feature/prediction | Planned | — |
| 12 | [Document retrieval](../steps/12-retrieval.md) | feature/retrieval | Planned | — |
| 13 | [Cited assistant](../steps/13-assistant.md) | feature/assistant | Planned | — |
| 14 | [Integration tests and Docker](../steps/14-qa-docker.md) | feature/testing-docker | Planned | — |
| 15 | [Release and deployment](../steps/15-release.md) | feature/release | Planned | — |
| 16 | [Report and individual evaluation](../steps/16-report.md) | feature/report | Planned | — |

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

## Handover

Review the [first-commit file list](../START_HERE.md) before staging. The dataset source, coverage, time order and available fields remain unverified. Keep Steps 09–11 dependent on credible match records. Step 04 will record a reference calculation for later API, dashboard and assistant checks.
