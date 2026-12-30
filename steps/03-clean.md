# 03 · Safai aur data dictionary

Raw files asli record hain. Cleaning ke baad har tabdeeli ka reason aur affected rows ka count hona chahiye.

**Aap ka kaam** — Audit ki uncertain mappings dekhein. Misal ke taur par sirf initials match hon to do players ko aik naam ke neeche merge na karein. Missing data ka plan confirm karein.

## Task instructions

```text
CricketIQ | 03 | Safai aur data dictionary
Read AGENTS.md, docs/REQUIREMENTS.md, docs/STATUS.md and docs/DECISIONS.md first. Work on step 03 only. Check existing work and prerequisites. Preserve unrelated changes.

Use reports/data_audit.md and inspected data only. Define a documented mapping from source columns to clean fields and keys. Build reproducible Python cleaning commands for supported tables. Preserve source files. Handle missingness, invalid records, units, date formats, team aliases and player identity using evidence. Keep ambiguous identities separate. Define duplicates at the correct grain. Flag exclusions with reasons and counts. Avoid combining overlapping cumulative and per-season tables. Validate join cardinality and prevent many-to-many inflation.
Generate data/processed/ outputs, docs/DATA_DICTIONARY.md and reports/cleaning.md. Record source-to-output counts, key uniqueness, unmatched records, coverage and limitations. Test idempotence, null handling, identity ambiguity, duplicate policy and at least one real cross-table reconciliation where possible. If any capability is blocked, keep it explicit while working on supported tables.

Run focused checks. Update relevant docs and docs/STATUS.md with actual evidence, gaps and the next action. Explain in simple Roman Urdu. Give one manual check, one viva question and a suggested commit message. Stop here. Do not commit, push or publish.
```

**Check** — Pipeline do dafa chala kar totals compare karein. Aik match ki detail join se pehle aur baad check karein. Raw files unchanged hon.

**Viva** — Har duplicate-looking row delete karna kyun ghalat ho sakta hai?
