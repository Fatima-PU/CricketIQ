"""Build and verify the versioned local PSL tables. Default mode is read-only."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

from analysis import cleaning_report, plan_cleaning
from analysis.audit_quality import read_table
from analysis.clean_fields import MARKER_TYPES, ambiguous_names, clean_table, typed
from analysis.cleaning_rules import FIELDS
from analysis.compile_audit import REPORTS, save_or_check
from scripts.setup_dataset import RAW, ROOT, check_files, plain_path, require

OUT = ROOT / "data" / "processed" / "v1"
REPORT = REPORTS / "cleaning.md"


def clean_inputs():
    quality, stats, totals = plan_cleaning.collect()
    save_or_check(plan_cleaning.render(quality, stats, totals), plan_cleaning.DICTIONARY)
    frames = {}
    for table in quality["tables"]:
        blob = (RAW / table["path"]).read_bytes()
        require(sha256(blob).hexdigest() == table["sha256"], "Source changed while reading")
        frames[table["id"]] = read_table(blob)
    ambiguous = ambiguous_names(frames)
    tables, evidence = {}, []
    for code, frame in frames.items():
        result, issues = clean_table(code, frame, ambiguous)
        require(np.array_equal(result.source_row.to_numpy(dtype=int), np.arange(1, len(frame) + 1)),
                f"{code}: source lineage changed")
        tables[code] = result
        evidence.extend(issues)
    markers = typed(evidence, MARKER_TYPES)
    cleaning_report.unique(markers, ["source_table", "source_row", "source_header"], "dash evidence")
    require(Counter(markers.reason) == totals, "Dash evidence differs from Step 03.2")
    rel = json.loads((REPORTS / "relationships.json").read_text(encoding="utf-8-sig"))
    links = cleaning_report.reconcile(tables, rel)
    report = cleaning_report.render(quality, tables, markers, links)
    return quality, tables, markers, report


def literal(value):
    if pd.isna(value):
        return ""
    if isinstance(value, pd.Timestamp):
        return value.date().isoformat()
    return str(value)


def csv_bytes(frame):
    """A fixed encoding and LF terminator keep hashes stable across platforms."""
    buf = StringIO(newline="")
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(frame.columns)
    for row in frame.itertuples(index=False, name=None):
        writer.writerow([literal(value) for value in row])
    return buf.getvalue().encode("utf-8")


def encode(tables, markers, quality):
    outputs = {}
    manifest = dict(version=1, source=quality["source"], archive_sha256=quality["archive_sha256"],
                    null_encoding="empty CSV field", files={})
    for code, table in {**tables, "dash_evidence": markers}.items():
        blob = csv_bytes(table)
        outputs[code + ".csv"] = blob
        types = {k: "date" if pd.api.types.is_datetime64_any_dtype(dtype) else str(dtype)
                 for k, dtype in table.dtypes.items()}
        manifest["files"][code] = dict(rows=len(table), sha256=sha256(blob).hexdigest(), columns=types)
    outputs["manifest.json"] = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode()
    return outputs


def load_table(code, folder=OUT):
    """Restore nullable pandas columns and dates from a previously verified local build."""
    require(code in FIELDS or code == "dash_evidence", "Unknown table ID")
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    require(manifest["version"] == 1, "Unsupported output version")
    meta = manifest["files"][code]
    blob = (folder / (code + ".csv")).read_bytes()
    require(sha256(blob).hexdigest() == meta["sha256"], f"{code}: processed file differs")
    dtypes = {k: v if v != "date" else "string" for k, v in meta["columns"].items()}
    frame = pd.read_csv(BytesIO(blob), dtype=dtypes, keep_default_na=False, na_values=[""])
    require(list(frame.columns) == list(dtypes) and len(frame) == meta["rows"], "Unexpected output shape")
    for k, kind in meta["columns"].items():
        if kind == "date":
            frame[k] = pd.to_datetime(frame[k], format="%Y-%m-%d", errors="raise").astype("datetime64[ns]")
    return frame


def compare(folder, outputs):
    plain_path(folder)
    require(folder.is_dir(), f"Missing {folder}. Run with --write first.")
    require({p.name for p in folder.iterdir()} == set(outputs), f"Unexpected file list in {folder}. Preserved.")
    for name, data in outputs.items():
        path = folder / name
        plain_path(path)
        require(path.is_file() and path.read_bytes() == data, f"Conflicting output preserved at {path}")


def publish(folder, outputs, write):
    """Require identical prior files or publish a complete new directory in one rename."""
    plain_path(folder.parent.parent)
    plain_path(folder.parent)
    plain_path(folder)
    require(folder.parent.is_dir(), "Restore the processed directory first.")
    if folder.exists() or not write:
        compare(folder, outputs)
        return False
    with TemporaryDirectory(prefix=".clean-", dir=folder.parent) as temp:
        stage = Path(temp) / "v1"
        stage.mkdir()
        for name, data in outputs.items():
            with (stage / name).open("xb") as stream:
                stream.write(data)
        compare(stage, outputs)
        require(not folder.exists(), "Output appeared during this run. Review before retrying.")
        stage.rename(folder)
    return True


def run(write=False):
    quality, tables, markers, report = clean_inputs()
    outputs = encode(tables, markers, quality)
    check_files(RAW, quality["tables"])
    plain_path(REPORT.parent)
    plain_path(REPORT)
    if REPORT.exists() or not write:
        save_or_check(report, REPORT)
    created = publish(OUT, outputs, write)
    save_or_check(report, REPORT, write)
    compare(OUT, outputs)
    for code, original in {**tables, "dash_evidence": markers}.items():
        pd.testing.assert_frame_equal(load_table(code), original, check_exact=False, rtol=0, atol=1e-12)
    check_files(RAW, quality["tables"])
    print("Created" if created else "Verified", "data/processed/v1/ |", len(tables), "tables |",
          sum(map(len, tables.values())), "source rows | 0 excluded")
    print(f"PASS: {len(markers)} dash cells preserved as nulls with evidence. No zero imputation.")
    print("PASS: raw hashes, key checks, output hashes, typed reload and reports/cleaning.md")
    print("REVIEW: Quetta totals differ. Fixture keys remain provisional.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--write", action="store_true", help="Create missing outputs without overwriting")
    group.add_argument("--check", action="store_true", help="Rebuild in memory and verify (default)")
    try:
        run(parser.parse_args().write)
    except (AssertionError, KeyError, OSError, ValueError) as exc:
        parser.exit(1, f"STOPPED: {exc}\n")
