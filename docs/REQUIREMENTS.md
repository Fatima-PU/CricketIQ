# Scope and evidence | CricketIQ

The student's course brief controls the project. The evidence locations below are a proposed organization. A planned item is not a result. Document justified changes in DECISIONS.md.

| ID | What the submission must demonstrate | Steps | Evidence to collect |
| --- | --- | --- | --- |
| R1 | Real Kaggle data, verified structure, seasons, matches, players, teams, name variants, missingness, duplicates, types, invalid rows and cleaning decisions | 02–03 | Source record, reproducible scripts, dictionary, audit, before/after counts and tests |
| R2 | Python, Pandas, NumPy and descriptive EDA answering cricket questions with 8–10 meaningful Matplotlib/Seaborn visuals and plain-language findings | 04–05 | Metric definitions, runnable scripts or notebooks, figures, sample counts and limitations |
| R3 | Live React + Recharts overview, KPI cards, team comparisons, season trends, batting and bowling leaderboards, profiles, head-to-head cards and filterable match explorer | 06–08 | FastAPI routes, search and sorting, test results, browser evidence and screenshots |
| R4 | Baseline and Random Forest Classifier using pre-match inputs only, chronological evaluation, accuracy, precision, recall, F1, confusion matrix and error analysis | 09–10 | Feature availability table, leakage tests, model evaluation outputs and model card |
| R5 | Prediction page for two teams with probability estimates, feature importance, context and visible reliability limits | 11 | Validated endpoint, UI and train/serve parity tests |
| R6 | Focused RAG assistant covering PSL rules, tournament summaries, player/team information and dataset docs, citing evidence. Exact statistics must use a structured analytics endpoint | 12–13 | LangChain, embeddings, FAISS, cited answers, query routing tests and UI. LangGraph optional |
| R7 | Backend integration, automated and manual tests, Docker packaging and deployment where current free-tier limits permit | 06–15 | API tests, live workflows, container commands, deployment URL or documented constraint |
| R8 | One public or instructor-approved GitHub repository, stable main, meaningful feature branches and commits, issues or task board, PRs where helpful, .gitignore and .env.example | All | Actual Git history, reviewed changes and a maintained board |
| R9 | README with setup, problem, data link, architecture, features, API examples, screenshots, evaluation and hosting status. Concise report, source and individual demonstration | All, 16 | Reproduction test, final coverage review and viva practice |

## Interpretation
- Select charts and metrics after inspecting the data. Consider toss decisions, innings, run rates, wickets, team and venue trends, runs, batting average, strike rate, bowling economy, distributions and consistency where supported.
- A missing required capability remains a gap to resolve. Describe the missing evidence and check an instructor-approved supplement before changing scope. Retain the course dataset and distinguish sources.
- Interface values come from live API responses. Cached calculations may be used if the filters, data version and units match. No invented totals, charts or evaluation scores.
- Each student must be able to explain and change the submitted work. Practice modifying one filter, one metric test and one model feature safely.
