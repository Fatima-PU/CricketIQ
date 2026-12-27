# CricketIQ student guide

The first commit is complete. Use this guide to continue in the same checkout. The [README](README.md) contains the environment and test commands. The [task board](docs/STATUS.md) is the record of completed work.

## Open the right workspace

Select the local CricketIQ folder containing `AGENTS.md`, `requirements.txt` and `docs/` in Codex. For a new chat, ask Codex to read [the project instructions](AGENTS.md) and follow [RESUME](steps/RESUME.md) in read-only mode. Local files and tools can differ from those in a cloud workspace.

## Inspect the local dataset

Run these checks from the repository root. The audit was developed on `feature/data-audit`. Once merged, the same commands work on `main`. Use the [README checks](README.md) with the existing virtual environment. Keep the setup and inspection modules inside the project. Check `git status -sb -uall` and keep the raw CSVs out of version control.

For a manual check, open [the schema report](reports/dataset_schema.md) and find B01. Compare its first record with `Highest individual score.csv`. Confirm that `145*` retains the star. Then check L01 and compare the empty first CSV header with the label assigned by pandas.

For the quality check, open [the data quality report](reports/data_quality.md). In the high-score list B01, count the standalone dashes in `Mins`. There are 54 in 100 records. Compare the third data record in B01 with the sixteenth in B04, excluding headers. Both show RR Rossouw scoring 121 at Rawalpindi on 10 March 2023. This single performance qualifies for both rankings. Leave both records in place.

For Step 02.4, open the [relationship report](reports/relationships.md). Find CA Ingram in B01 and B04 at Sharjah on 24 February 2019. Compare the opponent, runs, balls, fours and sixes. Explain the difference between `127*` and `127` before deciding whether these appear to describe the same innings. Keep both records unchanged.

For Step 02.5, open the [feasibility report](reports/feasibility.md). Check the split by adding 167 and 48, then add the four unresolved ties. This should recover 219 candidate fixtures. The two lists contain 300 innings because some fixtures contribute two rows.

**Viva practice.** Why could a 180 versus 175 match be absent from both team lists even when the winner is clear?

## Check the final dataset audit

Run `python -m analysis.compile_audit --check` in the project environment. In section 3 of the [combined audit](reports/data_audit.md), find the 2018 row. The five dated lists have 33 candidate keys. Remove four player-only keys to get 29 team-list keys, then exclude two ties to get 27 provisional labels. No source rows are deleted by this calculation.

**Viva practice.** Why would a count of 258 candidate fixtures overstate the number of examples with a provisional winner?

## Verify the audit change

Use `git status -sb -uall` to review the branch and changed files. In the original Step 02 review, five documents changed and 26 files were added. Before committing, inspect `git --no-pager diff --cached --stat` and run `git diff --cached --check`. The command `git ls-files --cached --ignored --exclude-standard` should list nothing. Under `data/raw/` only `.gitkeep` belongs in Git.

In the pull request, compare `feature/data-audit` against `main`. Review the scope of the examples, the two different Quetta win counts and the limitation on prediction. The pull request and Git history provide the record of publication and merge.

## Later coursework

Use one public or instructor-approved GitHub repository. Keep `main` stable and branch from the updated main branch for each task. Follow the [requirements](docs/REQUIREMENTS.md) and use the branch suggestions on the task board. Record commands, actual results and limitations. Review changes through a pull request where useful.

Select one task card at a time. Use [REVIEW](steps/REVIEW.md) for a read-only review, [FIX](steps/FIX.md) to isolate an error and [VIVA](steps/VIVA.md) to practice explaining a change. Never paste credentials or personal paths into a report.

## Data prerequisite

The [source record](docs/DATA_SOURCE.md) documents the assigned archive. Use only that dataset. Keep all raw files local. Document unsupported metrics explicitly.
