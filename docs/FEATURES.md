# Can we predict a PSL winner before the toss?

**Kaggle-only audit.** The assigned archive cannot establish one verified row per decided match. A fixture enters these lists because of its final scores. Before the toss, we cannot know which fixtures will qualify. Removing the scores from model inputs would leave this selection bias in place.

For [R4 and R5](REQUIREMENTS.md) the separate Cricsheet register below supplies match decisions. All other screens still use the original archive.

## What the audit established

| Check | Evidence | Implication |
| --- | --- | --- |
| Coverage | T01 contains 100 high scores from 190 to 262. T02 contains 200 low scores from 59 to 164. | Neither list includes 165–189. If both teams finish in this interval, the entire fixture is absent. |
| Identity | Date, ground and the unordered pair of teams give 219 provisional keys. Of these, 138 have one innings and 81 have two. These account for all 300 rows. | Six canonical team names can be ordered independently of results. No official match ID confirms uniqueness or separates repeated pairings at the same ground on the same day. |
| Winner | 138 single innings and 77 pairs with consistent results give 215 provisional winners. Four paired keys are tied. | Exclude those four from the provisional count. No official tie-break decision is linked to them. The 215 remain audit evidence only. |
| History | Dates separate days. Completion times and season IDs are unverified. B01, B04 and W01 add 39 other candidate keys without winners. | Sorting days cannot recover missing results for prior form or head-to-head history. Calendar years cannot establish official seasons. |

The [relationships report](../reports/relationships.md) shows 279 wins including tie-breaks in T03 and 278 final cumulative wins in L01. Quetta has 44 and 43 respectively. Neither aggregate identifies the winner of a particular tied game. Never reconstruct fixtures or assign winners from totals or timeline steps.

The [feasibility report](../reports/feasibility.md) counts 167 provisional labels before 2023-01-01 and 48 from that date onward. This describes availability only. We excluded these candidates from training.

## Manual check

Inspect T02 source rows 37 and 39 at Sharjah on 2018-03-02. Islamabad United scored 121/9 and Lahore Qalandars scored 121. Both rows say `tied`. They form one provisional key. Neither identifies a tie-break winner.

## Approved supplement and feature availability

The instructor relayed permission to use another sports dataset. Only Prediction uses [Cricsheet PSL JSON](https://cricsheet.org/downloads/psl_json.zip), under [ODC-By 1.0](https://cricsheet.org/licensing/). The [model card](MODEL_CARD.md) lists source hash, decisions, exclusions, dates and limitations. Never merge provisional Kaggle keys into the training register.

The teams come from `info.teams`. Exact normalized full names identify eight teams. Alphabetical order defines A and B before the toss. The filename identifies the match. The first and only date in `info.dates` sets the day. The label uses `info.outcome.winner` or the recorded `eliminator` for ties. A wins map to 1. B wins map to 0. Keep the source season field out of model inputs. Use calendar boundaries for splitting.

[Shared vector](../backend/prematch.py) reads only decisions on strictly earlier dates. Each input is A minus B. For fractions, use (wins + 1) / (games + 2). Equal-date games share a history. No team plays twice on the same date in this snapshot.

| Input | Source and eligibility | Cold start |
| --- | --- | --- |
| Overall win rate | Earlier decisions involving this team | 0.5 |
| Last five form | Latest five eligible decisions or fewer | 0.5 |
| Last ten form | Latest ten eligible decisions or fewer | 0.5 |
| Head-to-head | Earlier decisions involving both sides | 0.5 |
| Games played | Count of eligible decisions | 0 |
| Current winning run | Consecutive prior wins, ending at first loss | 0 |

No same-day score, toss, innings order, margin, award, career aggregate or future result enters these features. Test boundaries were fixed before fitting. Train through 2023, validate on 2024, refit through 2024 and evaluate once on 2025–2026 with strictly earlier history updates. Reproduction runs keep that recipe fixed.

## Manual feature check

The 2016 opener 959175 starts with six zero differences. Changing its winner changes its label and can change later history. Its own vector remains unchanged. Run `python -B -m pytest tests/test_prematch.py tests/test_forecast.py -q` after the [prediction setup](../README.md#prediction-setup).
