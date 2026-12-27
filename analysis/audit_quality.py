"""CricketIQ Step 02.3. Report missing-value indicators and repeated CSV records."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from io import StringIO
from itertools import combinations
import json
from pathlib import Path

import pandas as pd

from scripts.setup_dataset import RAW, ROOT, check_files, load_manifest, plain_path, require

REPORTS = ROOT / "reports"
OTHER_MARKERS = {"?", "--", "–", "—", "na", "n/a", "n.a.", "nan", "null", "none", "nil", "<na>"}
COUNTS = ("empty", "space_only", "blank", "dash", "other_marker", "edge_space", "repeated_space")


def percent(count, total):
    """Percentages use the underlying count, never a mean of column percentages."""
    return round(100 * count / total, 4) if total else None


def read_table(blob):
    """Keep the original headers and literal strings. In particular, retain 'NA' and '-'."""
    records = csv.reader(StringIO(blob.decode("utf-8-sig"), newline=""), strict=True)
    headers = next(records, [])
    rows = list(records)
    require(headers and rows, "A CSV must have a header and data rows.")
    require(all(len(row) == len(headers) for row in rows), "CSV row width differs from header.")
    return pd.DataFrame(rows, columns=headers, dtype=object)


def summarize_counts(items, denominator):
    counts = {key: sum(entry["counts"][key] for entry in items) for key in COUNTS}
    return {"counts": counts, "pct": {key: percent(v, denominator) for key, v in counts.items()}}


def inspect_column(series, position):
    # Only the diagnostic comparison uses trimmed text. The DataFrame stays unchanged.
    trimmed = series.str.strip()
    blank = trimmed.eq("")
    flags = {
        "empty": series.eq(""),
        "space_only": blank & series.ne(""),
        "blank": blank,
        "dash": trimmed.eq("-"),
        "other_marker": trimmed.str.casefold().isin(OTHER_MARKERS),
        "edge_space": ~blank & series.ne(trimmed),
        "repeated_space": trimmed.str.contains(r"\s{2,}", regex=True),
    }
    counts = {key: int(mask.sum()) for key, mask in flags.items()}
    return {
        "position": position, "header": series.name,
        "counts": counts, "pct": {k: percent(n, len(series)) for k, n in counts.items()},
        "other_tokens": dict(sorted(Counter(trimmed[flags["other_marker"]]).items())),
    }


def inspect_table(frame, record):
    fields = [inspect_column(frame.iloc[:, i], i + 1) for i in range(frame.shape[1])]
    rows = len(frame)
    extras = int(frame.duplicated(keep="first").sum())
    participating = int(frame.duplicated(keep=False).sum())
    dash_rows = int(frame.apply(lambda s: s.str.strip().eq("-")).any(axis=1).sum())
    return {
        **record, "rows": rows, "columns": len(fields), "cells": int(frame.size),
        **summarize_counts(fields, frame.size),
        "rows_with_dash": dash_rows, "rows_with_dash_pct": percent(dash_rows, rows),
        "exact_duplicate_extras": extras, "exact_duplicate_pct": percent(extras, rows),
        "records_in_duplicate_groups": participating, "duplicate_groups": participating - extras,
        "fields": fields,
    }


def exact_overlaps(frames):
    """Count distinct shared row values only for files with identical ordered headers."""
    checks = []
    for (left, a), (right, b) in combinations(frames.items(), 2):
        if list(a.columns) != list(b.columns):
            continue
        first_a, first_b = {}, {}
        for frame, first in ((a, first_a), (b, first_b)):
            for n, row in enumerate(frame.itertuples(index=False, name=None), 1):
                first.setdefault(row, n)
        matches = [(n, first_b[row]) for row, n in first_a.items() if row in first_b]
        checks.append({"left": left, "right": right, "shared_distinct_rows": len(matches),
                       "first_record_pairs": [list(pair) for pair in matches]})
    return checks


def audit(root, manifest):
    records = manifest["files"]
    check_files(root, records)
    frames, tables = {}, []
    for record in records:
        path = root / record["path"]
        try:
            blob = path.read_bytes()
            require(sha256(blob).hexdigest() == record["sha256"], "Source changed during read")
            frame = read_table(blob)
            frames[record["id"]] = frame
            tables.append(inspect_table(frame, record))
        except (ValueError, OSError, csv.Error) as error:
            raise ValueError(f"{record['path']}: {error}") from error
    cells = sum(t["cells"] for t in tables)
    rows = sum(t["rows"] for t in tables)
    totals = {"files": len(tables), "cells": cells, "rows": rows,
              "columns": sum(t["columns"] for t in tables),
              "columns_with_dash": sum(f["counts"]["dash"] > 0 for t in tables for f in t["fields"]),
              **summarize_counts(tables, cells)}
    for key in ("rows_with_dash", "exact_duplicate_extras", "records_in_duplicate_groups", "duplicate_groups"):
        totals[key] = sum(t[key] for t in tables)
    totals["rows_with_dash_pct"] = percent(totals["rows_with_dash"], rows)
    totals["exact_duplicate_pct"] = percent(totals["exact_duplicate_extras"], rows)
    pairs = exact_overlaps(frames)
    check_files(root, records)
    return {"source": manifest["source"], "archive_sha256": manifest["archive_sha256"],
            "other_marker_list": sorted(OTHER_MARKERS), "totals": totals,
            "same_header_pairs": pairs, "tables": tables}


def render(info):
    total = info["totals"]
    counts = total["counts"]
    lines = [
        "# CricketIQ | Missing values and duplicate records", "",
        "Step 02.3 · Introduction to Data Science · Dr. Muhammad Nadeem Majeed", "",
        f"Source · [Pakistan Super League Datasets]({info['source']}) · Muhammad Khalid", "",
        f"The {total['files']} CSVs contain **{total['cells']:,} data cells** across "
        f"{total['rows']:,} records and {total['columns']} column positions. Headers are excluded. "
        "The records mix careers, individual performances, team totals and cumulative counts.", "",
        "## Findings", "",
        "| Check | Result | Interpretation |", "| --- | ---: | --- |",
        f"| Blank cells | {counts['blank']:,} ({total['pct']['blank']:.2f}%) | "
        f"{counts['empty']} empty strings and {counts['space_only']} whitespace-only cells |",
        f"| Single dashes | {counts['dash']:,} ({total['pct']['dash']:.2f}%) | "
        f"Found in {total['columns_with_dash']} column positions. Their meaning depends on the field. |",
        f"| Rows containing a dash | {total['rows_with_dash']:,} ({total['rows_with_dash_pct']:.2f}%) | "
        "A row with several dashes counts once. |",
        f"| Other possible missing markers | {counts['other_marker']} | Exact token list below |",
        f"| Nonblank cells with outer whitespace | {counts['edge_space']} | Leading or trailing whitespace |",
        f"| Cells with repeated internal whitespace | {counts['repeated_space']} | Two or more adjacent whitespace characters |",
        f"| Repeated rows within a file | {total['exact_duplicate_extras']} | Additional occurrences after the first |",
        "", "**Why the distinction matters.** A blank is observable. A dash can represent an unreported measurement "
        "or a count convention. Treating every dash as zero could turn an unreported batting duration into zero minutes. "
        "Treating all dashes as missing could also discard valid career records. Keep the original markers for review.", "",
        "## Results by file", "",
        "Divide the dash count by all data cells in that file to get its dash percentage. Each affected row counts once.", "",
        "| ID | File | Rows | Cells | Blanks | Dashes | Dash % | Rows with a dash | Extra copies |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for table in info["tables"]:
        n = table["counts"]
        lines.append(f"| {table['id']} | {Path(table['path']).name} | {table['rows']} | "
                     f"{table['cells']:,} | {n['blank']} | {n['dash']} | {table['pct']['dash']:.2f}% | "
                     f"{table['rows_with_dash']} | {table['exact_duplicate_extras']} |")
    lines.extend([
        "", "## Fields requiring interpretation", "",
        "Each denominator is the number of records in that table. A column named `0` is a source header. "
        "The list below is limited to columns with a blank or marker. The JSON inventory includes every column.", "",
        "| ID | Field | Rows | Blank count | Blank % | Dash count | Dash % | Other markers |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ])
    for table in info["tables"]:
        for field in table["fields"]:
            c, rates = field["counts"], field["pct"]
            if c["blank"] + c["dash"] + c["other_marker"]:
                lines.append(f"| {table['id']} | `{field['header']}` | {table['rows']} | {c['blank']} | "
                             f"{rates['blank']:.2f}% | {c['dash']} | {rates['dash']:.2f}% | {c['other_marker']} |")
    lines.extend([
        "", "The `Mins` field records duration. Fields such as `100`, `Mdns` and `St` record counts. "
        "Review the conventions for each field before deciding how to interpret its dashes. "
        "A rate or average may also have an undefined denominator.", "",
        "## Duplicate checks", "",
        "Within a file, equality requires every original field to match exactly. Case, spaces, leading zeros and stars matter. "
        "Across files, the check compares only tables with the same ordered headers. It counts a distinct shared record once "
        "even if it appears multiple times in one list.", "",
        "| File pair | Distinct shared rows | First example by data record |",
        "| --- | ---: | --- |",
    ])
    for pair in info["same_header_pairs"]:
        a, b = pair["left"], pair["right"]
        nums = pair["first_record_pairs"]
        sample = f"{a} record {nums[0][0]} and {b} record {nums[0][1]}" if nums else "None"
        lines.append(f"| {a} and {b} | {pair['shared_distinct_rows']} | {sample} |")
    markers = ", ".join(f"`{value}`" for value in info["other_marker_list"])
    lines.extend([
        "", "Record numbers start at 1 after the header. A performance can qualify for two different rankings. "
        "Keep both sources. Do not sum overlapping leaderboards to estimate distinct innings. "
        "This test does not identify records with different columns or differently recorded values.", "",
        "## How to reproduce", "",
        "1. Run `python -m scripts.setup_dataset` with the project interpreter to verify the raw files.",
        "2. Run `python -m analysis.audit_quality --check` to recompute the report and JSON inventory.",
        "3. Use `python -m analysis.audit_quality --write` only to generate missing outputs. Existing differences stop the command.", "",
        "The profiler compares stripped, case-folded text with the following review list. Only a standalone hyphen "
        "counts in the single-dash category. A hyphen inside a date span has no effect.", "", markers, "",
        "Cell percentages use all cells at the stated level. Row percentages use data rows. "
        "Whitespace flags can overlap a marker. Blank counts already include whitespace-only cells. "
        "Raw files are checked against their original SHA-256 values before and after the audit. "
        "No cells were filled, standardized or removed. No records were merged or dropped.", "",
        f"**Original archive SHA-256**\n\n`{info['archive_sha256']}`",
    ])
    return "\n".join(lines) + "\n"


def reports(info, target, write=False):
    plain_path(target)
    outputs = {
        target / "data_quality.md": render(info),
        target / "data_quality.json": json.dumps(info, indent=2, ensure_ascii=False) + "\n",
    }
    for path, content in outputs.items():
        plain_path(path)
        if path.exists():
            require(path.read_text(encoding="utf-8-sig") == content, f"Review conflicting report: {path}")
        else:
            require(write, f"Missing {path.name}. Use --write to generate missing reports.")
    if write:
        target.mkdir(exist_ok=True)
        for path, content in outputs.items():
            if not path.exists():
                with path.open("x", encoding="utf-8", newline="\n") as out:
                    out.write(content)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="Create missing reports")
    mode.add_argument("--check", action="store_true", help="Compare with the stored reports")
    args = parser.parse_args()
    info = audit(RAW, load_manifest())
    total = info["totals"]
    print(f"Files: {total['files']} | Rows: {total['rows']} | Data cells: {total['cells']}")
    print(f"Blanks: {total['counts']['blank']} | Single dashes: {total['counts']['dash']} "
          f"({total['pct']['dash']:.2f}%) | Other markers: {total['counts']['other_marker']}")
    print(f"Within-file exact duplicates after first: {total['exact_duplicate_extras']}")
    for pair in info["same_header_pairs"]:
        print(f"Shared exact rows {pair['left']}/{pair['right']}: {pair['shared_distinct_rows']}")
    if args.write or args.check:
        reports(info, REPORTS, args.write)
        print("PASS: data_quality.md and data_quality.json match the original CSVs.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, csv.Error) as exc:
        raise SystemExit(f"Quality inspection stopped: {exc}") from exc
