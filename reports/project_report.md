# CricketIQ | What selected PSL records can tell us

Introduction to Data Science · Team project · 29 December 2026
<br>Instructor · Dr. Muhammad Nadeem Majeed

**Project team** · Fatima Ali · Sana Ahmed

## 1. Question and data

**How fast did Multan Sultans score in Rawalpindi in 2023?** The three innings in the highest-totals list yield **12.02 runs per over**. Adding the word “listed” matters. The team files omit every score from 165 through 189. They can describe the recorded innings but cannot establish the team's full-year rate.

The dashboard analytics and assistant use Muhammad Khalid's [Pakistan Super League Datasets](https://www.kaggle.com/datasets/muhammadkhalid/pakistan-super-league-datasets). The instructor-assigned ZIP contains innings records, player spans, team summaries and a cumulative timeline. The [audit](data_audit.md) verified the archive and compared literal CSV values with Pandas parsing. Its 12 tables have 1,378 rows and 133 column positions. Dates in the performance lists range from 4 February 2016 to 18 March 2024. Dates do not establish official editions.

No exact duplicate rows occurred within a file. Different rankings still overlap. For example, B02 and B03 share 100 career records across their common fields. Adding their runs would double count those performances. The [cleaning process](cleaning.md) kept all 1,378 rows in separate tables, retained the source row, resolved team aliases and preserved stars on batting scores. It converted 866 dash cells to nulls with reasons. Recorded zeros remain zeros.

![The two lists omit team totals between 165 and 189](figures/04_team_totals.png)

*Figure 1. The gap follows from how the high and low lists select innings. It is not evidence that PSL teams avoided those scores.*

## 2. Methods and findings

Pandas and NumPy prepared source-specific selections. The [ten EDA figures](eda.md) use Matplotlib and Seaborn. The Python analytics layer supplies filters, denominators and missing-value rules to the API and analysis. React and Recharts display results and sample sizes.

| Question | Result | Interpretation |
| --- | --- | --- |
| [How wide are the score distributions?](figures/04_team_totals.png) | The 200 low scores had median 140 and IQR 27.25. The 100 high scores had median 200 and IQR 11.5. | The middle half spans more runs in the low list. Both cutoffs influence that comparison. |
| [Does a high run total imply a fast scorer?](figures/03_batting_correlations.png) | Across 135 B02 spans with at least 100 balls, Spearman ρ was 0.983 for runs versus balls faced and 0.341 for runs versus strike rate. | Opportunity tracks volume closely. Ranking by career runs and the shared inputs limit causal interpretation. |
| [How complete are the wicket counts?](figures/06_wickets_by_ground.png) | Wickets were absent for 70 of 200 low scores and 2 of 100 high scores. | Missingness differs by list. The overview shows 1,428 wickets from the 228 reporting innings. The total for all 300 is unknown. |
| [Which bowler conceded the fewest runs per over?](figures/09_bowling_economy.png) | Rashid Khan's W02 span recorded 6.14 per over across 666 legal balls and 44 wickets. | The comparison uses the listed spans and a 120-ball threshold. Roles and spans vary. |

### From the CSV to the screen

Select T01, Multan Sultans batting, Rawalpindi, 2023 and all opponents. The row numbers below exclude the header of `Highest totals.csv`.

| Row | Opponent | Score | Overs | Legal balls |
| ---: | --- | ---: | ---: | ---: |
| 1 | Quetta Gladiators | 262/3 | 20.0 | 120 |
| 5 | Peshawar Zalmi | 244/6 | 19.1 | 115 |
| 32 | Islamabad United | 205/5 | 20.0 | 120 |

Row 5 represents 19 complete overs plus one ball. Pooling counts gives **6 × (262 + 244 + 205) / (120 + 115 + 120) = 12.016901…**, displayed as **12.02**. Pooling gives every legal ball the same weight. The [reference check](../analysis/check_metrics.py), [overview](../docs/screenshots/overview.png) and assistant agree. The same filters in 2024 give 428 runs from 240 balls, or 10.70. In 2018 no innings qualify. The [annual chart](figures/05_run_rates.png) uses a broader selection, so its 2023 high-list rate of 10.77 covers all 27 listed innings that year.

## 3. Predicting a winner before the toss

**Two datasets answer different questions.** Kaggle's 300 selected team innings form 219 candidate fixtures. We can identify 215 provisional winners, with four unresolved ties. Only 81 candidates have two scores and both scores can be missing from the lists. Even dropping score columns would leave selection bias. We excluded these candidates from model training.

With the instructor's permission to use another sports source, we used [Cricsheet PSL match JSON](https://cricsheet.org/downloads/psl_json.zip) exclusively for prediction. Among 357 distinct matches from 2016 to 2026, 350 have a direct winner and four have a recorded tie-break winner. We excluded three no-results. Each eligible match contributes one observation.

**Design.** Alphabetical team A winning is the positive class. We took differences in smoothed win rates overall, over five and ten games and against each other, plus game count and current win streak. The [shared feature function](../backend/prematch.py) uses earlier dates only. Toss, final scores and season aggregates are excluded.

