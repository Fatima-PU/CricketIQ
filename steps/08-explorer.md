# 08 · Teams, players aur matches

Ab users same season mein teams compare karenge aur player ki performance ko sample size ke saath dekhenge.

**Aap ka kaam** — Do teams compare karein, do players select karein, phir season aur venue laga kar match search karein. Filters reset bhi karein.

## Task instructions

```text
CricketIQ | 08 | Teams, players aur matches
Read AGENTS.md, docs/REQUIREMENTS.md, docs/STATUS.md and docs/DECISIONS.md first. Work on step 08 only. Check existing work and prerequisites. Preserve unrelated changes.

Complete the supported analytics pages. Implement team comparison and seasonal trends, separate batting and bowling rankings with definitions and eligibility thresholds, searchable player profiles with distributions, and two-player head-to-head cards with equal filters and sample sizes. Distinguish side-by-side comparisons from direct batter-vs-bowler encounters. Require actual matchup rows for direct encounters. Include team head-to-head results if supported.
Add a match explorer with season, team and venue filters as available, stable sort, search, pagination, reset and match details. Keep navigation and filters predictable on mobile and desktop. Use shared live APIs and typed responses. If a required API is missing, extend its validated contract, update docs and both sets of tests in this step.
Test edge cases such as ambiguous names, unsupported breakdowns, one player twice and conflicting filters. Verify at least one working team, player and match path with real data or mark the exact blocked path. Record manual evidence and screenshots from real screens when available.

Run focused checks. Update relevant docs and docs/STATUS.md with actual evidence, gaps and the next action. Explain in simple Roman Urdu. Give one manual check, one viva question and a suggested commit message. Stop here. Do not commit, push or publish.
```

**Check** — Comparison mein dono sides ka scope same ho. Search, sorting, paging aur empty filters ka test ho. Missing data ko 0 na dikhaya jaye.

**Viva** — Ek batter ke 2 innings aur doosre ke 40 hon to comparison mein kya batana chahiye?
