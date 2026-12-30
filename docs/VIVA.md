# CricketIQ | Individual demonstration

[Open CricketIQ](https://cricketiq-production-435498a7.up.railway.app/?v=19#welcome) and select Explore Dashboard. Use the [setup](../README.md#set-up-a-fresh-checkout) and [two terminals](../README.md#run-the-react-overview) before the demonstration. Keep the [coverage review](../reports/coverage.md) open. Each team member should rehearse each change independently and explain the expected result before running it.

## Four-minute walkthrough

1. **0:00–0:45 · Data.** Open the [score distribution](../reports/figures/04_team_totals.png). Explain the gap from 165 to 189. Show why 300 listed innings cannot be counted as 300 matches.
2. **0:45–1:45 · Calculation.** Choose Highest totals, 2023, Multan Sultans, all opponents and Rawalpindi. Trace 711 runs and 355 legal balls to 12.02. Change just the year to 2024 and then 2018. Explain 10.70 and the empty state.
3. **1:45–2:35 · Explorer.** In Teams select Multan Sultans, Quetta Gladiators, 2023 and Rawalpindi. Open View matches and expand the single candidate. Explain why the two scores share one key. In Rankings open Babar Azam and compare with Fakhar Zaman.
4. **2:35–3:25 · Assistant.** Ask “Explain bowling economy and show Rashid Khan’s economy”. Expand the citation. Identify the W02 statistic and the definition separately. Ask “Mohammad Irfan wickets” and explain why a choice is required.
5. **3:25–4:00 · Limits.** Ask “PSL 8 standings on equal points”. Open §16.10.2. Follow with “And PSL 10?” and explain why the app withholds that rule. Show the [two-source decision](FEATURES.md), one [integration test](../tests/test_integration.py) and the [public deployment checks](PUBLIC.md).

**Prediction extension · 60 seconds.** Open Prediction. Explain 354 decisions from Cricsheet, compare Multan and Quetta and swap the selectors. Multan keeps 68.8%. The forest identified 38 winners and the baseline 44 in the same 76 games. Do not present a calibrated probability or a scheduled fixture.

## Ten viva questions

1. **What does one row represent?** T01 is a selected team innings. B02 is a listed batting span and T03 is a team summary. Their counts cannot be summed as matches. See the [dictionary](DATA_DICTIONARY.md).
2. **How did you handle dashes?** We preserved 866 cells as nulls with evidence. A dash in minutes cannot establish a zero-minute innings. A recorded zero remains numeric. See [cleaning](../reports/cleaning.md).
3. **Why are overs not decimal numbers?** In `19.1` the last digit counts legal balls after 19 full overs. That gives 115 balls. Five more legal balls complete the over. The sixth ball of that over takes the count to `20.0`, so `19.6` is invalid notation. See [metric tests](../tests/test_metrics.py).
4. **Why pool the run rate?** Each ball receives equal weight. Averaging rates gives a short innings the same weight as a full one. The [reference](METRICS.md) uses 6 × 711 / 355.
5. **How do 300 innings produce 219 candidates?** The date, venue and unordered team pair yield 138 single scores and 81 pairs. Thus 138 + 81 = 219 keys and 138 + 162 = 300 innings. [Linkage evidence](../reports/relationships.md) cannot prove official identity.
6. **Why is a high correlation insufficient to explain scoring ability?** The [B02 analysis](../reports/eda.md) ranks 135 eligible spans. More balls create opportunities to score, and ranking by runs selects a particular sample. A correlation of 0.983 does not isolate ability.
7. **Why did the forest need another dataset?** The final score determines inclusion. A 180 versus 175 fixture could disappear entirely. Removing the score column leaves selection bias. Full-season summaries would also leak future outcomes. The separate Cricsheet register gives a dated outcome for each included decision. See [R4 and R5](FEATURES.md).
8. **How can the app tell two players with the same name apart?** Version, source and source row identify a listed entry. The assistant asks for a choice between W02 rows 17 and 48. It cannot prove real-world identity from names. [Tests](../tests/test_integration.py) give 45 and 22 wickets respectively.
9. **Does 28/28 mean the assistant is always correct?** No. The [edition search review](PSL.md) reused development questions. Local FAISS ranks TF-IDF vectors, the API supplies figures and missing edition evidence triggers a refusal. The optional local model selected cited text in five Linux trials. This does not show general language accuracy. See the [chat rehearsal](CHAT.md).
10. **What if the instructor provides an updated edition of the assigned archive?** Verify permission and a new manifest. Preserve v1. Repeat schema, quality, identity, coverage, cleaning, metrics, figures and feasibility checks. Review explicit season identifiers before enabling season filters. Rebuild the versioned notes and index, update expected outputs and contracts, and retest the API, UI and container. Reaudit the [separate prediction source](FEATURES.md) before retraining.

## Three live-change exercises

Use a disposable practice copy. Make one change at a time and undo only your own practice edits. Never edit the raw CSVs, generated contract or committed reference values for a demonstration.

### A. Add an opponent filter

Start with the 2023 selection above. Add **Opponent → Quetta Gladiators**. Predict one innings, 262 runs, 120 legal balls and 13.10. Clear only the opponent and confirm 12.02 returns. For a code demonstration, add `opponent=Quetta%20Gladiators` to the query string in the [API example](../README.md#api-examples).

```powershell
$uri = 'http://127.0.0.1:8000/api/v1/overview?source=T01&year=2023&team=Multan%20Sultans&venue=Rawalpindi'
(Invoke-RestMethod ($uri + '&opponent=Quetta%20Gladiators')).team_run_rate
```

Point to [Controls](../frontend/src/main.tsx), [queries](../frontend/src/api.ts) and [row filtering](../backend/filters.py). Explain why the chart removes only the year while the cards retain it.

### B. Trace a metric and change the year

Open `data/raw/Pakistan Super League Datasets/Team records/Highest totals.csv`. Count from 1 after the header. Compare rows 1, 5 and 32 with `data/processed/v1/T01.csv` by `source_row`. Check the scores 262/3, 244/6 and 205/5. Trace the [cleaned fields](../analysis/clean_fields.py), [aggregation](../backend/metrics.py), [query](../backend/analytics.py), [API](../backend/main.py) and [card](../frontend/src/Results.tsx).

```powershell
.\.venv\Scripts\python.exe -B -m analysis.check_metrics --reference
.\.venv\Scripts\python.exe -B -m pytest tests/test_integration.py -k same_selection -q -p no:cacheprovider
```

In the API example change `year=2023` to `year=2024`. Explain why the new result uses 428 and 240. Compare the new dashboard value to the assistant's T01 reply. Explain what the 2018 null means.

### C. Extend a metric test

In [test_metrics.py](../tests/test_metrics.py), inside `test_run_rate_uses_all_balls`, keep the original assertion and add the following synthetic example. Predict the result first.

```python
self.assertAlmostEqual(aggregate("team_run_rate", [(18, 6), (6, 12)])["value"], 8)
```

```powershell
.\.venv\Scripts\python.exe -B -m pytest tests/test_metrics.py -k run_rate_uses_all_balls -q -p no:cacheprovider
```

The pooled rate is 6 × 24 / 18 = 8. The simple mean of the two individual rates is 10.5. In the practice copy, try 10.5 as the expected value, explain the failure and restore the correct expectation. Undo your extra practice line when finished.

**Required personal practice.** Explain the denominator, reproduce the filter and test changes without reading the answers, and say which evidence is missing. For a model exercise, use a disposable copy to change the five-match window to three in backend/prematch.py, adjusting both numerator and denominator and renaming the feature. Compare the vectors before fitting. Never deploy changed features with old weights or use the final holdout for tuning. Do not present these practice instructions as a completed viva.

## Demonstrate why grounding matters

Ask “What is batting strike rate?” and expand the citation. The standalone model once confused it with ground contact. The correct calculation for 40 runs from 25 balls is 40 × 100 / 25 = 160. Explain how the public assistant uses retrieved definitions. Only the optional classroom configuration asks Qwen to select a passage and checks the excerpt. Ask for Rashid Khan’s economy and show that the API provides 6.14. [Evidence](../reports/assistant.md#windows-demonstration).
