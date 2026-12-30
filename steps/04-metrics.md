# 04 · Aik formula, har jagah

Python ka aik hi function rate calculate karega. Chart, API aur chatbot ko usi calculation ka result milega.

**Aap ka kaam** — Practice data se khud calculate karein. 30 runs off 20 out aur 10 off 10 not out. Combined strike rate 133.33 hai aur batting average 40 hai.

## Task instructions

```text
CricketIQ | 04 | Aik formula, har jagah
Read AGENTS.md, docs/REQUIREMENTS.md, docs/STATUS.md and docs/DECISIONS.md first. Work on step 04 only. Check existing work and prerequisites. Preserve unrelated changes.

Review docs/METRICS.md, the dictionary and audit. Implement shared pure Python metric and filter functions only for supported fields. Choose canonical IDs and explicit season, team, venue, player and opponent filter semantics. Specify whether a team filter includes the whole fixture or only that team's contributions in each view. Keep selections comparable.
For each metric document stable ID, definition, source grain, scope, unit, aggregation, exclusions, sample threshold, missing reason and rounding. Cover the required overview, comparisons, leaderboards and distributions where feasible. Aggregate numerator and denominator separately. Separate player runs from team totals and bowler wickets from wickets lost. Never derive complete totals from truncated tables.
Write hand-verifiable tests including the two-innings example, undefined denominators, filters, aliases, repeated rows and standard cricket overs conversion if relevant. Reconcile at least one real result from raw source to cleaned aggregate. Create a reusable reference query and record its exact filters, data version and expected value for later cross-layer checks. Update docs/METRICS.md with supported and blocked items.

Run focused checks. Update relevant docs and docs/STATUS.md with actual evidence, gaps and the next action. Explain in simple Roman Urdu. Give one manual check, one viva question and a suggested commit message. Stop here. Do not commit, push or publish.
```

**Check** — Tests mein total runs / total balls ka formula, zero denominator, incomplete coverage, match double counting aur overs notation verify hon. Sirf supported metrics publish karein.

**Viva** — Do innings ke strike rates ka seedha average 125 hai. Dono innings ka combined strike rate 133.33 kyun hai?
