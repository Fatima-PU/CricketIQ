"""Check the Step 03.2 field plan against the assigned source and Step 02 evidence."""
import argparse
from collections import Counter
from hashlib import sha256
import json

from analysis.audit_quality import read_table
from analysis.cleaning_rules import CITY, CLUBS, FIELDS, REASONS, SHORT, ZERO_CANDIDATES, dash_reason
from analysis.compile_audit import REPORTS, compile_report, save_or_check
from scripts.setup_dataset import RAW, ROOT, check_files, load_manifest, require

DICTIONARY = ROOT / "docs" / "DATA_DICTIONARY.md"


def examine(code, frame):
    fields = FIELDS[code]
    require(list(frame.columns) == list(fields), f"{code}: header or order changed")
    require(len({f.name for f in fields.values()}) == len(fields), f"{code}: target name collision")
    stats = {field: Counter() for field in fields}
    for number, row in enumerate(frame.to_dict("records"), 1):
        for key, value in row.items():
            require(isinstance(value, str) and value.strip(), f"{code} #{number}: empty {key}")
            if value == "-":
                stats[key][dash_reason(code, key, row)] += 1
        if "Opposition" in row:
            other = row["Opposition"].removeprefix("v ")
            require(row["Team"] in SHORT and other in SHORT and other != row["Team"]
                    and row["Opposition"] == "v " + other, f"{code} #{number}: review team aliases")
        if code == "F02" and all(row[k].isdecimal() for k in ("Dis", "Ct", "St")):
            require(int(row["Dis"]) == int(row["Ct"]) + int(row["St"]),
                    f"F02 #{number}: review the dismissal identity")
    if code == "T03":
        require(sorted(frame["Team"]) == sorted(CLUBS), "Review franchise names")
    return stats


def collect():
    manifest = load_manifest()
    # Validate all eight upstream reports and the consolidated report, without rewriting them.
    audit = compile_report(RAW, manifest, REPORTS)
    save_or_check(audit, REPORTS / "data_audit.md")
    quality = json.loads((REPORTS / "data_quality.json").read_text(encoding="utf-8-sig"))
    tables = {t["id"]: t for t in quality["tables"]}
    require(set(tables) == set(FIELDS), "Review source IDs")
    stats, totals = {}, Counter()
    for code, table in tables.items():
        blob = (RAW / table["path"]).read_bytes()
        require(sha256(blob).hexdigest() == table["sha256"], f"{code}: source changed")
        frame = read_table(blob)
        stats[code] = examine(code, frame)
        expected = {field["header"]: field["counts"]["dash"] for field in table["fields"]}
        found = {key: sum(counter.values()) for key, counter in stats[code].items()}
        require(found == expected, f"{code}: dash counts differ from the audit")
        for counter in stats[code].values():
            totals.update(counter)
    check_files(RAW, manifest["files"])
    require(sum(totals.values()) == quality["totals"]["counts"]["dash"], "Review the dash total")
    return quality, stats, totals


