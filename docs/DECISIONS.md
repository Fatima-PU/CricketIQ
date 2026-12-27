# CricketIQ decisions

## 2026-12-27 · Step 01 · Python environment and repository

The foundation supports the analytical, testing, version control and documentation requirements in [R2 and R7–R9](REQUIREMENTS.md). Their later deliverables remain open.

| Decision | Rationale | Evidence and consequence |
| --- | --- | --- |
| Use a project-local `.venv` created with the existing 64-bit Python 3.14.11 interpreter from Conda. | This isolates the coursework from packages in the base environment. Calling the executable directly avoids activation scripts. | The Windows environment test verified the interpreter prefix, local backend and package locations. Keep the reference commands in the [README](../README.md). |
| Pin the three direct dependencies in [requirements.txt](../requirements.txt). | These packages are sufficient for the current tests. A complete lock file would also constrain indirect dependencies. | All three pins matched the working installation. Windows wheels installed successfully and `pip check` passed. Review any version changes with the same smoke tests. A clean reinstall remains untested. |
| Track directory placeholders and a blank settings template. | A fresh checkout retains the expected layout without local data, generated artifacts or credentials. | All four placeholders and `.env.example` were visible. All 12 exclusion probes passed. Check both inclusion and exclusion when changing `.gitignore`. |
| Keep repository trust settings local to the machine. | A difference in Windows account ownership blocked the original Git checks. | The student used a repository-specific trust exception. The project requires no global trust exception or shared machine-specific path. |

## Proposed design choices

These proposals remain subject to evidence from later steps.

| Area | Proposed approach | Revisit when |
| --- | --- | --- |
| Structure | One repository with Python in `backend/`, a future React client in `frontend/`, scripts in `analysis/` and reviewed outputs in `reports/`. | The layout creates duplicated logic or a deployment constraint. |
| Dashboard | React, TypeScript, Vite and Recharts with a shared API contract. | The frontend compatibility check identifies a conflict. |
| Data | Preserve raw files and produce versioned derived tables separately. | Source format, size, licensing and join keys are known. |
| Prediction | Estimate a decided match before the toss, using a result-independent team order and prior history. | Evidence establishes the match grain, chronological order and available inputs. |
| Assistant | Start with simple routing between retrieval and analytics. Consider LangGraph for more complex branching. | Tests show that routing or evidence checks require additional orchestration. |

The instructor's exact source link, licensing, coverage, labels, hosting limits and model costs remain open. Record future decisions with the date, evidence, alternatives, consequences and affected tests. Retain superseded decisions in the history.
