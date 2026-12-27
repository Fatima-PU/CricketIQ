# CricketIQ | Codex project instructions

Individual Introduction to Data Science coursework in the Data Science-Fama project. The student is building a PSL dashboard, a pre-match forecast and a grounded cricket assistant in small steps.

## How to start a task

Read this file and the current task board before editing. The student may paste a full prompt or name one step. If given a number such as Step 02, read the matching steps/02-*.md file and execute its “Codex prompt” section only. The surrounding text describes what the student will do and verify. Do not proceed automatically to other steps.

- For Step 00, REVIEW and RESUME, use read-only checks. Do not run setup, write files, change Git state or update the board. For VIVA ask one question at a time and wait for the student's answer.
- Distinguish the current execution environment from the student's laptop. Report tools, files and results for the environment actually inspected. If a local Kaggle download is absent in a remote task, explain what is missing there.
- For setup in an existing checkout, use the current Git repository and branch. Avoid nested repositories. Only initialize a new repository for Step 01 in an intended standalone folder. Do not switch branches or create worktrees unless asked.
- Before changing behavior, identify the requirement IDs, relevant files and a simple check. Continue when the requested step is clear. Use the repository as the record of progress across chats.

## Implementation and evidence
- Start from docs/REQUIREMENTS.md, docs/STATUS.md and docs/DECISIONS.md. Read the requested card in steps/ and the relevant existing code and tests. Work on exactly the step the student requests. Other cards describe future work. Read-only requests override write and reporting steps.
- Check the repository root, branch and existing work first. Preserve unrelated edits. No destructive Git, publishing, paying for services, changing system settings or sending private data elsewhere. Keep secrets out of code, logs, chat and the React bundle. No commits or pushes unless the student asks.
- Build small, explainable modules. Use English for repository documentation, variable names and code. Explain choices and errors to the student in simple Roman Urdu with English technical terms.
- Inspect raw data before defining fields. Preserve source files. Record grain (what one row means), coverage, units, exclusions and evidence. Do not invent stats, labels, sources, charts, deployments or successful checks. Tiny synthetic inputs belong only in clearly named tests.
- One Python analytics layer owns filters, entity IDs, denominators, units, missing values and metric definitions for EDA, FastAPI and the assistant's statistics tool. Use the FastAPI OpenAPI contract to keep React types and tests aligned. Always use real APIs in the app.
- Prediction time is before the toss by default. Use only prior information. No outcome-dependent team order, current/future results or aggregates made with future matches. Learn preprocessing on training data only. Use the same feature logic in training and serving.
- Route exact statistics to the validated analytics endpoint. Ground background answers in retrieved evidence. Cite the correct season and source. Ask for clarification or report insufficient coverage when appropriate.
- For an implementation step, run focused tests and affected regression checks. Fix failures in scope. Update docs/STATUS.md with evidence and the next action. Update relevant docs, README and decisions when behavior changes. Distinguish pass, fail, partial, blocked and unrun. Never mark all future steps complete.
- After implementation, finish with the change summary, commands and actual results, one manual check, one question for the viva, remaining gaps and a suggested commit message. Stop after this step.

## Code review

Review the diff and relevant tests. Prioritize real regressions, data leakage, accidental double counting, unverified citations, sensitive files, incompatible response formats and controls that fail to update results. Give file references, impact and a small reproduction check. Separate evidence from concerns. If no issue is found, say what remains untested.
