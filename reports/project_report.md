# CricketIQ | What selected PSL records can tell us

Introduction to Data Science · Team project · 28 December 2026
<br>Instructor · Dr. Muhammad Nadeem Majeed

**Project team** · Fatima Ali · Sana Ahmed

## 1. Question and data

**How fast did Multan Sultans score in Rawalpindi in 2023?** The three innings in the highest-totals list yield **12.02 runs per over**. Adding the word “listed” matters. The team files omit every score from 165 through 189. They can describe the recorded innings but cannot establish the team's full-year rate.

CricketIQ uses only Muhammad Khalid's [Pakistan Super League Datasets](https://www.kaggle.com/datasets/muhammadkhalid/pakistan-super-league-datasets). The instructor-assigned ZIP contains innings records, player spans, team summaries and a cumulative timeline. The [audit](data_audit.md) verified the archive and compared literal CSV values with Pandas parsing. Its 12 tables have 1,378 rows and 133 column positions. Dates in the performance lists range from 4 February 2016 to 18 March 2024. Dates do not establish official editions.

No exact duplicate rows occurred within a file. Different rankings still overlap. For example, B02 and B03 share 100 career records across their common fields. Adding their runs would double count those performances. The [cleaning process](cleaning.md) kept all 1,378 rows in separate tables, retained the source row, resolved team aliases and preserved stars on batting scores. It converted 866 dash cells to nulls with reasons. Recorded zeros remain zeros.

![The two lists omit team totals between 165 and 189](figures/04_team_totals.png)

*Figure 1. The gap follows from how the high and low lists select innings. It is not evidence that PSL teams avoided those scores.*

## 2. Methods and findings

Pandas and NumPy prepared source-specific selections. The [ten EDA figures](eda.md) use Matplotlib and Seaborn. The Python analytics layer supplies filters, denominators and missing-value rules to the API and analysis. React and Recharts display results and sample sizes.

| Question | Result | Interpretation |
| --- | --- | --- |
| [How wide are the score distributions?](figures/04_team_totals.png) | The 200 low scores had median 140 and IQR 27.25. The 100 high scores had median 200 and IQR 11.5. | The middle half spans more runs in the low list. Both cutoffs influence that comparison. |
| [Does a high run total imply a fast scorer?](figures/03_batting_correlations.png) | Across 135 B02 spans with at least 100 balls, Spearman ρ was 0.983 for runs versus balls faced and 0.341 for runs versus strike rate. | Opportunity tracks volume closely. Ranking by career runs and the shared inputs limit causal interpretation. |
| [How complete are the wicket counts?](figures/06_wickets_by_ground.png) | Wickets were absent for 70 of 200 low scores and 2 of 100 high scores. | Missingness differs by list. The overview shows 228 of 300 reported and withholds the combined total. |
| [Which bowler conceded the fewest runs per over?](figures/09_bowling_economy.png) | Rashid Khan's W02 span recorded 6.14 per over across 666 legal balls and 44 wickets. | The comparison uses the listed spans and a 120-ball threshold. Roles and spans vary. |

### From the CSV to the screen

Select T01, Multan Sultans batting, Rawalpindi, 2023 and all opponents. The row numbers below exclude the header of `Highest totals.csv`.

| Row | Opponent | Score | Overs | Legal balls |
| ---: | --- | ---: | ---: | ---: |
| 1 | Quetta Gladiators | 262/3 | 20.0 | 120 |
| 5 | Peshawar Zalmi | 244/6 | 19.1 | 115 |
| 32 | Islamabad United | 205/5 | 20.0 | 120 |

Row 5 represents 19 complete overs plus one ball. Pooling counts gives **6 × (262 + 244 + 205) / (120 + 115 + 120) = 12.016901…**, displayed as **12.02**. Pooling gives every legal ball the same weight. The [reference check](../analysis/check_metrics.py), [overview](../docs/screenshots/overview.png) and assistant agree. The same filters in 2024 give 428 runs from 240 balls, or 10.70. In 2018 no innings qualify. The [annual chart](figures/05_run_rates.png) uses a broader selection, so its 2023 high-list rate of 10.77 covers all 27 listed innings that year.

