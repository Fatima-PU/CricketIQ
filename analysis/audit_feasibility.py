"""Step 02.5. Check evidence and count potential labels. No model is trained."""
import argparse
from collections import Counter
from hashlib import sha256

from analysis.audit_quality import read_table
from analysis.audit_relationships import (DATED, day, index_rows, match_key,
                                          result_probe, team_checks)
from analysis.feasibility_report import chart_plan, save_or_check
from scripts.setup_dataset import RAW, ROOT, check_files, load_manifest, require

CUTOFF = "2023-01-01"
# Only these input names may be considered for a limited pre-toss demonstration.
# The date is reserved for ordering. Team roles are assigned before looking at results.
ALLOWED = ("team_a", "team_b", "ground")
BASE_INPUTS = ("team_a", "team_b")

# These headers were read from the assigned files. Fail if a later edition changes them.
FIELDS = {
    "B01": ["Player", "Runs", "Balls", "SR", "Team", "Opposition", "Ground", "Match Date"],
    "B02": ["Player", "Span", "Mat", "Inns", "NO", "Runs", "BF", "Ave", "SR"],
    "B03": ["Player", "Span", "Runs", "6s"],
    "B04": ["Player", "Runs", "6s", "Balls", "Team", "Opposition", "Ground", "Match Date"],
    "W01": ["Player", "Overs", "Runs", "Wkts", "Econ", "Team", "Inns", "Opposition", "Ground", "Match Date"],
    "W02": ["Player", "Span", "Mat", "Balls", "Overs", "Wkts", "Runs", "Econ"],
    "F01": ["Player", "Span", "Ct", "Ct/Inn"],
    "F02": ["Player", "Span", "Dis", "Ct", "St"],
    "T03": ["Team", "Span", "Mat", "Won", "Lost", "Tie+W", "Tie+L", "NR"],
    "L01": ["", "Quetta", "Karachi", "Peshawar", "Islamabad", "Lahore", "Multan"],
}
for table in ("T01", "T02"):
    FIELDS[table] = ["Match Date", "Ground", "Team", "Opposition", "Inns", "Score", "Overs", "RR", "Result"]


def check_headers(code, headers):
    missing = sorted(set(FIELDS[code]) - set(headers))
    require(not missing, f"{code} lacks expected headers: {missing}")


def inputs(key, requested=BASE_INPUTS, ground_confirmed=False):
    """Audit a future input policy without building a training matrix."""
    require(set(BASE_INPUTS) <= set(requested) <= set(ALLOWED), "Unsupported pre-toss input")
    require("ground" not in requested or ground_confirmed, "Confirm pre-toss venue availability first")
    _, ground, a, b = key
    require(a < b, "Expected two different teams in stable label order")
    context = {"team_a": a, "team_b": b, "ground": ground}
    return {field: context[field] for field in requested}


def inspect_group(key, rows):
    """Return a status and a provisional winner side. Never select a tied winner."""
    context = inputs(key)
    if any(match_key(r) != key or r["Inns"] not in {"1", "2"} for r in rows):
        return "ambiguous", None
    status = result_probe(rows)
    if status != "consistent":
        return status, None
    first = rows[0]
    winner = first["Team"] if first["Result"] == "won" else first["Opposition"].removeprefix("v ")
    require(winner in context.values(), "Winner does not belong to the team pair")
    return "consistent", "A" if winner == context["team_a"] else "B"


def describe(records):
    days = [r[0][0] for r in records]
    return {
        "labels": len(records), "side_a": sum(side == "A" for _, side, _ in records),
        "side_b": sum(side == "B" for _, side, _ in records),
        "from_one_innings": sum(size == 1 for _, _, size in records),
        "from_two_innings": sum(size == 2 for _, _, size in records),
        "first": min(days, default=None), "last": max(days, default=None),
        "dates": len(set(days)), "grounds": sorted({key[1] for key, _, _ in records}),
        "team_pairs": len({key[2:] for key, _, _ in records}),
    }