We trained on 246 decisions through 2023 and validated on 32 in 2024. Both methods reached 50% validation accuracy. We refit on all 278 decisions, then froze the estimators. Only history advanced during the 76-match test in 2025 and 2026. The forest used 300 trees, depth 4, at least 12 observations per leaf and seed 42. No holdout tuning occurred.

| Test method | Accuracy | Precision | Recall | F1 | TN / FP / FN / TP |
| --- | ---: | ---: | ---: | ---: | --- |
| Majority class | 57.9% | 57.9% | 100% | 73.3% | 0 / 32 / 0 / 44 |
| Random Forest | 50.0% | 54.8% | 77.3% | 64.2% | 4 / 28 / 10 / 34 |

**The forest missed 38 winners.** It recovered four B wins but missed ten A wins, leaving it six correct choices behind the majority baseline. On 12 April 2025 it gave Peshawar a 62.2% estimate against Quetta, who won. A 50% constant probability had lower Brier error (.2500) than the forest (.2604). The sample includes new sides and changing squads.

Overall win rate received 25.1% of global impurity importance, followed by experience at 18.6%. Correlated windows share credit. These weights do not establish a cause for any single decision. The [forecast page](../docs/screenshots/prediction.png) presents an uncalibrated hypothetical next meeting as of 4 May 2026. See the [model card](../docs/MODEL_CARD.md) for detailed counts, dates and errors.

## 4. Assistant, evaluation and responsibility

The assistant routes exact quantities to `/api/v1/stats` and validates the metric, source and filters. LangChain loads 19 project notes and 40 edition notes. The local TF-IDF representation has 447 dimensions. FAISS ranks normalized vectors by inner product. A mixed question can show a cited formula beside a separately computed number.

- “Explain bowling economy and show Rashid Khan’s economy” returned the [definition and 6.14](../docs/screenshots/assistant.png) from W02 row 18.
- “Mohammad Irfan wickets” required a choice. Rows 17 and 48 gave 45 and 22 wickets respectively. The [identity test](../tests/test_integration.py) rejects an unrelated choice.
- For equal points in PSL 8, the [archive](../docs/PSL.md) cites §16.10.2. A PSL 10 follow-up receives a notice because that rule is missing. The 11 short season recaps pair final results and tournament awards. Selected rules cover editions 8, 9 and 11.

An early search missed the plural “fixture keys”. Singular normalization corrected that case. In the final [development checks](../docs/RAG.md), 28/28 expected passages ranked first, 28/28 appeared in the first three and 11/11 boundary cases behaved as expected. The same prompts informed tuning. These scores cannot establish accuracy on unseen questions. A separate Linux Ollama trial accepted two of five model extracts and used retrieved passages for the other three. Statistics always came from the API.

**Conversational extension.** [A follow-up](../docs/screenshots/chat.png) resolves a player from the previous response. Babar Azam has 3,504 runs against Fakhar Zaman’s 2,525 in B02. Their listed periods differ. Team history uses selected Kaggle records while forecasts use the separate Cricsheet archive. The revised local model selected sentence ranges for five of five development prompts on Linux. The server displayed only verified source text. These examples measure evidence selection on familiar questions.

**Testing and release.** The edition update passed 277 Python tests, nine subtests and 30 client tests on each of the Linux and Windows hosts. On Windows, [Docker](testing.md#step-19--windows-verification) verified the PSL 8 citation over HTTP. The host launcher checked three local Qwen excerpts and withheld an unsupported PSL 10 rule. The chat extension passed 261 Python tests, nine subtests and 28 client tests on Linux. Windows matched those counts. The updated API container passed its HTTP checks. In a separate Windows preview, local Qwen selected three cited definitions. A standalone Qwen reply had incorrectly described batting strike rate as ground contact. The [grounded response](assistant.md#windows-demonstration) instead gave runs per 100 balls faced. The prior prediction release’s Windows and Linux runs each passed 226 Python tests, nine subtests and 25 client tests. Type checking, the API contract and production build passed. One Starlette deprecation warning and two lucide-react build warnings remained. [Chromium checks](coverage.md#screen-evidence) exercised all seven views. Windows reproduced all 354 exported predictions. The [Docker probe](testing.md#windows-prediction-verification) verified health, statistics, a citation, prediction reversal and a test set of 76 games. The [local demo](../README.md#run-the-react-overview) needs an API process. The [combined web service](../docs/PUBLIC.md) passed a local rehearsal with same-origin requests and a separate runtime file. Public hosting remains unverified.

**Team work and AI assistance.** The team used the assigned archive, ran Windows checks, reviewed browser results and managed Git branches and pull requests. ChatGPT/Codex assisted with code, tests, analysis, documentation, isolated Linux checks and screenshots. Each member is responsible for reviewing the results, explaining their own contribution and demonstrating live changes. Individual assessments are pending.

**Attribution.** Muhammad Khalid credits ESPNcricinfo. The [source record](../docs/DATA_SOURCE.md) records [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Cricsheet](https://cricsheet.org/licensing/) provides the prediction source under ODC-By 1.0. CricketIQ derived cleaned fields, provisional keys, descriptive summaries and figures from the assigned archive. See [coverage and remaining gaps](coverage.md).