## 3. Can these records support a pre-toss forecast?

**No valid comparison of classifiers was possible.** Grouping the 300 team innings by date, ground and unordered team pair produced 219 [candidate fixtures](figures/01_fixture_coverage.png). Only 81 had both innings listed. The remaining 138 had one. Result markers yielded 215 provisional winners and four unresolved ties. Quetta has 44 wins in the team summary and 43 at the end of the timeline. An aggregate discrepancy cannot settle an individual match.

![One and two recorded innings by year](figures/01_fixture_coverage.png)

*Figure 2. Even a complete pair of listed scores lacks an authoritative fixture identifier. Games can be absent from both lists.*

| Intended method | Evidence needed | Outcome |
| --- | --- | --- |
| Proposed majority-class baseline | A training period with a valid winner and result-independent team ordering for each fixture | No defensible training population. No baseline fitted. |
| Random Forest classifier | The same fixtures, prior-only histories and a later untouched test period | No feature matrix, fitted forest, prediction route or probability display. |

A final score determines list membership. Removing scores from predictors would leave that selection bias intact. Using a full career or season summary would also leak future results. The [feasibility audit](feasibility.md) counted 167 provisional labels before 2023 and 48 later. Those counts describe availability only. There was no training split.

Accuracy, precision, recall, F1, a confusion matrix and feature importance are unavailable. There are no model errors to analyze. The [pre-match review](../docs/FEATURES.md) specifies the missing fixture register, order, results and tie-break evidence. No supplementary dataset was used.

## 4. Assistant, evaluation and responsibility

The assistant routes exact quantities to `/api/v1/stats` and validates the metric, source and filters. For definitions it searches 19 reviewed passages with LangChain and a 300-dimensional local TF-IDF representation. FAISS ranks normalized vectors by inner product. A mixed question can show a cited formula beside a separately computed number.

- “Explain bowling economy and show Rashid Khan’s economy” returned the [definition and 6.14](../docs/screenshots/assistant.png) from W02 row 18.
- “Mohammad Irfan wickets” required a choice. Rows 17 and 48 gave 45 and 22 wickets respectively. The [identity test](../tests/test_integration.py) rejects an unrelated choice.
- A PSL 8 standings question received a coverage notice. The archive supplies no verified edition rules.

An early search missed the plural “fixture keys”. Singular normalization corrected that case. In the final [development checks](../docs/RAG.md), 18/18 expected passages ranked first, 18/18 appeared in the first three and 9/9 boundary cases behaved as expected. The same prompts informed tuning. These scores cannot establish accuracy on unseen questions. Live generation remains unverified. The demonstrated answers use retrieval and the local statistics service.

**Testing and release.** Windows main at `88fd581` and a fresh isolated Linux setup passed 218 Python tests, nine subtests and 21 client tests. Type checking, the API contract and production build passed. One Starlette deprecation warning and two lucide-react build warnings remained. [Chromium checks](coverage.md#screen-evidence) exercised all six views. Earlier Windows Docker checks verified health, statistics and a citation. The [local demo](../README.md#run-the-react-overview) needs an API process. Public hosting remains blocked by loopback-only origins and missing hosted delivery of the processed snapshot.

**Team work and AI assistance.** The team used the assigned archive, ran Windows checks, reviewed browser results and managed Git branches and pull requests. ChatGPT/Codex assisted with code, tests, analysis, documentation, isolated Linux checks and screenshots. Each member is responsible for reviewing the results, explaining their own contribution and demonstrating live changes. Individual assessments are pending.

**Attribution.** Muhammad Khalid credits ESPNcricinfo. The [source record](../docs/DATA_SOURCE.md) records [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). CricketIQ derived cleaned fields, provisional keys, descriptive summaries and figures from the assigned archive. See [coverage and remaining gaps](coverage.md).
