# CricketIQ | PSL Cricket Performance & Match Intelligence

**Introduction to Data Science · Individual semester project**  
Instructor — Dr. Muhammad Nadeem Majeed

CricketIQ aims to help fans compare Pakistan Super League teams and players, interpret a pre-match forecast and find evidence for season-specific rules. The planned dashboard and assistant will use the same Python functions for statistics.

**Step 01 is verified.** The repository currently contains an importable Python package, two smoke tests and project documentation. The dataset audit, dashboard, prediction model and assistant are future work. See the [task board](docs/STATUS.md) for evidence and scope.

## Check an existing Windows setup

Open PowerShell in the folder containing `AGENTS.md` and `requirements.txt`. If the project already has a working `.venv`, use these commands directly.

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -v
```

The reference run reported no broken requirements and two passing tests. [The tests](tests/test_smoke.py) check that Python and the installed packages use this checkout's environment, that the local backend imports correctly, and that NumPy and pandas produce the expected sum and mean. They need no dataset, service or API key.

## Set up a fresh checkout

The reference system used Windows x64, Git 2.53.0, Python 3.14.11 from Conda and pip 26.3 in the project environment. Run this block **only in a checkout without an existing environment**. Check the first command selects the intended interpreter.

```powershell
python --version
python -I -B -m venv .venv
.\.venv\Scripts\python.exe -m pip --isolated --require-virtualenv install --only-binary=:all: -r requirements.txt
```

Then run the two checks above. Using the executable directly avoids activation scripts and PowerShell policy changes.

[requirements.txt](requirements.txt) pins pandas 3.1.2 for tables, NumPy 2.5.5 for numerical work and pytest 9.2.0 for tests. The pins match the working Windows installation. A clean reinstall from the file remains untested. Transitive dependencies may vary.

## Repository layout

| Location | Role |
| --- | --- |
| `backend/` and `tests/` | Python package and smoke tests |
| `analysis/` | Reserved for analytical scripts |
| `data/raw/` and `data/processed/` | Local inputs and derived tables. Only the placeholders belong in Git. |
| `reports/` | Reviewed outputs. Temporary figures under `reports/generated/` stay local. |
| `docs/` and `steps/` | Project records and student task cards |
| `.env.example` | Proposed configuration with blank provider credentials |

## Planned design

- Pandas and NumPy will prepare data for Matplotlib and Seaborn analysis. FastAPI will serve filtered results to React and Recharts.
- Scikit-learn will compare a Random Forest with a baseline on later matches. Forecast inputs must be known before the toss.
- LangChain and FAISS will retrieve cited background material. Exact player and season statistics will come from the analytics API.

## Project records

See the [student guide](START_HERE.md), [requirements](docs/REQUIREMENTS.md), [decisions](docs/DECISIONS.md), [source record](docs/DATA_SOURCE.md) and [candidate metrics](docs/METRICS.md). The course dataset and its coverage still require confirmation.