def sample_review(rows, cutoff=CUTOFF):
    groups = index_rows(rows, match_key)
    labels = []
    excluded = Counter()
    for key, group in sorted(groups.items()):
        reason, side = inspect_group(key, group)
        if side is None:
            excluded[reason] += 1
        else:
            labels.append((key, side, len(group)))
    earlier = describe([r for r in labels if r[0][0] < cutoff])
    later = describe([r for r in labels if r[0][0] >= cutoff])
    if earlier["last"] and later["first"]:
        require(earlier["last"] < later["first"], "Overlapping dates")
    years = sorted({key[0][:4] for key in groups})
    return {
        "innings": len(rows), "candidate_keys": len(groups), "excluded": dict(sorted(excluded.items())),
        "cutoff": cutoff, "overall": describe(labels), "earlier": earlier, "later": later,
        "by_year": {year: describe([r for r in labels if r[0][0].startswith(year)]) for year in years},
        "points_per_later_case": round(100 / later["labels"], 2) if later["labels"] else None,
    }


def score_band(rows):
    values = [int(row["Score"].split("/")[0]) for row in rows]
    return [min(values), max(values)]


def top_listed(rows, column):
    values = [(int(row[column]), row) for row in rows if row[column].isdigit()]
    require(values, f"No reported {column} values")
    high = max(value for value, _ in values)
    return {"value": high, "players": [{"label": r["Player"], "span": r["Span"]}
                                       for value, r in values if value == high]}


def audit(root, manifest):
    records = manifest["files"]
    check_files(root, records)
    require({r["id"] for r in records} == set(FIELDS), "Expected the assigned 12 tables")
    data = {}
    for record in records:
        code = record["id"]
        blob = (root / record["path"]).read_bytes()
        require(sha256(blob).hexdigest() == record["sha256"], f"{code} changed while reading")
        frame = read_table(blob)
        check_headers(code, frame.columns)
        data[code] = frame.to_dict(orient="records")

    dated = [r for code in DATED for r in data[code]]
    years = sorted({day(r["Match Date"])[:4] for r in dated})
    sample = sample_review(data["T01"] + data["T02"])
    lo, hi = score_band(data["T02"]), score_band(data["T01"])
    summary = team_checks(data)
    discrepancies = [r for r in summary["comparisons"] if r["difference"]]
    checks = {
        "source": manifest["source"], "archive_sha256": manifest["archive_sha256"],
        "sources": {r["id"]: {"file": r["path"], "rows": len(data[r["id"]]),
                              "checked_headers": FIELDS[r["id"]]} for r in records},
        "kpis": {
            "calendar_years": years, "summary_teams": len({r["Team"] for r in data["T03"]}),
            "observed_grounds": sorted({r["Ground"] for r in dated}),
            "selected_team_innings": sample["innings"],
            "listed_batting_leaders": top_listed(data["B02"], "Runs"),
            "listed_bowling_leaders": top_listed(data["W02"], "Wkts"),
        },
        "label_audit": sample,
        "lower_scores": lo, "upper_scores": hi,
        "unrepresented_band": [lo[1] + 1, hi[0] - 1] if lo[1] + 1 < hi[0] else None,
        "team_discrepancies": discrepancies,
        "scope": {
            "all_fixture_forecast": "UNSUPPORTED", "selected_sample_experiment": "PROPOSED_ONLY",
            "full_season_totals": "UNSUPPORTED", "model_trained": False,
            "core_inputs": list(BASE_INPUTS), "conditional_input": "ground",
            "reason": "Score-selected lists omit a middle score band and cannot establish prior form.",
        },
    }
    check_files(root, records)
    checks["chart_plan"] = chart_plan(checks["sources"])
    return checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Compare both reviewed reports")
    mode.add_argument("--write", action="store_true", help="Only create missing reports")
    args = parser.parse_args()
    info = audit(RAW, load_manifest())
    sample = info["label_audit"]
    print(f"Selected innings: {sample['innings']} | Candidate fixtures: {sample['candidate_keys']}")
    print(f"Provisional winner labels: {sample['overall']['labels']} | Excluded: {sample['excluded']}")
    print(f"Before {CUTOFF}: {sample['earlier']['labels']} | Later: {sample['later']['labels']}")
    print("REVIEW: score selection limits the model to a proposed teaching experiment. No model trained.")
    if args.write or args.check:
        save_or_check(info, ROOT / "reports", args.write)
        print("PASS: both feasibility reports match the assigned CSVs.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError) as exc:
        raise SystemExit(f"Feasibility check stopped: {exc}") from exc
