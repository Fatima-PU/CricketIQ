"""Step 02.5. Render an evidence-based scope review from the assigned snapshot."""
import json

from scripts.setup_dataset import plain_path, require

# Every proposed chart names one table, its raw inputs and a question.
CHARTS = (
    ("B02", ("Player", "Span", "Runs"), "Who leads the listed batting spans?", "Ranked bars. Keep ties and show spans."),
    ("B02", ("BF", "SR", "Runs"), "How does scoring speed vary with balls faced?", "Scatter. Size by runs and label low exposure."),
    ("B02", ("Runs", "BF", "SR", "Mat"), "Which recorded batting measures move together?", "Spearman heatmap. Print pair counts and flag shared formula inputs."),
    ("B01", ("Player", "Runs", "Match Date"), "How much do repeat high scores vary by batter?", "Dot plot by label for at least two entries. Give n and preserve stars. This describes selected highs only."),
    ("W02", ("Player", "Wkts", "Econ", "Balls"), "Which listed wicket takers also concede fewer runs per over?", "Scatter of wickets and economy. Size by legal balls."),
    ("W01", ("Wkts", "Runs"), "How many runs did bowlers concede in each best-figures group?", "Box and strip plot by wickets. Show group sizes."),
    ("T01", ("Score", "Ground"), "How are selected high totals distributed by ground?", "Box and strip plot of the run component. Show the number of entries."),
    ("T02", ("Inns", "RR"), "How do run rates vary by innings among low totals?", "Histogram by innings with common bins. Compare within this list only."),
    ("T01", ("Match Date", "Score"), "How did the median listed high score vary by calendar year?", "Line and points with yearly counts. Leave absent years as gaps."),
    ("T03", ("Team", "Span", "Won", "Lost", "Tie+W", "Tie+L", "NR"), "How do listed result counts compare across teams?", "Grouped bars for ordinary wins and losses. Show tie outcomes and no-results separately."),
)


def chart_plan(sources):
    plan = []
    for code, fields, question, design in CHARTS:
        require(set(fields) <= set(sources[code]["checked_headers"]), f"Check chart fields for {code}")
        plan.append(dict(table=code, fields=list(fields), question=question, design=design))
    return plan


def leader(record):
    players = ", ".join(f"{p['label']} ({p['span']})" for p in record["players"])
    return f"{record['value']:,} · {players}"


