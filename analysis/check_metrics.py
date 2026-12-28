"""Reconcile the shared metrics with the assigned local files. Read-only."""
import argparse
import csv
import json
from math import isclose

from analysis.clean_dataset import OUT, load_table
from backend.analytics import coverage, leaderboard, query, score_spread, timeline_wins
from backend.filters import COMBINED, Filters, select_rows
from backend.metrics import METRICS, calculate
from scripts.setup_dataset import RAW, check_files, load_manifest, require

REFERENCE = Filters(year=2023, team="Multan Sultans", venue="Rawalpindi")
EXPECTED_ROWS = {1: (262, 120), 5: (244, 115), 32: (205, 120)}


def reference_query(tables):
    """Fixed cross-layer check. Call the same query used for any other selection."""
    return query(tables, "T01", "team_run_rate", REFERENCE)


def raw_reference(source):
    """Independently select and decode the original CSV without v1 parsers."""
    path = next(item["path"] for item in source["files"] if item["id"] == "T01")
    found = {}
    with (RAW / path).open("r", encoding="utf-8-sig", newline="") as stream:
        for n, row in enumerate(csv.DictReader(stream), 1):
            if (row["Team"] == "Sultans" and row["Ground"] == "Rawalpindi"
                    and row["Match Date"].split()[-1] == "2023"):
                over, ball = row["Overs"].split(".")
                require(len(ball) == 1 and 0 <= int(ball) < 6, "Invalid over")
                found[n] = (int(row["Score"].split("/")[0]), 6 * int(over) + int(ball))
    return found


def verify_reference(tables, source):
    raw = raw_reference(source)
    require(raw == EXPECTED_ROWS, "Raw reference selection changed")
    selected = select_rows(tables, "T01", REFERENCE)
    clean = {int(r.source_row): (int(r.team_runs), int(r.legal_balls)) for r in selected.itertuples()}
    require(clean == raw, "Reference records differ between raw and processed data")
    result = reference_query(tables)
    require((result["rows"], result["usable_rows"], result["numerator"], result["denominator"])
            == (3, 3, 711, 355), "Reference exposure changed")
    require(isclose(result["value"], 4266 / 355, rel_tol=0, abs_tol=1e-12), "Check reference formula")
    return result


def check_rates(tables):
    """Published rates may have been truncated to two decimal places."""
    checks = [
        ("bat_sr", "batting_strike_rate"), ("bat_avg", "batting_average"),
        ("bowl_economy", "economy"), ("team_run_rate", "run_rate"),
    ]
    compared = missing = 0
    for metric_id, printed in checks:
        for code in METRICS[metric_id].sources:
            if code == COMBINED:
                continue
            for row in select_rows(tables, code).to_dict("records"):
                result = calculate(metric_id, [row])
                if result["reason"]:
                    require(metric_id == "bat_avg" and result["reason"] == "missing_input",
                            "Unexpected rate exclusion")
                    missing += 1
                    continue
                require(isclose(result["value"], row[printed], rel_tol=0, abs_tol=0.010000001),
                        f"{code} row {row['source_row']} differs on {metric_id}")
                compared += 1
    require((compared, missing) == (1166, 34), "Rate coverage changed")
    return compared, missing


def check_snapshot(tables):
    overview = coverage(tables)
    keys = overview["team_lists"]
    require((len(overview["years"]), len(overview["grounds"]), len(overview["summary_teams"]))
            == (9, 7, 6), "Overview coverage changed")
    require((keys["selected_innings"], keys["candidate_fixtures"], keys["single_innings"],
             keys["paired_innings"]) == (300, 219, 138, 81), "Review fixture counts")
    require(query(tables, COMBINED, "team_wickets_lost")["usable_rows"] == 228,
            "Explicit wicket counts changed")
    for code, metric, label, total in (
            ("B02", "bat_runs", "Babar Azam (IU/KK/PZ)", 3504),
            ("W02", "bowl_wickets", "Wahab Riaz (PZ)", 113),
            ("F01", "field_catches", "Babar Azam (IU/KK/PZ)", 47),
            ("F02", "keeper_dismissals", "Mohammad Rizwan (KK/LQ/MS)", 83)):
        top = leaderboard(tables, code, metric, limit=1)["entries"]
        require([(r["label"], r["value"]) for r in top] == [(label, total)], f"Check {metric}")
    spread = score_spread(tables, "B01", Filters(player="Babar Azam"))
    require((spread["rows"], spread["median_runs"], spread["iqr_runs"]) == (9, 85, 12),
            "Check the selected batting distribution")
    summary = query(tables, "T03", "decided_wins", Filters(team="Quetta"))
    last = timeline_wins(tables, "Quetta")
    require((summary["value"], last["value"]) == (44, 43), "Review Quetta sources separately")


def run(reference_only=False):
    source = load_manifest()
    check_files(RAW, source["files"])
    version = json.loads((OUT / "manifest.json").read_text(encoding="utf-8"))
    require(version["version"] == 1 and version["archive_sha256"] == source["archive_sha256"],
            "Check the v1 archive identity")
    tables = {item["id"]: load_table(item["id"]) for item in source["files"]}
    ref = verify_reference(tables, source)
    if reference_only:
        print(json.dumps(ref, indent=2, allow_nan=False))
        return
    compared, missing = check_rates(tables)
    check_snapshot(tables)
    print(f"PASS: v1 T01 | Multan Sultans | Rawalpindi | 2023 | {ref['rows']} selected innings")
    print(f"PASS: {ref['numerator']} runs | {ref['denominator']} legal balls | "
          f"{ref['value']:.2f} runs per over | raw and cleaned selections agree")
    print(f"PASS: {compared} row rates checked | {missing} averages unavailable across B02 and B03")
    print("PASS: 300 selected innings | 219 candidate fixtures | 4 leader checks | selected score spread")
    print("REVIEW: Quetta wins remain 44 in T03 and 43 in L01. No complete season totals.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true", help="Run all metric checks (default)")
    group.add_argument("--reference", action="store_true", help="Show the verified reference in JSON")
    try:
        run(parser.parse_args().reference)
    except (ValueError, KeyError, OSError) as exc:
        parser.exit(1, f"STOPPED: {exc}\n")
