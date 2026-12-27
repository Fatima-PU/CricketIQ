"""Step 02.6. Recompute four audits and check the consolidated report."""
import argparse
import csv

from analysis import audit_feasibility, audit_quality, audit_relationships, inspect_dataset
from analysis.audit_report import render
from scripts.setup_dataset import RAW, ROOT, check_files, load_manifest, plain_path, require

REPORTS = ROOT / "reports"
# The written examples in the report were reviewed against this archive.
ASSIGNED_ARCHIVE = "dd0d9aa53126932f36f1ed8d79ae856317f453482ef8c1f74c42474b34edfd59"


def reconcile_tables(schema, quality, scope):
    """Check each source across the schema, marker counts and capability evidence."""
    tables = schema["tables"]
    by_id = {t["id"]: t for t in quality["tables"]}
    sources = scope["sources"]
    require(len(tables) == len(by_id) == len(quality["tables"]) == len(sources)
            and {t["id"] for t in tables} == set(by_id) == set(sources), "Table IDs disagree")
    for table in tables:
        code = table["id"]
        q, source = by_id[code], sources[code]
        require(all(table[k] == q[k] for k in ("path", "sha256", "rows", "columns"))
                and table["path"] == source["file"] and table["rows"] == source["rows"],
                f"Check {code} identity or dimensions")
        headers = [f["source_header"] for f in table["fields"]]
        require(headers == [f["header"] for f in q["fields"]] and len(headers) == table["columns"]
                and set(source["checked_headers"]) <= set(headers), f"Check {code} headers")
    totals = quality["totals"]
    require(schema["table_count"] == totals["files"] == len(tables)
            and schema["row_count"] == totals["rows"] == sum(r["rows"] for r in tables)
            and schema["column_positions"] == totals["columns"] == sum(r["columns"] for r in tables)
            and totals["cells"] == sum(r["rows"] * r["columns"] for r in tables),
            "Inconsistent inventory totals")
    return by_id


def reconcile_windows(sample):
    """Keep the proposed date boundary and the two definitions of a label explicit."""
    a, b, all_rows = (sample[k] for k in ("earlier", "later", "overall"))
    require(a["labels"] > 0 and b["labels"] > 0
            and a["last"] < sample["cutoff"] <= b["first"], "Check proposed time windows")
    for part in (a, b, all_rows, *sample["by_year"].values()):
        require(part["labels"] == part["side_a"] + part["side_b"]
                == part["from_one_innings"] + part["from_two_innings"],
                "Label counts disagree within a window")
    for field in ("labels", "side_a", "side_b", "from_one_innings", "from_two_innings"):
        require(a[field] + b[field] == all_rows[field] == sum(
            r[field] for r in sample["by_year"].values()), f"Check window totals for {field}")


def reconcile_fixtures(fix, sample):
    one, two = fix["one_innings"], fix["two_innings"]
    require(one + 2 * two == fix["team_innings"] == sample["innings"]
            and one + two == fix["team_keys"] == sample["candidate_keys"],
            "Innings and candidate keys disagree")
    require(fix["all_dated_keys"] == fix["team_keys"] + fix["other_keys"],
            "Check the extra player-list keys")
    labels = sample["overall"]["labels"]
    excluded = sample["excluded"]
    require(set(excluded) == {"tied"}, "Review unresolved outcomes before reporting ties")
    require(fix["outcomes"] == {"consistent": labels, **excluded}
            and labels + sum(excluded.values()) == fix["team_keys"],
            "Check candidate outcomes")
    years = fix["calendar_years"]
    require(set(years) == set(sample["by_year"])
            and sum(r["all_dated_keys"] for r in years.values()) == fix["all_dated_keys"]
            and sum(r["team_list_keys"] for r in years.values()) == fix["team_keys"],
            "Calendar coverage does not reconcile")
    for year, row in years.items():
        require(row["all_dated_keys"] >= row["team_list_keys"] >= sample["by_year"][year]["labels"],
                f"Check populations for {year}")


def compile_report(raw, manifest, reports):
    """Verify existing evidence in memory. Never refresh a stale upstream report."""
    require(manifest["archive_sha256"] == ASSIGNED_ARCHIVE, "Review the assigned archive first")
    check_files(raw, manifest["files"])
    schema = inspect_dataset.inventory(raw, manifest)
    inspect_dataset.reports(schema, reports)
    quality = audit_quality.audit(raw, manifest)
    audit_quality.reports(quality, reports)
    rel = audit_relationships.audit(raw, manifest)
    audit_relationships.save_or_check(rel, reports)
    scope = audit_feasibility.audit(raw, manifest)
    audit_feasibility.save_or_check(scope, reports)

    quality_by_id = reconcile_tables(schema, quality, scope)
    sample, fix = scope["label_audit"], rel["fixtures"]
    reconcile_fixtures(fix, sample)
    reconcile_windows(sample)
    require(sum(quality_by_id[k]["rows"] for k in ("T01", "T02")) == fix["team_innings"]
            and fix["score_ranges"] == {"T01": scope["upper_scores"], "T02": scope["lower_scores"]},
            "Check team list counts or score ranges")
    batting = rel["batting"]
    pairs = [p for p in quality["same_header_pairs"] if {p["left"], p["right"]} == {"B01", "B04"}]
    require(len(pairs) == 1, "Check the shared B01 and B04 headers")
    shared = pairs[0]
    require(batting["exact"] == shared["shared_distinct_rows"]
            and batting["unique_pairs"] == batting["exact"] + batting["star_only"]
            and not batting["ambiguous_keys"], "Review overlapping batting records")
    require([r for r in rel["teams"]["comparisons"] if r["difference"]] == scope["team_discrepancies"],
            "Check team comparison evidence")
    text = render(schema, quality["totals"], quality_by_id, rel, scope)
    check_files(raw, manifest["files"])
    return text


def save_or_check(text, path, write=False):
    plain_path(path.parent)
    plain_path(path)
    if path.exists():
        require(path.read_text(encoding="utf-8-sig") == text, f"Report differs. Preserved {path}")
    else:
        require(write, f"Missing {path.name}. Use --write to create it.")
        with path.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Verify all reports (default)")
    mode.add_argument("--write", action="store_true", help="Create only an absent data_audit.md")
    args = parser.parse_args()
    text = compile_report(RAW, load_manifest(), REPORTS)
    save_or_check(text, REPORTS / "data_audit.md", args.write)
    print("PASS: schema, quality, relationships and feasibility match the assigned files.")
    print("PASS: reports/data_audit.md agrees with all eight supporting reports.")
    print("REVIEW: Quetta wins differ across sources. General forecasting remains unsupported.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, csv.Error) as exc:
        raise SystemExit(f"Consolidated audit stopped: {exc}") from exc