def render(quality, stats, totals):
    sizes = quality["totals"]
    possible = sum(totals[key] for key in ZERO_CANDIDATES)
    lines = [
        "# CricketIQ data dictionary and cleaning rules", "",
        "**Step 03.3 · Processed tables v1.** Each source ID maps to its own CSV in `data/processed/v1/`. "
        "See the [reconciliation](../reports/cleaning.md). Reproduce this dictionary with "
        "`python -m analysis.plan_cleaning --check` from the project root.", "",
        f"**{sizes['files']} tables · {sizes['rows']:,} mixed records · {sizes['columns']} column positions.** "
        "These include career spans, selected innings and cumulative steps. "
        "The row count cannot be used as a match count.", "",
        "See the [source and license](DATA_SOURCE.md), [dataset audit](../reports/data_audit.md), "
        "[quality report](../reports/data_quality.md) and [relationship checks](../reports/relationships.md).", "",
        "## 1. How to interpret a dash", "",
        f"Across {sizes['cells']:,} cells, {sizes['counts']['blank']} were blank. "
        f"There are {sum(totals.values())} literal dashes across {sizes['columns_with_dash']} fields "
        f"and {sizes['rows_with_dash']} rows. Each cell is counted once. The counts include overlaps "
        "between source lists.", "",
        "| Evidence | Cells | Rule used in v1 |", "| --- | ---: | --- |",
    ]
    for key, meaning in REASONS.items():
        lines.append(f"| `{key}` | {totals[key]} | {meaning} |")
    lines += [
        "", f"Only {possible} cells have evidence consistent with zero under the rules below. "
        "These are candidates for review. This step changes no source value.", "",
        "- Preserve the source token. In a typed copy, leave a dash null and record its reason. "
        "If a later metric uses an inferred zero, keep it separately labelled and report its count.",
        "- A highest score of `49*` precludes a fifty or a hundred. A score of `115` alone cannot "
        "establish how many 50–99 innings the player had. Use the same reported career span.",
        "- Best figures of `4/17` rule out a five-wicket haul. A five-wicket best cannot settle "
        "the number of exactly four-wicket innings.",
        "- In F02, if `Dis = Ct + St` and one known component already equals the total, "
        "the remaining component is a zero candidate. If all three are dashes, none is established.",
        "- Leave uncertain counts, missing rates and best-performance text unresolved. "
        "A rounded average alone cannot establish a missing not-out count. Do not impute a mean.",
        "", "## 2. Identity, notation and validation", "",
        "- Use the archive hash, table ID and one-based data row number (header excluded) for lineage. "
        "Preserve original columns or provide a reversible reference to the source row. "
        "Keep all rows until a specific exclusion is documented with its reason and count.",
        "- Use nullable integers and decimals. Rates and averages retain the published precision in "
        "the raw text. Flag invalid tokens instead of silently coercing them. "
        "Use ISO calendar dates. Keep a career span separate from season and year filters.",
        "- Keep `145*` as the original score with `runs = 145` and `star_present = true`. "
        "An absent star alone does not prove a dismissal. Keep the 17 star-only differences for review.",
        "- Convert `328.5` overs to `328 × 6 + 5 = 1,973` legal balls. Reject a final digit above 5. "
        "For `262/3` record 262 runs and three wickets. A bare `59` leaves wickets unknown.",
        "- Keep the complete player label and any franchise suffix. A shortened name is only a search aid. "
        "Keep the two coded labels for Mohammad Irfan separate. Do not allocate career totals to each team.",
        "- Build provisional fixture keys from date, ground and the sorted team pair. "
        "For team innings include the batting team and innings number. For player performances "
        "include the player and side. Check candidate uniqueness and report collisions and unmatched rows.",
        "- B01 and B04 have 44 candidate pairs. Keep both lists for their own rankings. "
        "For B02 and B03, compare full player label and span, then validate a one-to-one match "
        "before using shared fields. Do not add overlapping career runs. "
        "Match W01 to the opposing batting side in the same innings.",
        "- Preserve T03 ordinary wins and tie-break wins separately. L01 is cumulative. "
        "Never sum timeline steps, join them to fixtures by order or resolve the Quetta totals "
        "(44 in T03 and 43 in L01) by overwriting one source.",
        "", "## 3. Team aliases", "",
        "Match only the following observed labels. Remove a single leading `v ` for opponent lookup. "
        "Keep unknown labels for review.", "",
        "| Timeline city | Short team | Full team |", "| --- | --- | --- |",
    ]
    for city, full in CITY.items():
        lines.append(f"| {city} | {full.split()[1]} | {full} |")
    lines += [
        "", "## 4. Source columns and cleaned fields", "",
        "The last column counts reasons for dash cells only. A zero dash count does not mean "
        "the field value is zero. The source order follows the manifest.",
    ]
    for table in quality["tables"]:
        code = table["id"]
        filename = table["path"].rsplit("/", 1)[-1]
        lines += ["", f"### {code} · {filename}", "", f"{table['grain']}. "
                  f"The source contains {table['rows']} rows.", "",
                  "| Source header | Output field | Type | Definition | Dash evidence |",
                  "| --- | --- | --- | --- | --- |"]
        for field, spec in FIELDS[code].items():
            heading = f"`{field}`" if field else "*(empty header)*"
            counts = stats[code][field]
            note = ", ".join(f"{key} ({counts[key]})" for key in REASONS if counts[key]) or "0"
            lines.append(f"| {heading} | `{spec.name}` | {spec.dtype} | {spec.meaning} | {note} |")
    lines += [
        "", "## 5. Additional columns in v1", "",
        "Use `analysis.clean_dataset.load_table` with a table ID to restore nullable types and dates. "
        "An empty CSV field represents null. `manifest.json` records the input archive, output types, "
        "hashes and row counts. Keep raw and processed files outside Git.", "",
        "| Tables | Output columns | Interpretation |", "| --- | --- | --- |",
        "| All | `source_table`, `source_row` | Table ID and integer row number starting at 1 after the header. |",
        "| Player lists | `player_display`, `franchise_codes`, `review_identity` | Search label, optional suffix and flag for multiple coded histories. Use full labels for evidence. |",
        "| Dated lists | `team`, `opponent`, `fixture_key` | Exact franchise labels and a provisional key from ISO date, ground and a sorted pair of full team names. |",
        "| T03 | `team` | Verified full franchise label. |",
        "| Span lists | `start_year`, `end_year` | Integer inclusive bounds only. |",
        "| B01, B04 | `runs`, `star_present` | Batting runs and a boolean recording a visible star. |",
        "| B02, B03 | `highest_runs`, `high_score_star_present` | Highest score and its star marker. |",
        "| W01, W02, T01, T02 | `legal_balls` | Integer number of legal deliveries. |",
        "| W02 | `best_wickets`, `best_runs_conceded` | Integer parts of best bowling figures. |",
        "| F02 | `max_dismissals`, `catches_at_max`, `stumpings_at_max` | Nullable integer components of the same best innings. |",
        "| T01, T02 | `team_runs`, `wickets_lost` | Team runs and explicit wickets. Bare totals have unknown wickets. |",
        "| L01 | `step_number` | Cumulative step order. No fixture identity is inferred. |",
        "", "## 6. Evidence for missing tokens", "",
        "Each `dash_evidence.csv` row identifies one dash by `source_table`, `source_row` and "
        "`source_header`. `clean_field` names the nullable column. `token` retains the source literal. "
        "`reason` is defined in section 1. `zero_candidate` is a review flag only. "
        "A row may have several markers. Aggregate markers by record before joining to avoid multiplying rows.",
    ]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="Create the dictionary if missing")
    mode.add_argument("--check", action="store_true", help="Verify the dictionary without writes (default)")
    args = parser.parse_args()
    quality, stats, totals = collect()
    result = render(quality, stats, totals)
    save_or_check(result, DICTIONARY, args.write)
    sizes = quality["totals"]
    possible = sum(totals[key] for key in ZERO_CANDIDATES)
    print(f"PASS: {sizes['files']} tables | {sizes['rows']} source rows | {sizes['columns']} field mappings")
    print(f"Dashes: {sum(totals.values())} | Minutes unknown: {totals['minutes']} | "
          f"Zero candidates: {possible} | Other unresolved: {totals['unresolved']}")
    print("PASS: docs/DATA_DICTIONARY.md agrees with the source files and Step 02 reports.")
    print("No values replaced. No processed tables written.")


if __name__ == "__main__":
    main()
