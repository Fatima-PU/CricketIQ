# CricketIQ student guide

Use this guide to review the initial file list and continue a task in Codex. The [README](README.md) contains the environment and test commands. The [task board](docs/STATUS.md) is the record of completed work.

## Open the right workspace

Select the local CricketIQ folder containing `AGENTS.md`, `requirements.txt` and `docs/` in Codex. For a new chat, ask Codex to read [the project instructions](AGENTS.md) and follow [RESUME](steps/RESUME.md) in read-only mode. Local files and tools can differ from those in a cloud workspace.

## First commit review

Step 01 was verified on 27 December 2026. The commands below are for the student's later use. The repository review did not run any staging commands.

### 1. Inspect the working tree

From the project root, run these read-only commands in PowerShell.

```powershell
git status -sb -uall
git ls-files --cached --ignored --exclude-standard
```

The reviewed state has 39 untracked files on `main`, no commits and an empty index. The second command should produce no output. Investigate any difference before staging. Keep the RAR, ZIP, environment, caches, personal settings, datasets and credentials outside the commit.

### 2. Stage only the reviewed paths when ready

The following commands change the index. Run them only when you choose to stage the initial files. If a path is missing or ignored, stop and inspect the path instead of forcing it into Git.

```powershell
git add -- .env.example .github/pull_request_template.md .gitignore AGENTS.md README.md START_HERE.md
git add -- backend/__init__.py requirements.txt tests/test_smoke.py
git add -- analysis/.gitkeep data/processed/.gitkeep data/raw/.gitkeep reports/.gitkeep
git add -- docs/DATA_SOURCE.md docs/DECISIONS.md docs/METRICS.md docs/REQUIREMENTS.md docs/STATUS.md
git add -- steps/00-preflight.md steps/01-foundation.md steps/02-audit.md steps/03-clean.md
git add -- steps/04-metrics.md steps/05-eda.md steps/06-api.md steps/07-overview.md
git add -- steps/08-explorer.md steps/09-features.md steps/10-model.md steps/11-prediction.md
git add -- steps/12-retrieval.md steps/13-assistant.md steps/14-qa-docker.md steps/15-release.md
git add -- steps/16-report.md steps/FIX.md steps/RESUME.md steps/REVIEW.md
git add -- steps/VIVA.md
```

### 3. Review what would enter the commit

```powershell
git diff --cached --stat
git diff --cached --name-only
git ls-files --cached --ignored --exclude-standard
git diff --cached
```

Expect 39 files. Check the four `.gitkeep` placeholders and the blank provider credentials in `.env.example`. The ignored-file query should remain empty. Keep the proposed commit local until you choose to publish it.

Suggested commit message

```text
chore: establish CricketIQ Python environment, smoke tests and project documentation
```

## Later coursework

Use one public or instructor-approved GitHub repository. Keep `main` stable and branch from the updated main branch for each task. Follow the [requirements](docs/REQUIREMENTS.md) and use the branch suggestions on the task board. Record commands, actual results and limitations. Review changes through a pull request where useful.

Select one task card at a time. Use [REVIEW](steps/REVIEW.md) for a read-only review, [FIX](steps/FIX.md) to isolate an error and [VIVA](steps/VIVA.md) to practice explaining a change. Never paste credentials or personal paths into a report.

## Data prerequisite

The [source record](docs/DATA_SOURCE.md) contains a candidate link. Confirm the instructor's source before the audit. Keep local files outside Git and document any missing match evidence. Seek instructor approval for any proposed supplement. Do not infer player or match records from summary tables.
