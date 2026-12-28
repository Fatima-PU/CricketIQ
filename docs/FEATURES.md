# Can we predict a PSL winner before the toss?

**Step 09 is blocked.** The assigned archive cannot establish one verified row per decided match. A fixture enters these lists because of its final scores. Before the toss, we cannot know which fixtures will qualify. Removing the scores from model inputs would leave this selection bias in place.

This blocks [R4 and R5](REQUIREMENTS.md). The dashboard can still describe selected records. No feature function, training table, split or model was built. Tests for leakage, cold starts, input order, same-day games and split integrity remain unrun.

## What the audit established

| Check | Evidence | Implication |
| --- | --- | --- |
| Coverage | T01 contains 100 high scores from 190 to 262. T02 contains 200 low scores from 59 to 164. | Neither list includes 165–189. If both teams finish in this interval, the entire fixture is absent. |
| Identity | Date, ground and the unordered pair of teams give 219 provisional keys. Of these, 138 have one innings and 81 have two. These account for all 300 rows. | Six canonical team names can be ordered independently of results. No official match ID confirms uniqueness or separates repeated pairings at the same ground on the same day. |
| Winner | 138 single innings and 77 pairs with consistent results give 215 provisional winners. Four paired keys are tied. | Exclude those four from the provisional count. No official tie-break decision is linked to them. The 215 remain audit evidence only. |
| History | Dates separate days. Completion times and season IDs are unverified. B01, B04 and W01 add 39 other candidate keys without winners. | Sorting days cannot recover missing results for prior form or head-to-head history. Calendar years cannot establish official seasons. |

The [relationships report](../reports/relationships.md) shows 279 wins including tie-breaks in T03 and 278 final cumulative wins in L01. Quetta has 44 and 43 respectively. Neither aggregate identifies the winner of a particular tied game. Never reconstruct fixtures or assign winners from totals or timeline steps.

The [feasibility report](../reports/feasibility.md) counts 167 provisional labels before 2023-01-01 and 48 from that date onward. This describes availability only. No training, validation or final test boundary has been set.

## Manual check

Inspect T02 source rows 37 and 39 at Sharjah on 2018-03-02. Islamabad United scored 121/9 and Lahore Qalandars scored 121. Both rows say `tied`. They form one provisional key. Neither identifies a tie-break winner.

## Minimum evidence to reopen Step 09

Ask the instructor to approve a fixture register covering a defined period independently of scores. Retain the assigned data separately. Record the new source, version, coverage and reconciliation to the schedule, including rescheduled, abandoned and no-result matches.

| Required evidence and source | Availability | Check |
| --- | --- | --- |
| Match ID, season ID, two stable team IDs and alias map from the fixture register | Participants known before the toss | Confirm distinct participants. Reconcile duplicate and rescheduled entries to one final record per match. |
| Verified play date and prediction cutoff, plus result availability from official dated records | Date known pre-toss. History must already be available at the cutoff. | Use timestamps with a time zone where available. With dates only, batch each day and use only results confirmed on previous days. |
| Official status, winner ID and deciding method from the result record | After play, for the target only on that match | The winner must be a participant. Require an explicit official decision for a tied score. Count and exclude unresolved, abandoned and no-result cases. |

Recheck coverage, uniqueness, winner membership and chronology before any feature work. If verified, order the two stable IDs independently of result, batting order and toss. Define `y = 1` for an A win and `y = 0` for a B win. Keep missing history unknown and record the count of previous completed games. Exclude current scores, toss, margin, awards and full-period summaries.

A separate classroom study of selected records would require explicit scope approval. It could not establish all-match performance. Analytics and retrieval may continue independently.

## Reproduce the audit

```powershell
.\.venv\Scripts\python.exe -B -m analysis.audit_relationships --check
.\.venv\Scripts\python.exe -B -m analysis.audit_feasibility --check
.\.venv\Scripts\python.exe -B -m analysis.compile_audit --check
```

See the [consolidated audit](../reports/data_audit.md) for the source checks.