def render(info):
    k, sample = info["kpis"], info["label_audit"]
    n = sample["overall"]
    low, high = info["lower_scores"], info["upper_scores"]
    gap = info["unrepresented_band"]
    gap_text = f"{gap[0]}–{gap[1]}" if gap else "none"
    split = "\n".join(
        f"| {name} | {part['first']} to {part['last']} | {part['labels']} | {part['side_a']} | "
        f"{part['side_b']} | {part['from_one_innings']} | {part['from_two_innings']} | {part['team_pairs']} |"
        for name, part in [("Earlier", sample["earlier"]), ("Later", sample["later"]), ("All", n)]
    )
    chart_rows = "\n".join(
        f"| {i} | {r['question']} | {r['table']} · {', '.join(r['fields'])} | {r['design']} |"
        for i, r in enumerate(info["chart_plan"], 1)
    )
    files = "\n".join(
        f"| {code} | {r['file'].split('/')[-1]} | {r['rows']} |"
        for code, r in sorted(info["sources"].items())
    )
    issues = " ".join(
        f"{d['team']} has {d['summary']} in the summary and {d['timeline']} in the timeline."
        for d in info["team_discrepancies"])
    return f"""# CricketIQ | What can the PSL files support?

Step 02.5 · Feasibility review · [Assigned Kaggle dataset]({info['source']})

**Decision.** Build the dashboard around named record lists and reported career spans. The archive supports a searchable view of selected performances. It cannot establish full season totals, complete player consistency or reliable pre-toss probabilities for all PSL matches. The proposed classroom experiment needs a scope decision from the instructor.

This review checks inputs for R1–R6 and records evidence for R9. The pages, charts, model, endpoints and assistant below are plans. No raw record was changed.

## What a dashboard can show

The proposed cards below use the full snapshot. Recompute values in the shared Python analytics layer after valid filters. Return the source, unit, period and sample size with each value. React should fetch these via FastAPI. A missing value should have an explanation.

| KPI | Observed in this snapshot | How to calculate it |
| --- | --- | --- |
| Calendar years observed | {len(k['calendar_years'])} ({k['calendar_years'][0]}–{k['calendar_years'][-1]}) | Distinct years from Match Date in B01, B04, W01, T01 and T02 |
| Team summaries | {k['summary_teams']} | Distinct Team in T03 |
| Ground labels | {len(k['observed_grounds'])} | Distinct Ground in the five dated lists |
| Selected team innings | {sample['innings']} | Count rows in T01 and T02 |
| Candidate fixtures in team lists | {sample['candidate_keys']} | Count distinct provisional keys in T01 and T02 |
| Most listed batting runs | {leader(k['listed_batting_leaders'])} | Maximum B02 Runs, retaining ties and Span |
| Most listed bowling wickets | {leader(k['listed_bowling_leaders'])} | Maximum W02 Wkts, retaining ties and Span |

Do not sum career tables into tournament totals or sum team appearances into matches. A row can represent a career, one performance, one team innings or a cumulative step. The 1,378 mixed rows have no single cricket unit.

## Pages, evidence and filter boundaries

SUPPORTED means the table directly supports the named view. PARTIAL limits it to a subset. MISSING means the necessary fields or coverage are absent. UNCERTAIN marks a conflict or unverified relationship.

| Page or question | Status | Evidence and constraints |
| --- | --- | --- |
| Overview and calendar trends | PARTIAL | Five dated lists span 4 February 2016 to 18 March 2024. Show calendar year and list. There is no validated season key or full schedule. |
| Team comparison | SUPPORTED | Compare T03 Team, Span, Mat, Won, Lost, Tie+W, Tie+L and NR side by side. Display spans. Keep ordinary wins separate from tie-break wins. |
| Team trends | PARTIAL | Compare entries and their scores over Match Date in T01 or T02, with list and year filters. L01 shows cumulative wins by step only. Its first header is empty. Do not assign dates to steps. |
| Exact reconciled team wins | UNCERTAIN | {issues} Keep T03 Won plus Tie+W distinct from the L01 final step. Never sum the cumulative rows. |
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
{chart_rows}

## Winner prediction decision

**How the count works.** Group T01 and T02 by Match Date, exact Ground and a sorted pair of team labels after removing the opposition prefix. One candidate can contribute one or two team innings. A team win identifies that team, a loss identifies its opponent. Require agreement when both innings appear. An absent counterpart leaves the label uncorroborated. Exclude ambiguous groups, conflicts and ties with no linked tie-break winner.

The {sample['innings']} rows yield {sample['candidate_keys']} candidate fixtures. There are {sample['excluded'].get('tied', 0)} excluded ties and {n['labels']} provisional labels. The 39 further candidate fixtures seen only in individual performance tables supply no linked team result. This key is a diagnostic aid. The archive has no authoritative fixture ID.

**Selection problem.** T02 runs range from {low[0]} to {low[1]} and T01 from {high[0]} to {high[1]}. The missing band is {gap_text} runs. A game with both totals inside that band cannot enter either list. Whether a game appears depends on what happened after play began. Even if the input columns are safe, the evaluation population remains biased.

### Proposed chronological split, subject to approval

Count a provisional label once per key. Assign Team A by alphabetical order of the short team labels before looking at the result. A and B below are winner counts. One and two refer to the number of source innings observed per key.

| Window | Observed dates | Labels | A | B | One | Two | Pairs |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
{split}

The proposed cutoff of {sample['cutoff']} reserves the last two observed calendar years for a later check. Keep whole dates together. One changed decision would shift later accuracy by about {sample['points_per_later_case']} percentage points. The share of labels with both innings visible also changes. These counts measure availability only.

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
{files}

Archive SHA-256 · `{info['archive_sha256']}`

Run `python -m analysis.audit_feasibility --check` from the project environment. The companion `reports/feasibility.json` records source paths, verified fields, KPI evidence, yearly counts and the proposed chart plan. This command reads the assigned files and compares both reports without cleaning, materializing training rows or fitting a model.
"""


def save_or_check(info, target, write=False):
    plain_path(target)
    outputs = {target / "feasibility.md": render(info),
               target / "feasibility.json": json.dumps(info, ensure_ascii=False, indent=2) + "\n"}
    for path, text in outputs.items():
        plain_path(path)
        if path.exists():
            require(path.read_text(encoding="utf-8-sig") == text, f"Review report difference: {path}")
        else:
            require(write, f"Missing report: {path}. Use --write to create it.")
    if write:
        target.mkdir(exist_ok=True)
        for path, text in outputs.items():
            if not path.exists():
                with path.open("x", encoding="utf-8", newline="\n") as out:
                    out.write(text)
