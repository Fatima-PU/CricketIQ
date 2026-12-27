"""Render the Step 02.6 report for the instructor-assigned snapshot."""
from collections import Counter
from pathlib import Path


def coverage_table(fixtures, labels):
    """Keep keys with no team result separate from provisional winners."""
    lines = ["| Year | All five lists | Team lists | Player lists only | Ties | Provisional winners |",
             "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for year, counts in sorted(fixtures["calendar_years"].items()):
        total = counts["all_dated_keys"]
        teams = counts["team_list_keys"]
        winners = labels["by_year"][year]["labels"]
        lines.append(f"| {year} | {total} | {teams} | {total-teams} | {teams-winners} | {winners} |")
    lines.append(f"| **Total** | {fixtures['all_dated_keys']} | {fixtures['team_keys']} | "
                 f"{fixtures['other_keys']} | {labels['excluded']['tied']} | {labels['overall']['labels']} |")
    return "\n".join(lines)


def render(schema, q, quality_by_id, rel, scope):
    tables = schema["tables"]
    inventory = "\n".join(
        f"| {t['id']} | {Path(t['path']).name} | {t['rows']} × {t['columns']} | "
        f"{quality_by_id[t['id']]['counts']['dash']} | {t['grain']} |" for t in tables)
    types = Counter(f["inferred_family"] for t in tables for f in t["fields"])
    bat, players, f, teams = (rel[k] for k in ("batting", "players", "fixtures", "teams"))
    sample = scope["label_audit"]
    all_rows, early, late = (sample[k] for k in ("overall", "earlier", "later"))
    first = min(t["first"] for t in f["tables"].values())
    last = max(t["last"] for t in f["tables"].values())
    errors = sum(len(check["exceptions"]) for check in rel["validation"].values())
    keeper = rel["validation"]["Keeper dismissals equal catches plus stumpings"]["tested"]
    gap = scope["unrepresented_band"]
    differences = " ".join(
        f"{r['team']} has {r['summary']} in T03 and {r['timeline']} in L01."
        for r in scope["team_discrepancies"])
    one, two = f["one_innings"], f["two_innings"]
    return f"""# CricketIQ | PSL dataset audit

Introduction to Data Science · Step 02.6 · Instructor Dr. Muhammad Nadeem Majeed

**Decision.** The assigned archive supports career leaderboards, comparison of reported team spans and exploration of selected innings. It cannot establish complete season totals or reliable winner probabilities for the full PSL schedule. A narrower classroom experiment remains a proposal for the instructor.

| Coverage | Observed | Interpretation |
| --- | ---: | --- |
| CSV files | {schema['table_count']} | Five subject folders, all assigned files readable |
| Source rows | {schema['row_count']:,} | Several units of observation, including careers and cumulative steps |
| Dated records | {first} to {last} | {len(f['calendar_years'])} calendar years, {len(f['grounds'])} ground labels, no explicit season ID |
| Team summaries | {scope['kpis']['summary_teams']} | One span per team, with different starting years |
| Candidate fixtures in team lists | {f['team_keys']} | Provisional groups from {f['team_innings']} selected innings |
| Provisional winner labels | {all_rows['labels']} | {sample['excluded']['tied']} ties have no linked tie-break winner |

## 1. Source and scope

The student supplied Muhammad Khalid's [Pakistan Super League Datasets]({schema['source']}) from the instructor's link. Only this archive was used. The ZIP does not establish the publication version, license terms or download date. The manifest identifies the exact local snapshot by file path and hash.

**Archive SHA-256** · `{schema['archive_sha256']}`

Pandas read each CSV as literal text and separately inferred types. The standard CSV reader confirmed record widths, headers and cell values. Across {schema['column_positions']} column positions, Pandas inferred {types['integer']} integer, {types['float']} floating-point and {types['text']} text columns. The audit preserved every original value. No rows were cleaned, joined into a new dataset or used for training.

| ID | Original file | Rows × columns | Dashes | Meaning of one row |
| --- | --- | ---: | ---: | --- |
{inventory}

## 2. Where a simple count goes wrong

**Missingness.** Across {q['cells']:,} data cells, {q['counts']['blank']} were blank and {q['counts']['dash']} contained a single dash ({q['pct']['dash']:.2f}%). Dashes occur in {q['columns_with_dash']} fields and affect {q['rows_with_dash']} rows ({q['rows_with_dash_pct']:.2f}%). B01 has 54 dashes in Mins. An unreported duration cannot safely be treated as zero minutes. Review each field's convention before calculating rates.

**Cricket notation.** Preserve the star in `145*` and distinguish a score such as `262/3` from a bare total with no explicit wicket count. Treat `328.5` overs as 328 completed overs plus five legal balls. Keep the blank first header of L01 distinct from a blank data cell.

**Overlapping rankings.** The exact within-file duplicate count after the first occurrence is {q['exact_duplicate_extras']}. Joining B01 and B04 by name alone produces {bat['name_only_pairs']} pairs. Matching on player, team, opponent, date and ground yields {bat['unique_pairs']} one-to-one candidates. Of these, {bat['exact']} agree exactly and {bat['star_only']} differ only in the star marker. B02 and B03 share {players['batting_shared_rows']} careers across {players['batting_shared_columns']} common fields. Adding the two lists would count some runs twice.

**Identity.** The {players['raw_labels']} player labels become {players['base_labels']} distinct strings after removing franchise suffixes for comparison. Neither count identifies the number of people. Mohammad Irfan appears with different franchise histories. Preserve both labels and compare career spans before linking. For W01, the relevant batting total belongs to the opponent in the same innings. Only {f['performance_links']['W01']['one_target']} of {f['performance_links']['W01']['rows']} records have one matching target.

**Validation limits.** The {len(rel['validation'])} cricket checks reported {errors} exceptions among eligible records. For example, only {keeper} of the {quality_by_id['F02']['rows']} wicketkeeping rows have numeric Dis, Ct and St together. The equality check applies only to those rows. Passing checks cannot establish complete scorecards.

## 3. Reconstructing coverage

Use the calendar date, exact ground and alphabetically sorted pair of team labels as a provisional key. Remove the leading `v ` from Opposition only for comparison. Without a match ID or start time, the key could collide. On 11 March 2023 in Rawalpindi, the records for Sultans 262/3 and Gladiators 253/8 describe two perspectives on one candidate fixture.

- **{f['team_innings']} innings** = {one} single entries + 2 × {two} paired entries.
- **{f['team_keys']} team-list keys** = {one} single entries + {two} pairs.
- **{f['all_dated_keys']} keys across all dated lists** = {f['team_keys']} team-list keys + {f['other_keys']} present only in B01, B04 or W01. Those additional keys lack a linked team result.

{coverage_table(f, sample)}

Rows group by calendar year. Counts measure the scope of the source lists. A year filter cannot recover a season from a career Span.

**Unresolved team totals.** T03 reports {teams['ordinary_wins']} ordinary wins and {teams['tie_wins']} tie-break wins, giving {teams['ordinary_wins'] + teams['tie_wins']} combined. The last L01 step sums to {teams['timeline_total']}. {differences} L01 has no date, opponent or ground to establish the cause. Keep both values with their sources. Never add cumulative steps or allocate tie-breaks to fixtures by row number.

## 4. What the application may report

| Capability | Evidence | Boundary |
| --- | --- | --- |
| Career batting and bowling · SUPPORTED | B02 Player, Span, Runs, Ave, SR, BF and W02 Player, Span, Wkts, Balls, Econ | Rank within the named list and show the recorded span. |
| Team comparison · SUPPORTED | T03 Team, Span, Mat, Won, Lost, Tie+W, Tie+L and NR | Separate ordinary wins from tie-break wins. |
| Overview, trends and explorer · PARTIAL | B01, B04, W01, T01 and T02 Match Date, Ground, Team and Opposition | Filter dated lists by year, ground or either team. Show missing innings explicitly. |
| Profiles and consistency · PARTIAL | B01/B04 Runs, W01 Wkts, F01 Ct and F02 Dis | Compare like records. Selected highs cannot describe typical form or delivery-level head-to-heads. |
| Conditions · PARTIAL | T01/T02 Inns, RR, Overs and Score | Toss choice, extras and a complete ball history are missing. |
| Reconciled wins · UNCERTAIN | T03 Won plus Tie+W versus the last L01 city counts | Preserve the discrepancy and avoid claiming a definitive Quetta figure. |
| Full season totals and general prediction · MISSING | Ranked summaries and outcome-selected team lists | No complete schedule, season key or verified final outcome for every fixture. |

## 5. Pre-toss prediction decision

T02 scores run from {scope['lower_scores'][0]} to {scope['lower_scores'][1]} and T01 scores from {scope['upper_scores'][0]} to {scope['upper_scores'][1]}. A game ending 180 to 175 would be absent from both lists because both scores fall in the {gap[0]}–{gap[1]} gap. Entry into the sample depends on what happens during play. Chronological evaluation cannot remove this selection bias.

A `won` row identifies the team and a `lost` row identifies its opponent. Require agreement where two rows exist. Among the {all_rows['labels']} provisional labels, {all_rows['from_one_innings']} rely on a single perspective and {all_rows['from_two_innings']} have two. Exclude the {sample['excluded']['tied']} unresolved ties. Assign A and B by short team name in alphabetical order before inspecting results.

| Proposed window | Labels | A wins | B wins | Both innings visible |
| --- | ---: | ---: | ---: | ---: |
| Earlier · {early['first']} to {early['last']} | {early['labels']} | {early['side_a']} | {early['side_b']} | {early['from_two_innings']} ({100*early['from_two_innings']/early['labels']:.1f}%) |
| Later · {late['first']} to {late['last']} | {late['labels']} | {late['side_a']} | {late['side_b']} | {late['from_two_innings']} ({100*late['from_two_innings']/late['labels']:.1f}%) |

The proposed {sample['cutoff']} boundary reserves the last two observed calendar years. The proportion with both innings visible changes between windows. One changed decision shifts later accuracy by about {sample['points_per_later_case']} percentage points. These counts measure availability only.

If approved, compare a most-frequent baseline and Random Forest on the same selected cases. Use team identities, with ground only if confirmed before the toss. Use dates for ordering and keep whole dates together. Fit preprocessing on earlier cases only. Exclude scores, innings order, outcomes, list membership, career aggregates, timeline counts and form derived from incomplete records. Report accuracy, precision, recall, F1, a confusion matrix and error analysis. No model has been fitted.

General evaluation would require a complete fixture list with stable IDs, dates, season, participants known before play, result status and confirmed winners including tie resolution. The assigned archive remains the sole dataset.

**Question for the instructor.** May I use the selected cases for a clearly labelled classroom comparison and explain why they cannot support a general PSL win probability?

## 6. Instructor requirements and remaining work

| ID | Audit evidence | Remaining work |
| --- | --- | --- |
| R1 · Data | Source, types, markers, overlaps and candidate keys checked | Define cleaning rules, record exclusions and compare before and after counts. |
| R2 · EDA | {len(scope['chart_plan'])} chart questions mapped to headers | Produce Matplotlib and Seaborn figures with sample sizes and findings. |
| R3 · Dashboard | Page and filter scopes reviewed | Implement live React and Recharts views through FastAPI. |
| R4 · Model | Provisional labels and time windows counted | Resolve scope before training and evaluation. |
| R5 · Prediction | Reliability limits identified | Keep general predictions unavailable. Explain any approved demonstration and feature importance. |
| R6 · Assistant | Dataset documentation supports scope questions | Route exact statistics to validated queries. Retrieve reviewed documents for rules with citations. |
| R7 · Integration | Audit checks are reproducible | Test APIs and workflows, package with Docker and document deployment. |
| R8 · Git | Source manifest, local task board and exclusion rules | Review the feature branch before staging. |
| R9 · Documentation | Audit and reproduction steps available | Add the final report, screenshots, evaluation and release evidence later. |

## Reproduction and evidence

From the project root, use the existing Python environment and run `python -m analysis.compile_audit --check`. The command checks the manifest, recomputes the four earlier analyses, compares all eight supporting files, checks the arithmetic above and verifies this report. The raw files remain local.

| Repository evidence | Use |
| --- | --- |
| `docs/dataset_manifest.json` | Expected file paths, SHA-256 values and record definitions |
| `reports/dataset_schema.md` and `reports/schema_inventory.json` | Headers, types, examples and shapes |
| `reports/data_quality.md` and `reports/data_quality.json` | Marker rates by field and exact duplicates |
| `reports/relationships.md` and `reports/relationships.json` | Identity checks, provisional links, dates and validation denominators |
| `reports/feasibility.md` and `reports/feasibility.json` | Dashboard, model and assistant boundaries |
"""
