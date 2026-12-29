# CricketIQ pre-toss model | 29 December 2026

**Result.** On 76 later decisions, the forest classified 38 correctly and the simple baseline classified 44 correctly. The model is useful for teaching and has no demonstrated advantage for forecasting. The page shows experimental estimates for a hypothetical next meeting immediately after the snapshot.

## Population and rights

Following the instructor's clarification that another sports dataset was permitted, we isolated [Cricsheet's PSL JSON archive](https://cricsheet.org/downloads/psl_json.zip) from all ten Kaggle analytics routes and the assistant. Match data © Cricsheet under the [Open Data Commons Attribution License 1.0](https://opendatacommons.org/licenses/by/1-0/). See [licensing](https://cricsheet.org/licensing/) and the [field guide](https://cricsheet.org/format/json/). We reduced the source to IDs, play dates, normalized participant order and decisions. We computed prior-only differences, fitted trees and evaluation summaries.

Snapshot reviewed 29 December 2026. SHA-256 `59222dd5bec34d7a1d4510f49bbfad3a98bed21582865afe061c91defeeabef0`. The original ZIP and exported model stay outside Git. If the upstream ZIP changes, obtain the reviewed copy from the team or conduct a new audit and issue a new model version. Never bypass the digest check.

The [audit](../backend/prematch.py) found 357 distinct numeric file IDs with one date and two distinct recognized names, no repeated date–pair key and eight team labels. It excluded three no-results (1075994, 1211660, 1475258). The four ties with a recorded eliminator were 1128829, 1128841, 1211672 and 1293029. Their named eliminator winners count once. The other 350 matches have direct winners. This is coverage of the downloaded archive. We have no separate reconciliation of abandoned or unplayed fixtures with every official schedule. Name continuity is an assumption across ownership and squad changes.

## Decision and time split

The alphabetically first full team name is A. Predict 1 when the fitted probability of A winning exceeds 0.5, otherwise 0 for B. The team names identify the pair, and no raw team ID is used as a predictor. The [six numeric differences](FEATURES.md) need no scaling or learned imputation. Both estimators are single-step scikit-learn 1.8.0 pipelines. The forest uses 300 trees, maximum depth 4, minimum leaf size 12, square-root feature sampling, bootstrap samples and seed 42. The dummy always chooses the majority training class. No hyperparameter search was run.

| Block | Inclusive dates | B wins | A wins | Total |
| --- | --- | ---: | ---: | ---: |
| Initial fit | 4 Feb 2016 – 18 Mar 2023 | 116 | 130 | 246 |
| Validation | 17 Feb – 18 Mar 2024 | 16 | 16 | 32 |
| Final test | 11 Apr 2025 – 3 May 2026 | 32 | 44 | 76 |

Boundaries are 1 January 2024 and 1 January 2025. Both models refit on the first 278 decisions before final evaluation. Weights stay fixed thereafter. The walk-forward estimate for each date includes earlier completed test games. Same-day results enter together on later dates. Both models see the same held-out IDs. The browser uses the evaluated forest and all 354 completed decisions as history for 4 May 2026. This is a fixed as-of scenario, without a claim that a game was scheduled on that date.

## Results

Positive-class metrics refer to A. Matrix cells are TN, FP, FN, TP in that order, with actual classes as rows and predicted classes as columns. A zero denominator produces null. Brier score is mean squared probability error, lower is better.

| Block | Method | Accuracy | Precision | Recall | F1 | TN / FP / FN / TP | Brier |
| --- | --- | ---: | ---: | ---: | ---: | --- | ---: |
| Validation | Majority | 50.0% | 50.0% | 100.0% | 66.7% | 0 / 16 / 0 / 16 | .5000 |
| Validation | Forest | 50.0% | 50.0% | 62.5% | 55.6% | 6 / 10 / 6 / 10 | .2495 |
| Test | Majority | 57.9% | 57.9% | 100.0% | 73.3% | 0 / 32 / 0 / 44 | .4211 |
| Test | Forest | 50.0% | 54.8% | 77.3% | 64.2% | 4 / 28 / 10 / 34 | .2604 |

The forest favored A in 62 of 76 games. It recovered four B wins but missed ten A wins. A hard majority forecast gives very poor probability scores. Even a constant 0.5 forecast would score .2500, slightly better than the forest. The sample is small, games share teams and form histories, and 2026 includes two new team names. These results do not establish probability calibration.

On 12 April 2025, match 1475239 gave Peshawar an estimated 62.2% against Quetta, who won. On the same day Karachi won 1475240 despite an estimated 44.5% against Multan. See [all 38 errors and precise results](../reports/model/evaluation.json).

## Interpretation and checks

Training-set mean decrease in impurity ranked overall win rate (25.1%), games played (18.6%), last five (16.3%), head-to-head (14.8%), last ten (14.0%) and winning run (11.2%). Correlated form windows share importance and continuous features can attract more splits. These global weights neither establish causation nor explain a particular result.

[Training](../scripts/train_forecast.py) compares all 354 exported predictions with the fitted pipeline to a tolerance of 1e-12. The [runtime](../backend/forest.py) reads numeric nodes, checks the [manifest](../backend/forecast_manifest.json) and never fits a model or loads an executable pickle. [Feature tests](../tests/test_prematch.py) and [API tests](../tests/test_forecast.py) cover leakage, order, model integrity and invalid requests. See [setup and reproduction](../README.md#prediction-setup).
