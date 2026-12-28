# What the selected PSL records show

The two team lists omit every total from 165 to 189. This matters for every comparison of scores, scoring rates and wickets. For example, the 2023 high list contains 27 entries, while the 2018 high list has none. A comparison of these lists cannot establish how scoring changed across full seasons.

All figures use the instructor-assigned [Kaggle archive](../docs/DATA_SOURCE.md), cleaned version v1 and the [shared metric definitions](../docs/METRICS.md). Muhammad Khalid published [Pakistan Super League Datasets](https://www.kaggle.com/datasets/muhammadkhalid/pakistan-super-league-datasets) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and credited ESPNcricinfo. CricketIQ derived the figures and summaries from the listed records.

## 1. How many candidate fixtures have both innings?

![One or two recorded sides per candidate fixture by calendar year](figures/01_fixture_coverage.png)

**Method.** Group the 300 innings in the highest (T01) and lowest (T02) totals by date, ground and unordered team pair. Count each key once per calendar year.

**Finding.** Both scores appear for 81 of 219 candidates (37.0%). The other 138 have one listed score each. In 2023, 18 of 27 have both.

**Limit.** The source lacks authoritative match and season IDs. These counts measure the coverage of the lists. A match can also be missing from both.

## 2. Which team won the largest share of its decided games?

![Team win percentages with wins, decided games and reporting spans](figures/02_team_decisions.png)

**Method.** Use the 6 T03 team summaries over their stated spans. Divide ordinary and tie-break wins by all ordinary and tie-break wins and losses. Exclude draws, unresolved ties and no-results.

**Finding.** Multan Sultans led at 58.44% (45 of 77 decisions in 2018-2024). Islamabad United recorded 56 wins in 100 decisions, including one tie-break win.

**Limit.** Teams cover different periods. Complete season denominators are unavailable. Quetta has 44 wins in T03 and 43 at L01 step 278. Keep both figures visible.

## 3. Does total batting volume track opportunity or scoring speed more closely?

![Spearman correlations among five batting measures](figures/03_batting_correlations.png)

**Method.** Rank each measure within the same 135 B02 spans with at least 100 balls faced. Assign average ranks to ties and correlate these ranks. Each cell uses all 135 spans.

**Finding.** Runs correlate more strongly with balls faced (ρ = 0.983) than with strike rate (ρ = 0.341).

**Limit.** Strike rate uses both runs and balls. Playing time and selection by career runs also affect the association. Correlation alone cannot establish a cause. This question replaces the unsupported toss analysis because the files have no toss decision field.

## 4. How wide is the spread within each list of team scores?

![Histogram of T01 and T02 in five-run bins with the unobserved interval shaded](figures/04_team_totals.png)

**Method.** Extract team runs and count innings in common five-run bins. Compute the median and interquartile range (IQR) separately using linear interpolation.

| List | Innings | Min | Q1 | Median | Q3 | Max | IQR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| T02 lowest | 200 | 59 | 126 | 140 | 153.25 | 164 | 27.25 |
| T01 highest | 100 | 190 | 196 | 200 | 207.5 | 262 | 11.5 |

**Finding.** The middle half of the low list spans 27.25 runs, compared with 11.5 for the high list. The most extreme entries reach 59 and 262.

**Limit.** The lists have different sizes and cutoffs. Neither the empty interval nor the two concentrations can describe the complete distribution of PSL innings.

## 5. How do scoring rates vary by calendar year within each list?

![Annual pooled rates for high and low lists with innings counts and a gap in 2018](figures/05_run_rates.png)

**Method.** Pool runs and legal balls within each year and source. Multiply pooled runs by six and divide by pooled balls. Labels count innings, with 100 high and 200 low totals overall.

**Finding.** In 2023, the high list recorded 10.77 runs per over across 27 innings. The low list recorded 7.16 across 18. The high list in 2024 returned 10.29 across 15 innings.

**Limit.** The 2018 high-list value is unavailable. The chart leaves a gap. Selection and sample size change over time, so the lines cannot establish a league trend.

## 6. How many wickets did batting teams lose at each ground?

![Mean wickets lost with counts of known scores and total listed scores at each ground](figures/06_wickets_by_ground.png)

**Method.** For each of 7 grounds, average the explicit wickets lost in T01 and T02. A score without a wicket count remains unknown. This leaves 228 of 300 innings.

**Finding.** Dubai (DICS) averaged 7.00 wickets lost across 47 known innings. Multan averaged 4.50 across only 6.

**Limit.** Counts are missing for 70/200 low totals and 2/100 high totals. Omissions disproportionately affect the low list, so venue comparisons may be biased. Team wickets lost and wickets credited to bowlers differ.

## 7. Does the leading run scorer also have the highest strike rate?

![Runs versus strike rate among eligible B02 batting spans](figures/07_batting_pace.png)

**Method.** Each point is one B02 batting span. Use 100 × runs / balls faced. Of 150 spans, 135 qualify and 15 fall below 100 balls.

**Finding.** Babar Azam (IU/KK/PZ) scored 3,504 runs from 2,750 balls at 127.42 per 100. TH David (LQ/MS) led on pace at 179.53, with 605 runs from 337 balls.

**Limit.** The qualification rule limits small samples. Different roles and span lengths still affect opportunity. A career span cannot be divided into seasons from this table.

## 8. Who leads on batting average after qualification?

![Eight highest qualifying averages with spans and dismissal counts](figures/08_batting_averages.png)

**Method.** Divide runs by dismissals (innings minus reported not-outs) for B02. Rank spans with at least 10 dismissals and show the first eight ranks. Of 150 spans, 89 qualify, 37 have too few dismissals and 24 lack a usable average.

**Finding.** Usman Khan (MS/QG) leads with 747 runs in 14 dismissals, or 53.36 runs per dismissal.

**Limit.** Missing not-out counts remain unknown. Treating them as zero would change both the qualifying set and the averages. Estimates based on fewer dismissals can be less stable.

## 9. Which bowlers combined wickets with a low economy rate?

![Wickets versus runs conceded per over in qualifying W02 spans](figures/09_bowling_economy.png)

**Method.** Compare wickets and six times runs conceded divided by legal balls. 100 of 100 W02 spans reached 120 legal balls. Lower economy means fewer runs conceded per over.

**Finding.** Wahab Riaz (PZ) took 113 wickets at 7.79 runs per over across 1,973 balls. Rashid Khan (LQ) had the lowest economy at 6.14, with 44 wickets in 666 balls.

**Limit.** Wicket totals reflect exposure and role. The two Mohammad Irfan labels have different franchise suffixes. Both remain separate observations pending identity review.

## 10. How much do repeated high scores vary?

![Interquartile ranges, medians and counts among repeated B01 labels](figures/10_high_score_spread.png)

**Method.** Group the 100 highest individual scores in B01 by exact label. Use numeric runs while preserving the original star marker in v1. Of 45 labels, 11 appear at least three times and contribute 53 scores. The bar spans the 25th to 75th percentiles.

**Finding.** Mohammad Rizwan has a median of 82 and an IQR of 1 run across 5 listed scores. Babar Azam has a median of 85 and an IQR of 12 across 9.

**Limit.** Low innings are absent. Even the smallest IQR cannot establish career consistency. B04 overlaps B01 and stays separate to avoid counting the same performance twice.

## Independent checks and limits

- The raw CSV reader reconstructs candidate sizes for each year. The balance is 138 + 2 × 81 = 300 innings. The matching keys remain provisional.
- For Multan Sultans in Rawalpindi in 2023, T01 rows 1, 5 and 32 give (262 + 244 + 205) × 6 / (120 + 115 + 120) = **12.02 runs per over**. The raw CSV, cleaned rows and shared query agree. The 19.1 overs entry contributes 115 legal balls. Figure 5 includes other teams and grounds as well.
- Within each list, a score outside Q1 − 1.5 × IQR to Q3 + 1.5 × IQR merits inspection. This flags 15 high and 5 low entries. Extremes are expected in record lists. All remain in the analysis.
- The [cleaning report](cleaning.md) documents the unknown values. [Feasibility](feasibility.md) explains why score selection prevents general forecasting. No holdout results informed feature selection.

See the [reproduction steps](../README.md#reproduce-the-exploratory-analysis).
