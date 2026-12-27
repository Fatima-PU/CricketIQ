# CricketIQ | What can the PSL files support?

Step 02.5 · Feasibility review · [Assigned Kaggle dataset](https://www.kaggle.com/datasets/muhammadkhalid/pakistan-super-league-datasets)

**Decision.** Build the dashboard around named record lists and reported career spans. The archive supports a searchable view of selected performances. It cannot establish full season totals, complete player consistency or reliable pre-toss probabilities for all PSL matches. The proposed classroom experiment needs a scope decision from the instructor.

This review checks inputs for R1–R6 and records evidence for R9. The pages, charts, model, endpoints and assistant below are plans. No raw record was changed.

## What a dashboard can show

The proposed cards below use the full snapshot. Recompute values in the shared Python analytics layer after valid filters. Return the source, unit, period and sample size with each value. React should fetch these via FastAPI. A missing value should have an explanation.

| KPI | Observed in this snapshot | How to calculate it |
| --- | --- | --- |
| Calendar years observed | 9 (2016–2024) | Distinct years from Match Date in B01, B04, W01, T01 and T02 |
| Team summaries | 6 | Distinct Team in T03 |
| Ground labels | 7 | Distinct Ground in the five dated lists |
| Selected team innings | 300 | Count rows in T01 and T02 |
| Candidate fixtures in team lists | 219 | Count distinct provisional keys in T01 and T02 |
| Most listed batting runs | 3,504 · Babar Azam (IU/KK/PZ) (2016-2024) | Maximum B02 Runs, retaining ties and Span |
| Most listed bowling wickets | 113 · Wahab Riaz (PZ) (2016-2023) | Maximum W02 Wkts, retaining ties and Span |

Do not sum career tables into tournament totals or sum team appearances into matches. A row can represent a career, one performance, one team innings or a cumulative step. The 1,378 mixed rows have no single cricket unit.

## Pages, evidence and filter boundaries

SUPPORTED means the table directly supports the named view. PARTIAL limits it to a subset. MISSING means the necessary fields or coverage are absent. UNCERTAIN marks a conflict or unverified relationship.

| Page or question | Status | Evidence and constraints |
| --- | --- | --- |
| Overview and calendar trends | PARTIAL | Five dated lists span 4 February 2016 to 18 March 2024. Show calendar year and list. There is no validated season key or full schedule. |
| Team comparison | SUPPORTED | Compare T03 Team, Span, Mat, Won, Lost, Tie+W, Tie+L and NR side by side. Display spans. Keep ordinary wins separate from tie-break wins. |
| Team trends | PARTIAL | Compare entries and their scores over Match Date in T01 or T02, with list and year filters. L01 shows cumulative wins by step only. Its first header is empty. Do not assign dates to steps. |
| Exact reconciled team wins | UNCERTAIN | Quetta Gladiators has 44 in the summary and 43 in the timeline. Keep T03 Won plus Tie+W distinct from the L01 final step. Never sum the cumulative rows. |
| Batting leaderboard | SUPPORTED | B02 Player, Span, Runs, Ave, SR and BF support sortable comparisons within the list. B03 supplies a separate sixes ranking. Its 100 shared career rows overlap B02. |
| Bowling leaderboard | SUPPORTED | W02 Player, Span, Wkts, Balls and Econ support career comparisons. W01 shows selected bowling performances. Keep the two grains separate. |
| Player profiles and comparison | PARTIAL | Use source label and Span as a candidate career link, review franchise suffixes and ambiguous names, and compare like measures side by side. F01 Ct and F02 Dis, Ct, St add fielding context where reported. A dash stays unresolved. |
| Consistency and head-to-head | PARTIAL | B01 and B04 contain selected highs with 44 candidate overlaps. Compare distributions within one list. Complete innings series and batter-versus-bowler deliveries are missing. |
| Match explorer | PARTIAL | Filter T01/T02 by calendar year, Ground and either side of Team or Opposition. Search both sides before grouping. Sort by date and show the recorded innings, result, source and missing counterpart. Never infer a missing score. |
| Match conditions | PARTIAL | T01/T02 include Inns, RR, Score, Overs and Ground. A bare score has no explicit wicket count. Toss choice, extras, ball events and reliable shortened-match flags are missing. |
| All-match prediction | MISSING | No complete, outcome-independent fixture sample or authoritative winner per match. Keep the prediction page unavailable pending review. |
| Assistant | PARTIAL | The audit and metric documentation can explain scope. Live statistics need validated endpoints. Rules and historical narratives need reviewed, season-specific evidence. |

Disable calendar and ground filters on span-only cards, or label those cards as unchanged career values. A franchise suffix does not allocate a player's runs to individual teams. Explain unavailable comparisons rather than returning zero.

**Metric definitions for review.** Strike rate is 100 × runs / balls faced. Batting average uses runs / dismissals, with dismissals equal to innings minus not-outs where reported. Economy is 6 × runs conceded / legal balls. Use the reported Wkts for wickets credited to a bowler. A printed 4.2 overs means 26 legal balls. With unknown or zero denominators, leave the computed rate unavailable. Keep source precision and never average row rates to obtain an overall rate.

## Ten proposed EDA questions

Use Pandas and NumPy for summaries and Matplotlib and Seaborn for the analytical figures. Use Recharts for interactive views backed by the same metric definitions. Keep every plot within its stated population.

| # | Question | Table and exact headers | Planned plot and interpretation |
| ---: | --- | --- | --- |
| 1 | Who leads the listed batting spans? | B02 · Player, Span, Runs | Ranked bars. Keep ties and show spans. |
| 2 | How does scoring speed vary with balls faced? | B02 · BF, SR, Runs | Scatter. Size by runs and label low exposure. |
| 3 | Which recorded batting measures move together? | B02 · Runs, BF, SR, Mat | Spearman heatmap. Print pair counts and flag shared formula inputs. |
| 4 | How much do repeat high scores vary by batter? | B01 · Player, Runs, Match Date | Dot plot by label for at least two entries. Give n and preserve stars. This describes selected highs only. |
| 5 | Which listed wicket takers also concede fewer runs per over? | W02 · Player, Wkts, Econ, Balls | Scatter of wickets and economy. Size by legal balls. |
| 6 | How many runs did bowlers concede in each best-figures group? | W01 · Wkts, Runs | Box and strip plot by wickets. Show group sizes. |
| 7 | How are selected high totals distributed by ground? | T01 · Score, Ground | Box and strip plot of the run component. Show the number of entries. |
| 8 | How do run rates vary by innings among low totals? | T02 · Inns, RR | Histogram by innings with common bins. Compare within this list only. |
| 9 | How did the median listed high score vary by calendar year? | T01 · Match Date, Score | Line and points with yearly counts. Leave absent years as gaps. |
| 10 | How do listed result counts compare across teams? | T03 · Team, Span, Won, Lost, Tie+W, Tie+L, NR | Grouped bars for ordinary wins and losses. Show tie outcomes and no-results separately. |

## Winner prediction decision

**How the count works.** Group T01 and T02 by Match Date, exact Ground and a sorted pair of team labels after removing the opposition prefix. One candidate can contribute one or two team innings. A team win identifies that team, a loss identifies its opponent. Require agreement when both innings appear. An absent counterpart leaves the label uncorroborated. Exclude ambiguous groups, conflicts and ties with no linked tie-break winner.

The 300 rows yield 219 candidate fixtures. There are 4 excluded ties and 215 provisional labels. The 39 further candidate fixtures seen only in individual performance tables supply no linked team result. This key is a diagnostic aid. The archive has no authoritative fixture ID.

**Selection problem.** T02 runs range from 59 to 164 and T01 from 190 to 262. The missing band is 165–189 runs. A game with both totals inside that band cannot enter either list. Whether a game appears depends on what happened after play began. Even if the input columns are safe, the evaluation population remains biased.

### Proposed chronological split, subject to approval

Count a provisional label once per key. Assign Team A by alphabetical order of the short team labels before looking at the result. A and B below are winner counts. One and two refer to the number of source innings observed per key.

| Window | Observed dates | Labels | A | B | One | Two | Pairs |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Earlier | 2016-02-04 to 2022-02-27 | 167 | 84 | 83 | 119 | 48 | 15 |
| Later | 2023-02-14 to 2024-03-18 | 48 | 21 | 27 | 19 | 29 | 15 |
| All | 2016-02-04 to 2024-03-18 | 215 | 105 | 110 | 138 | 77 | 15 |

The proposed cutoff of 2023-01-01 reserves the last two observed calendar years for a later check. Keep whole dates together. One changed decision would shift later accuracy by about 2.08 percentage points. The share of labels with both innings visible also changes. These counts measure availability only.

| Planned use | Policy |
| --- | --- |
| Pre-toss inputs | Use only both participant names in stable order. Allow Ground only after confirming it would have been available before the toss. Use the date for ordering. |
| Target and grouping | Use Result only to infer the winner. Use Inns only to check group structure. Never encode batting order or sort teams using the outcome. |
| Exclusions | Score, RR, Overs, wickets, player performances, list membership, counterpart availability, unverified recent form, career totals, final team summaries and cumulative timeline values are prohibited inputs. |
| Possible classroom comparison | If approved, fit a most-frequent DummyClassifier and a RandomForestClassifier with a fixed seed. Fit categorical encoding on earlier records only. Handle unknown categories explicitly. Keep the later window untouched during tuning. |
| Required evaluation | Use Team A win as the positive class. Report accuracy, precision, recall, F1, confusion matrix and class counts for both models. Inspect errors by year and coverage. Explain uncertainty and feature importance without causal claims. No scores have been computed. |
| Serving limit | Even a successful test would apply only to these selected records. Do not publish the result as a calibrated PSL win probability. |

A full evaluation requires a complete fixture frame with stable IDs, dates or match order, season, both participants known before play, result status and confirmed winner, including tie resolution. This is a description of the missing evidence. The project stays with the assigned archive.

**Question for the instructor.** May I demonstrate the baseline and Random Forest only on these selected records, clearly show selection bias and uncertainty, and keep a general PSL prediction unavailable?

## How the assistant should answer

| Example | Route and evidence |
| --- | --- |
| How many runs does the batting career list report for Babar Azam? | Query the shared statistics endpoint for B02 Player, Span and Runs. Return the listed span with the value and table reference. |
| How many runs did Babar score in 2024 alone? | Explain the missing season-level evidence. Do not use a career total or add selected high scores. |
| Why are there fewer fixture keys than innings? | Retrieve the relationship report and cite its fixture grouping explanation. |
| How many Quetta wins are shown and why do they differ? | Query T03 and L01 separately. Cite both, retrieve the audit caveat and state that the cause is unresolved. |
| Which tie-break rule applied that season? | Clarify the season and require a reviewed rule document with a section citation. Abstain if unavailable. |

## Source key and reproduction

| ID | Assigned CSV | Rows |
| --- | --- | ---: |
| B01 | Highest individual score.csv | 100 |
| B02 | Most runs by a player.csv | 150 |
| B03 | Most sixes in PSL history.csv | 100 |
| B04 | Most sixes in an innings.csv | 100 |
| F01 | Most catches in PSL.csv | 100 |
| F02 | Most dismissals by a Wicket-keeper in PSL.csv | 44 |
| L01 | Most match wins in PSL.csv | 278 |
| T01 | Highest totals.csv | 100 |
| T02 | Lowest totals.csv | 200 |
| T03 | Result summary of teams.csv | 6 |
| W01 | Best bowling figures in an innings in PSL.csv | 100 |
| W02 | Most wickets in PSL.csv | 100 |

Archive SHA-256 · `dd0d9aa53126932f36f1ed8d79ae856317f453482ef8c1f74c42474b34edfd59`

Run `python -m analysis.audit_feasibility --check` from the project environment. The companion `reports/feasibility.json` records source paths, verified fields, KPI evidence, yearly counts and the proposed chart plan. This command reads the assigned files and compares both reports without cleaning, materializing training rows or fitting a model.
