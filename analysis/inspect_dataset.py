"""Step 02.2. Inspect raw CSV headers, dimensions, types and example records."""
import argparse
import csv
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path

import pandas as pd

from scripts.setup_dataset import RAW, ROOT, check_files, load_manifest, plain_path, require

REPORTS = ROOT / "reports"


def inspect_csv(blob):
    """Use two views. One preserves literals. The other probes pandas type inference."""
    text = blob.decode("utf-8-sig")
    rows = list(csv.reader(StringIO(text, newline=""), strict=True))
    require(len(rows) >= 2 and rows[0], "Expected a header and data")
    header = rows[0]
    require(all(len(row) == len(header) for row in rows[1:]), "Inconsistent CSV row width")
    options = dict(encoding="utf-8-sig", na_filter=False, skip_blank_lines=False)
    raw = pd.read_csv(BytesIO(blob), dtype=str, **options)
    probe = pd.read_csv(BytesIO(blob), **options)
    require(raw.shape == probe.shape == (len(rows) - 1, len(header)), "CSV shape mismatch")
    require(raw.to_numpy().tolist() == rows[1:], "A source literal changed during parsing")
    fields = []
    for position, source_name in enumerate(header):
        dtype = probe.dtypes.iloc[position]
        if pd.api.types.is_integer_dtype(dtype):
            category = "integer"
        elif pd.api.types.is_float_dtype(dtype):
            category = "float"
        else:
            category = "text"
        fields.append({
            "position": position + 1, "source_header": source_name,
            "pandas_header": str(raw.columns[position]), "inferred_family": category,
        })
    return {"encoding": "UTF-8 with BOM" if blob.startswith(b"\xef\xbb\xbf") else "UTF-8",
            "rows": len(raw), "columns": len(header), "fields": fields,
            "sample_rows": raw.head(2).to_numpy().tolist()}


def inventory(root, manifest):
    files = manifest["files"]
    check_files(root, files)
    tables = []
    for record in files:
        path = root / record["path"]
        try:
            blob = path.read_bytes()
            require(sha256(blob).hexdigest() == record["sha256"], "Source changed during read")
            tables.append({**record, **inspect_csv(blob)})
        except (csv.Error, ValueError, OSError) as exc:
            raise ValueError(f"{record['path']}: {exc}") from exc
    check_files(root, files)
    return {
        "source": manifest["source"], "archive_sha256": manifest["archive_sha256"],
        "table_count": len(tables), "row_count": sum(t["rows"] for t in tables),
        "column_positions": sum(t["columns"] for t in tables), "tables": tables,
    }


def literal(value):
    return "`" + value.replace("|", r"\|").replace("\n", " ") + "`" if value else "*(empty)*"


def render(info):
    lines = [
        "# CricketIQ | PSL dataset schema", "",
        "Step 02.2 · Introduction to Data Science · Dr. Muhammad Nadeem Majeed", "",
        f"**{info['table_count']} CSV files** · **{info['row_count']:,} rows across different record types**"
        f" · **{info['column_positions']} column positions**", "",
        f"[Assigned Kaggle dataset]({info['source']}) · Muhammad Khalid", "",
        "A match can have several innings records, and a single career record can span many matches. "
        "The combined row count cannot be used as a match count. Repeated column names count once per table.", "",
        "## File inventory", "",
        "| ID | CSV | Rows | Columns | What one row represents |",
        "| --- | --- | ---: | ---: | --- |",
    ]
    for t in info["tables"]:
        lines.append(f"| {t['id']} | {Path(t['path']).name} | {t['rows']:,} | {t['columns']} | {t['grain']} |")
    lines.extend([
        "", "## Reading the field tables", "",
        "The two examples in each field table follow the first two source records in file order. "
        "They preserve stars, dashes, leading zeros and decimal precision. "
        "The source header column gives the exact CSV label. Pandas assigns a name to an empty header.", "",
        "The type column groups pandas inference into integer, float or text. "
        "A separate text read preserves the evidence. Every source cell was compared to the standard CSV reader. "
        "Both reads retained literal tokens.", "",
        "- **Batting.** A score such as `145*` has a marker that would be lost if forced to an integer. "
        "The same `Runs` heading may describe a career, one batting innings or runs charged to a bowler.",
        "- **Bowling.** Pandas may infer a float for `Overs`. Cricket records the complete overs and then "
        "the remaining balls. For instance, `328.5` represents 328 overs plus five balls.",
        "- **Teams.** An innings score such as `262/3` has two components. A career `Span` cannot be used as a single season.",
        "- **Timeline.** The first source header is empty. Its values are numbered steps. "
        "The six city columns are cumulative counts, so adding the rows would repeatedly count wins.", "",
        "This inspection assigns no replacement values, removes no records and creates no player or match IDs. "
        "The reported types are parsing observations. Each table needs its own interpretation.",
    ])
    for t in info["tables"]:
        lines.extend([
            "", f"## {t['id']} · {Path(t['path']).stem}", "",
            f"{t['grain']}. **{t['rows']} rows × {t['columns']} columns** · {t['encoding']}", "",
            f"`data/raw/{t['path']}`", "",
            "| # | Source header | Pandas header | Inferred type | Record 1 | Record 2 |",
            "| ---: | --- | --- | --- | --- | --- |",
        ])
        for i, field in enumerate(t["fields"]):
            examples = [literal(row[i]) for row in t["sample_rows"]]
            lines.append(f"| {i+1} | {literal(field['source_header'])} | {literal(field['pandas_header'])} "
                         f"| {field['inferred_family']} | {' | '.join(examples)} |")
    lines.extend([
        "", "## Reproduction", "",
        "From the project root, run `python -m scripts.setup_dataset` to verify the assigned files, "
        "then `python -m analysis.inspect_dataset --check` to recompute the schema and compare it with both reports. "
        "Use the project's Python interpreter. Use `--write` to create absent reports. Conflicting files are preserved.", "",
        f"**Archive SHA-256**  \n`{info['archive_sha256']}`",
    ])
    return "\n".join(lines).replace("  \n", "\n\n") + "\n"


def reports(info, target, write=False):
    plain_path(target)
    outputs = {
        target / "dataset_schema.md": render(info),
        target / "schema_inventory.json": json.dumps(info, indent=2, ensure_ascii=False) + "\n",
    }
    for file, content in outputs.items():
        plain_path(file)
        if file.exists():
            require(file.read_text(encoding="utf-8-sig") == content, f"Report differs. Review {file}")
        else:
            require(write, f"Missing {file.name}. Run with --write to create it.")
    if write:
        target.mkdir(exist_ok=True)
        for file, content in outputs.items():
            if not file.exists():
                with file.open("x", encoding="utf-8", newline="\n") as output:
                    output.write(content)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="Create missing reports")
    mode.add_argument("--check", action="store_true", help="Compare with stored reports")
    args = parser.parse_args()
    info = inventory(RAW, load_manifest())
    for table in info["tables"]:
        print(f"{table['id']} {table['rows']:3} x {table['columns']:2}  {Path(table['path']).name}")
    print(f"Files: {info['table_count']}, mixed rows: {info['row_count']}, "
          f"column positions: {info['column_positions']}")
    if args.write or args.check:
        reports(info, REPORTS, write=args.write)
        print("PASS: dataset_schema.md and schema_inventory.json match the original records.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, csv.Error) as exc:
        raise SystemExit(f"Inspection stopped: {exc}") from exc
