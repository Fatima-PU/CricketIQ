# 02 · Kaggle files ki jaanch

Is step mein pata chalega ke aik row aik match hai, aik innings hai, aik ball hai ya poore career ka summary. Is farq se poori analysis badal sakti hai.

**Aap ka kaam** — Course document ka actual Kaggle link kholein. Download ki ZIP ko data/raw/ mein extract karein aur subfolders rehne dein. Source link aur version saath dein. Agar title wala link sirf candidate hai to yeh bata dein.

## Task instructions

```text
CricketIQ | 02 | Kaggle files ki jaanch
Read AGENTS.md, docs/REQUIREMENTS.md, docs/STATUS.md and docs/DECISIONS.md first. Work on step 02 only. Check existing work and prerequisites. Preserve unrelated changes.

Read docs/DATA_SOURCE.md. Inventory data/raw/ recursively, skipping placeholders. If Git-ignored datasets are absent from editor search, use a local Python script or read-only terminal listing in this workspace to check the directory without changing ignore rules. If no source files exist, state where to extract the Kaggle archive and stop without fabricating a report. Record any provided source URL, version, license evidence and local checksums. Flag unknown provenance.
Write and run a repeatable read-only Pandas/NumPy profiling script. Handle the observed formats and sheets. Flag unreadable files and parsing uncertainty explicitly. Capture relative paths, exact headers, shapes, types, missing counts and rates, duplicate candidates, example values, likely row grain, keys, cross-file joins, team/player alias candidates, date and season coverage, and units. Distinguish top-N or career summaries from complete records. Check for overlapping cumulative and season tables. No dropping, filling, cleaning, charts or modeling.
Produce reports/data_audit.md and a machine-readable schema inventory. Map each capability in docs/DATA_SOURCE.md to exact evidence. Report SUPPORTED, PARTIAL, MISSING or UNCERTAIN per capability. Give a separate feasibility decision for winner prediction, including result-independent team identities, chronological order, match labels and sample size. If data are insufficient, identify minimal extra fields and an instructor-approval question. Do not switch datasets. If a supplement has already been approved, record the approval and provenance, audit it separately, and test overlap and join keys before proposing any use. Test the profiler with small isolated fixtures and confirm source checksums did not change.

Run focused checks. Update relevant docs and docs/STATUS.md with actual evidence, gaps and the next action. Explain in simple Roman Urdu. Give one manual check, one viva question and a suggested commit message. Stop here. Do not commit, push or publish.
```

**Check** — Har table ka naam, exact columns, row count aur aik row ka matlab review karein. Kya dono teams, match order aur winner ko aik hi match se jor sakte hain? Audit report aglay phase se pehle parhein.

**Viva** — Sirf top scorers ki table se tamam matches ya team wins kyun nahi nikal sakte?
