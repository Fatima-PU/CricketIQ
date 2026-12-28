"""Render the narrative alongside the same observations used in the ten figures."""
from analysis.eda_charts import CHARTS


def report(s):
    a = s.annual.set_index("year")
    total = int(a["keys"].sum())
    top = s.wins.iloc[0]
    hi, lo = s.spread["T01"], s.spread["T02"]
    v, c = s.venues, s.checks
    bat, avg, bowl = s.batting, s.averages, s.bowling
    fast, runs = bat.iloc[0], bat.loc[bat.numerator.idxmax()]
    leader = avg.iloc[0]
    economy, wickets = bowl.iloc[0], bowl.loc[bowl.wickets.idxmax()]
    tight = s.repeated.iloc[0]
    babar = s.repeated.set_index("name").loc["Babar Azam"]
    figure = iter(CHARTS)

    def plot(alt):
        return f"![{alt}](figures/{next(figure)}.png)"

    return f"""# What the selected PSL records show

The two team lists omit every total from {lo['high']+1} to {hi['low']-1}. This matters for every comparison of scores, scoring rates and wickets. For example, the 2023 high list contains {a.at[2023,'T01_n']} entries, while the 2018 high list has none. A comparison of these lists cannot establish how scoring changed across full seasons.

All figures use the instructor-assigned [Kaggle archive](../docs/DATA_SOURCE.md), cleaned version v1 and the [shared metric definitions](../docs/METRICS.md). Muhammad Khalid published [Pakistan Super League Datasets](https://www.kaggle.com/datasets/muhammadkhalid/pakistan-super-league-datasets) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and credited ESPNcricinfo. CricketIQ derived the figures and summaries from the listed records.

## 1. How many candidate fixtures have both innings?

{plot("One or two recorded sides per candidate fixture by calendar year")}

**Method.** Group the {hi['n'] + lo['n']} innings in the highest (T01) and lowest (T02) totals by date, ground and unordered team pair. Count each key once per calendar year.

**Finding.** Both scores appear for {a.paired.sum()} of {total} candidates ({a.paired.sum()/total:.1%}). The other {a.single.sum()} have one listed score each. In 2023, {a.at[2023,'paired']} of {a.at[2023,'keys']} have both.

**Limit.** The source lacks authoritative match and season IDs. These counts measure the coverage of the lists. A match can also be missing from both.

## 2. Which team won the largest share of its decided games?

{plot("Team win percentages with wins, decided games and reporting spans")}

**Method.** Use the {len(s.wins)} T03 team summaries over their stated spans. Divide ordinary and tie-break wins by all ordinary and tie-break wins and losses. Exclude draws, unresolved ties and no-results.

**Finding.** {top.label} led at {top.value:.2f}% ({top.numerator} of {top.denominator} decisions in {top.span}). Islamabad United recorded 56 wins in 100 decisions, including one tie-break win.

**Limit.** Teams cover different periods. Complete season denominators are unavailable. Quetta has {c['quetta']} wins in T03 and {c['timeline']} at L01 step {c['step']}. Keep both figures visible.

## 3. Does total batting volume track opportunity or scoring speed more closely?

{plot("Spearman correlations among five batting measures")}

**Method.** Rank each measure within the same {len(bat)} B02 spans with at least {bat.attrs['minimum']} balls faced. Assign average ranks to ties and correlate these ranks. Each cell uses all {len(bat)} spans.

**Finding.** Runs correlate more strongly with balls faced (ρ = {s.corr.at['Runs','Balls faced']:.3f}) than with strike rate (ρ = {s.corr.at['Runs','Strike rate']:.3f}).

**Limit.** Strike rate uses both runs and balls. Playing time and selection by career runs also affect the association. Correlation alone cannot establish a cause. This question replaces the unsupported toss analysis because the files have no toss decision field.

## 4. How wide is the spread within each list of team scores?

{plot("Histogram of T01 and T02 in five-run bins with the unobserved interval shaded")}

**Method.** Extract team runs and count innings in common five-run bins. Compute the median and interquartile range (IQR) separately using linear interpolation.

| List | Innings | Min | Q1 | Median | Q3 | Max | IQR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| T02 lowest | {lo['n']} | {lo['low']} | {lo['q1']:g} | {lo['median']:g} | {lo['q3']:g} | {lo['high']} | {lo['iqr']:g} |
| T01 highest | {hi['n']} | {hi['low']} | {hi['q1']:g} | {hi['median']:g} | {hi['q3']:g} | {hi['high']} | {hi['iqr']:g} |

**Finding.** The middle half of the low list spans {lo['iqr']:g} runs, compared with {hi['iqr']:g} for the high list. The most extreme entries reach {lo['low']} and {hi['high']}.

**Limit.** The lists have different sizes and cutoffs. Neither the empty interval nor the two concentrations can describe the complete distribution of PSL innings.

## 5. How do scoring rates vary by calendar year within each list?

{plot("Annual pooled rates for high and low lists with innings counts and a gap in 2018")}

**Method.** Pool runs and legal balls within each year and source. Multiply pooled runs by six and divide by pooled balls. Labels count innings, with {hi['n']} high and {lo['n']} low totals overall.

**Finding.** In 2023, the high list recorded {a.at[2023,'T01']:.2f} runs per over across {a.at[2023,'T01_n']} innings. The low list recorded {a.at[2023,'T02']:.2f} across {a.at[2023,'T02_n']}. The high list in 2024 returned {a.at[2024,'T01']:.2f} across {a.at[2024,'T01_n']} innings.

**Limit.** The 2018 high-list value is unavailable. The chart leaves a gap. Selection and sample size change over time, so the lines cannot establish a league trend.

## 6. How many wickets did batting teams lose at each ground?

{plot("Mean wickets lost with counts of known scores and total listed scores at each ground")}

**Method.** For each of {len(v)} grounds, average the explicit wickets lost in T01 and T02. A score without a wicket count remains unknown. This leaves {v['count'].sum()} of {v['size'].sum()} innings.

**Finding.** Dubai (DICS) averaged {v.at['Dubai (DICS)','mean']:.2f} wickets lost across {v.at['Dubai (DICS)','count']} known innings. Multan averaged {v.at['Multan','mean']:.2f} across only {v.at['Multan','count']}.

**Limit.** Counts are missing for {c['unknown']['T02']}/{lo['n']} low totals and {c['unknown']['T01']}/{hi['n']} high totals. Omissions disproportionately affect the low list, so venue comparisons may be biased. Team wickets lost and wickets credited to bowlers differ.

## 7. Does the leading run scorer also have the highest strike rate?

{plot("Runs versus strike rate among eligible B02 batting spans")}

**Method.** Each point is one B02 batting span. Use 100 × runs / balls faced. Of {bat.attrs['rows']} spans, {len(bat)} qualify and {bat.attrs['below_minimum']} fall below {bat.attrs['minimum']} balls.

**Finding.** {runs.label} scored {runs.numerator:,} runs from {runs.denominator:,} balls at {runs.value:.2f} per 100. {fast.label} led on pace at {fast.value:.2f}, with {fast.numerator} runs from {fast.denominator} balls.

**Limit.** The qualification rule limits small samples. Different roles and span lengths still affect opportunity. A career span cannot be divided into seasons from this table.

## 8. Who leads on batting average after qualification?

{plot("Eight highest qualifying averages with spans and dismissal counts")}

**Method.** Divide runs by dismissals (innings minus reported not-outs) for B02. Rank spans with at least {avg.attrs['minimum']} dismissals and show the first eight ranks. Of {avg.attrs['rows']} spans, {len(avg)} qualify, {avg.attrs['below_minimum']} have too few dismissals and {avg.attrs['unavailable']} lack a usable average.

**Finding.** {leader.label} leads with {leader.numerator} runs in {leader.denominator} dismissals, or {leader.value:.2f} runs per dismissal.

**Limit.** Missing not-out counts remain unknown. Treating them as zero would change both the qualifying set and the averages. Estimates based on fewer dismissals can be less stable.

## 9. Which bowlers combined wickets with a low economy rate?

{plot("Wickets versus runs conceded per over in qualifying W02 spans")}

**Method.** Compare wickets and six times runs conceded divided by legal balls. {len(bowl)} of {bowl.attrs['rows']} W02 spans reached {bowl.attrs['minimum']} legal balls. Lower economy means fewer runs conceded per over.

**Finding.** {wickets.label} took {wickets.wickets} wickets at {wickets.value:.2f} runs per over across {wickets.denominator:,} balls. {economy.label} had the lowest economy at {economy.value:.2f}, with {economy.wickets} wickets in {economy.denominator} balls.

**Limit.** Wicket totals reflect exposure and role. The two Mohammad Irfan labels have different franchise suffixes. Both remain separate observations pending identity review.

## 10. How much do repeated high scores vary?

{plot("Interquartile ranges, medians and counts among repeated B01 labels")}

**Method.** Group the {c['high_rows']} highest individual scores in B01 by exact label. Use numeric runs while preserving the original star marker in v1. Of {c['labels']} labels, {len(s.repeated)} appear at least three times and contribute {s.repeated.n.sum()} scores. The bar spans the 25th to 75th percentiles.

**Finding.** {tight['name']} has a median of {tight['median']:g} and an IQR of {tight.iqr:g} run across {tight.n} listed scores. Babar Azam has a median of {babar['median']:g} and an IQR of {babar.iqr:g} across {int(babar.n)}.

**Limit.** Low innings are absent. Even the smallest IQR cannot establish career consistency. B04 overlaps B01 and stays separate to avoid counting the same performance twice.

## Independent checks and limits

- The raw CSV reader reconstructs candidate sizes for each year. The balance is {a.single.sum()} + 2 × {a.paired.sum()} = {hi['n']+lo['n']} innings. The matching keys remain provisional.
- For Multan Sultans in Rawalpindi in 2023, T01 rows 1, 5 and 32 give (262 + 244 + 205) × 6 / (120 + 115 + 120) = **{c['reference']:.2f} runs per over**. The raw CSV, cleaned rows and shared query agree. The 19.1 overs entry contributes 115 legal balls. Figure 5 includes other teams and grounds as well.
- Within each list, a score outside Q1 − 1.5 × IQR to Q3 + 1.5 × IQR merits inspection. This flags {hi['flags']} high and {lo['flags']} low entries. Extremes are expected in record lists. All remain in the analysis.
- The [cleaning report](cleaning.md) documents the unknown values. [Feasibility](feasibility.md) explains why score selection prevents general forecasting. No holdout results informed feature selection.

See the [reproduction steps](../README.md#reproduce-the-exploratory-analysis).
"""
