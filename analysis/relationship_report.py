"""Readable and machine-readable outputs for the Step 02.4 audit."""
import json

from scripts.setup_dataset import plain_path, require


def render(info):
    b, f, p, t = (info[k] for k in ("batting", "fixtures", "players", "teams"))
    summary = t["ordinary_wins"] + t["tie_wins"]
    outcomes = f["outcomes"]
    years = list(f["calendar_years"])
    lines = [
        "# CricketIQ | Relationships between PSL records", "",
        "Step 02.4 · Introduction to Data Science · Dr. Muhammad Nadeem Majeed", "",
        f"[Assigned Kaggle dataset]({info['source']}) · Muhammad Khalid · 12 CSV files", "",
        "## What can be linked?", "",
        "| Records | Observed relationship | How to use it |", "| --- | --- | --- |",
        f"| Batting innings | {b['unique_pairs']} candidate pairs, including {b['star_only']} differences in the star marker | Keep both sources and preserve dismissal evidence. |",
        f"| Batting careers | {p['batting_shared_rows']} rows agree across {p['batting_shared_columns']} shared columns | Compare the shared rows once when counting career runs. |",
        f"| Team innings | {f['team_innings']} innings produce {f['team_keys']} possible fixtures | Count the groups only as a coverage diagnostic. |",
        f"| Cumulative wins | The final timeline row sums to {t['timeline_total']}. The team summary gives {summary} with tie-break wins. | Show the discrepancy and keep the two series separate. |", "",
        "All links below are diagnostic. The audit wrote no merged data and assigned no permanent identity. "
        "It preserved the original files and used the same file IDs as the schema report.", "",
        "## 1. Why a player's name is insufficient", "",
        f"Matching B01 (highest scores) to B04 (most sixes in an innings) by player alone produces **{b['name_only_pairs']} row pairs**. "
        "A player can appear on multiple dates. Compare the exact player label, calendar date, ground, team and opponent together.", "",
        "| Comparison | Count |", "| --- | ---: |",
        f"| Candidate keys with one row in each list | {b['unique_pairs']} |",
        f"| All original fields identical | {b['exact']} |",
        f"| Only a trailing star in Runs differs | {b['star_only']} |",
        f"| Other differences among one-to-one pairs | {b['other_difference']} |",
        f"| Shared keys with multiple records on either side | {b['ambiguous_keys']} |", "",
        "**Hand check.** Find CA Ingram at Sharjah on 24 February 2019 for Kings against Gladiators. "
        "B01 gives `127*` and B04 gives `127`. Both records have 59 balls, 12 fours and 8 sixes. "
        "This explains why the exact-match count from Step 02.3 is lower. The missing star in B04 cannot establish that the batter was dismissed.", "",
        "## 2. Player identities and career spans", "",
        f"The player tables contain {p['raw_labels']} distinct source labels. Temporarily removing trailing franchise codes "
        f"produces {p['base_labels']} base labels and {len(p['variant_groups'])} groups with multiple spellings or team suffixes. "
        "Neither number is a verified player count. The full variant list is in the JSON report.", "",
    ]
    for label, names in p["multiple_coded_labels"].items():
        lines.extend([f"**Review {label}.** " + " and ".join(f"`{s}`" for s in names) +
                      " collapse to the same text. Keep these records separate until identity is resolved.", ""])
    lines.extend([
        "For careers, compare the full `Player` label and `Span` first. Check the reported match count independently. "
        "The units for batting innings, fielding innings and bowling innings differ.", "",
        "B02 lists batting runs, B03 batting sixes, W02 bowling wickets, F01 catches and F02 wicketkeeper dismissals.", "",
        "| Tables | Keys unique on both sides | Ambiguous shared keys | Agree on matches |",
        "| --- | ---: | ---: | ---: |",
    ])
    for r in p["career_pairs"]:
        lines.append(f"| {' and '.join(r['tables'])} | {r['unique_keys_in_both']} | {r['ambiguous_keys']} | {r['same_match_count']} |")
    lines.extend([
        "", "Absence from a ranked list leaves that value unknown. Career totals cannot be allocated to individual seasons from a span alone.", "",
        "## 3. A match can have two team rows", "",
        "The provisional match key uses the parsed calendar day, ground and alphabetically ordered team pair. "
        "A leading `v ` is removed from the opponent label for comparison only. There is no stable match ID or start time. "
        "A repeated same-day pairing could therefore collide. The submitted order never determines a winner.", "",
        f"T01 and T02 contain {f['one_innings']} groups with one recorded innings and {f['two_innings']} with two. "
        f"This accounts for {f['one_innings']} + 2 × {f['two_innings']} = {f['team_innings']} innings. "
        f"The number of candidate fixtures is {f['one_innings']} + {f['two_innings']} = **{f['team_keys']}**.", "",
        f"Winner labels are consistent or inferable from one perspective for {outcomes.get('consistent',0)} groups. "
        f"{outcomes.get('tied',0)} groups are tied without a linked tie-break result. "
        f"Other unresolved, contradictory or ambiguous groups total {sum(v for k,v in outcomes.items() if k not in ('consistent','tied'))}.", "",
        "For example, on 11 March 2023 at Rawalpindi, Sultans 262/3 and Gladiators 253/8 have opposite results. "
        "Treat these as two perspectives on one candidate fixture.", "",
        f"Scores in the two lists range from {f['score_ranges']['T02'][0]} to {f['score_ranges']['T02'][1]} "
        f"and {f['score_ranges']['T01'][0]} to {f['score_ranges']['T01'][1]}. "
        "A match with both scores in the gap could be absent. This is a selected set of innings.", "",
        "### Linking individual performances to team innings", "",
        "| Source | Performance rows | Fixture appears in team lists | One matching batting total | Ambiguous targets |",
        "| --- | ---: | ---: | ---: | ---: |",
    ])
    for code, row in f["performance_links"].items():
        lines.append(f"| {code} | {row['rows']} | {row['fixture_visible']} | {row['one_target']} | {row['ambiguous']} |")
    bowl = f["performance_links"]["W01"]
    lines.extend([
        "", "For a batter, look for the same batting team. For a bowler in W01, look for the opponent batting in the stated innings. "
        "On 12 February 2016 at Sharjah, RS Bopara bowled for Kings in innings 2. The corresponding batting total belongs to Qalandars, who scored 151/8.", "",
        f"In {bowl['explicit_wickets']} linked bowling records, the team score explicitly reports wickets lost. "
        f"{bowl['above_team_wickets']} credited wicket counts exceed that figure. "
        f"Across the three performance tables, {sum(r['above_team_runs'] for r in f['performance_links'].values())} "
        "linked individual run counts exceed the relevant team total. Rows without a matching total are left unassigned.", "",
        "## 4. Calendar coverage", "",
        f"The dated records cover {len(years)} calendar years at {len(f['grounds'])} named grounds. "
        f"{sum(r['single_digit_day_rows'] for r in f['tables'].values())} date strings use a single-digit day. "
        "For comparison, `8 Mar 2023` and `08 Mar 2023` are the same calendar day. The data contain no explicit season ID.", "",
        "| List | Rows | Earliest | Latest | Candidate keys | Keys also in T01 or T02 |",
        "| --- | ---: | --- | --- | ---: | ---: |",
    ])
    for code, row in f["tables"].items():
        lines.append(f"| {code} | {row['source_rows']} | {row['first']} | {row['last']} | {row['keys']} | {row['also_in_team_lists']} |")
    lines.extend([
        "", f"The five lists together give {f['all_dated_keys']} provisional keys. "
        f"The player lists contribute {f['other_keys']} beyond the team records. They do not supply fixture winners. "
        "The counts below measure presence in the lists. They cannot establish full-season coverage.", "",
        "| Calendar year | T01 and T02 | All five dated tables |", "| --- | ---: | ---: |",
    ])
    for year, row in f["calendar_years"].items():
        lines.append(f"| {year} | {row['team_list_keys']} | {row['all_dated_keys']} |")
    lines.extend([
        "", "## 5. Team labels and the unresolved win difference", "",
        "Compare the full names in T03 with the short names in the innings lists and city headings in L01. "
        "The difference column uses team summary wins including tie-breaks minus final cumulative wins.", "",
        "| T03 team | Innings label | L01 city | Won + Tie+W | Final L01 row | Difference |",
        "| --- | --- | --- | ---: | ---: | ---: |",
    ])
    for r in t["comparisons"]:
        lines.append(f"| {r['team']} | {r['short']} | {r['city']} | {r['summary']} | {r['timeline']} | {r['difference']} |")
    lines.extend([
        "", f"Unmatched short labels total {len(t['unmatched_short_labels'])}. The {t['step_count']} timeline steps "
        f"have {len(t['bad_steps'])} numbering or increment exceptions. T03 lists {t['ordinary_wins']} ordinary wins "
        f"and {t['tie_wins']} tie-break wins. The Quetta difference remains unexplained. "
        "L01 has no date, opponent or ground. Do not assign its step numbers to fixtures by row order or add cumulative rows.", "",
        "## 6. Cricket value checks", "",
        "These tests check internal consistency. They cannot verify complete coverage or the accuracy of the underlying scorecards.", "",
        "| Check | Records tested | Exceptions |", "| --- | ---: | ---: |",
    ])
    for name, result in info["validation"].items():
        lines.append(f"| {name} | {result['tested']} | {len(result['exceptions'])} |")
    lines.extend([
        "", "Over notation accepts ball digits 0–5. In W02, Wahab Riaz's 328.5 overs represent 328 × 6 + 5 = 1,973 legal balls. "
        "Strike rate uses 100 × batter runs / balls faced. Economy and team run rate use 6 × the relevant runs / legal balls. "
        "The comparison allows an absolute difference of 0.01 for printed precision. Keeper checks require three numeric fields. "
        "Dashes remain untouched. Malformed dates and over strings stop the audit.", "",
        "## Reproduce", "",
        "At the project root run `python -m analysis.audit_relationships --check` with the project interpreter. "
        "Use `--write` only to create missing reports. The check compares the two reports and verifies raw hashes before and after reading.", "",
        f"**Archive SHA-256**\n\n`{info['archive_sha256']}`",
    ])
    return "\n".join(lines) + "\n"


def save_or_check(info, target, write=False):
    plain_path(target)
    outputs = {target / "relationships.md": render(info),
               target / "relationships.json": json.dumps(info, ensure_ascii=False, indent=2) + "\n"}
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
