# 05 · 10 cricket sawal aur charts

EDA mein har chart aik sawal ka jawab dega. Pehle distribution aur sample size dekhein, phir trend ka matlab samjhein.

**Aap ka kaam** — Har figure ke neeche apne alfaaz mein aik observation aur aik limitation likhein. Correlation ko cause kehne se bachein.

## Task instructions

```text
CricketIQ | 05 | 10 cricket sawal aur charts
Read AGENTS.md, docs/REQUIREMENTS.md, docs/STATUS.md and docs/DECISIONS.md first. Work on step 05 only. Check existing work and prerequisites. Preserve unrelated changes.

Use the shared analytics functions and observed coverage. Build a reproducible Matplotlib + Seaborn script or executable notebook with Pandas and NumPy descriptive statistics. Aim for ten distinct questions, covering only supported comparisons:
1. Season coverage and match counts. 2. Team win rates by season with denominators. 3. Toss choices by season. 4. Innings totals and spread. 5. Run-rate trends. 6. Wickets by venue or innings. 7. Batting volume versus strike rate with sample sizes. 8. Batting averages and qualification. 9. Bowling wickets versus economy. 10. Player consistency using repeated scores and IQR.
Choose appropriate charts. Substitute an evidence-backed question, such as a justified correlation heatmap, when a field is absent. Do not manufacture variations to reach a count. Report an unresolved shortfall if fewer than eight meaningful analyses are possible.
Save labeled figures in reports/figures/ and write reports/eda.md with question, method, number of observations, actual finding and caveat for each. Include anomaly checks, missing data bias and an independently verified calculation. Check clean reruns and agreement with the reference query. Avoid choosing prediction features from future holdout results.

Run focused checks. Update relevant docs and docs/STATUS.md with actual evidence, gaps and the next action. Explain in simple Roman Urdu. Give one manual check, one viva question and a suggested commit message. Stop here. Do not commit, push or publish.
```

**Check** — Clean rerun se 8–10 meaningful figures banain, ideally 10. Har chart ke saath denominator, units, filters aur finding ho. Aik figure ka data manually verify karein.

**Viva** — Kya sirf sab se zyada career runs banane wala player sab se consistent bhi hota hai?
