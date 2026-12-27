"""Step 02.4. Check links between record lists without building a joined dataset."""
import argparse
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from itertools import combinations
import json
import re

from analysis.audit_quality import read_table
from analysis.relationship_report import save_or_check
from scripts.setup_dataset import RAW, ROOT, check_files, load_manifest, require

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
DATED = ("B01", "B04", "W01", "T01", "T02")
CAREERS = ("B02", "B03", "W02", "F01", "F02")


def day(value):
    """Compare English abbreviated months independently of the computer's locale."""
    match = re.fullmatch(r"(\d{1,2}) ([A-Za-z]{3}) (\d{4})", value)
    require(match is not None, f"Invalid match date: {value}")
    dd, month, yyyy = match.groups()
    return date(int(yyyy), MONTHS.index(month) + 1, int(dd)).isoformat()


def balls(value):
    match = re.fullmatch(r"(\d+)\.([0-5])", value)
    require(match is not None, f"Invalid overs: {value}")
    return 6 * int(match[1]) + int(match[2])


def match_key(row):
    team = row["Team"]
    other = row["Opposition"].removeprefix("v ")
    require(team and other and team != other and row["Ground"], "Ambiguous fixture key")
    return day(row["Match Date"]), row["Ground"], *sorted((team, other))


def index_rows(rows, key):
    groups = defaultdict(list)
    for row in rows:
        groups[key(row)].append(row)
    return groups


def batting_links(high, six):
    """One-to-one checks only. Ambiguous keys stay unresolved."""
    def key(row):
        return match_key(row), row["Team"], row["Player"]

    a, b = index_rows(high, key), index_rows(six, key)
    frequencies = Counter(r["Player"] for r in six)
    results = {"name_only_pairs": sum(frequencies[r["Player"]] for r in high),
               "unique_pairs": 0, "ambiguous_keys": 0, "exact": 0,
               "star_only": 0, "other_difference": 0}
    for k in a.keys() & b.keys():
        if len(a[k]) != 1 or len(b[k]) != 1:
            results["ambiguous_keys"] += 1
            continue
        results["unique_pairs"] += 1
        left, right = a[k][0], b[k][0]
        if left == right:
            results["exact"] += 1
        elif (left["Runs"] == right["Runs"] + "*" or right["Runs"] == left["Runs"] + "*") and (
                {**left, "Runs": right["Runs"]} == right):
            results["star_only"] += 1
        else:
            results["other_difference"] += 1
    return results


def player_checks(data):
    raw = {row["Player"] for rows in data.values() for row in rows if "Player" in row}
    variants = defaultdict(list)
    for label in sorted(raw):
        short = re.sub(r" \([A-Z/]+\)$", "", label)
        variants[short].append(label)
    # These are spelling checks, never permanent identifiers.
    conflicts = {k: v for k, v in variants.items() if sum(name != k for name in v) > 1}
    indexes = {code: index_rows(data[code], lambda r: (r["Player"], r["Span"])) for code in CAREERS}
    links = []
    for a, b in combinations(CAREERS, 2):
        left, right = indexes[a], indexes[b]
        shared = left.keys() & right.keys()
        unique = [k for k in shared if len(left[k]) == len(right[k]) == 1]
        links.append({"tables": [a, b], "unique_keys_in_both": len(unique),
                      "ambiguous_keys": len(shared) - len(unique),
                      "same_match_count": sum(left[k][0]["Mat"] == right[k][0]["Mat"] for k in unique)})
    # In the two batting career tables, all common columns have the same meaning.
    a, b = indexes["B02"], indexes["B03"]
    fields = sorted(set(data["B02"][0]) & set(data["B03"][0]))
    identical = sum(len(a[k]) == len(b[k]) == 1 and all(a[k][0][f] == b[k][0][f] for f in fields)
                    for k in a.keys() & b.keys())
    return {"raw_labels": len(raw), "base_labels": len(variants),
            "variant_groups": {k: v for k, v in variants.items() if len(v) > 1},
            "multiple_coded_labels": conflicts, "career_pairs": links,
            "batting_shared_columns": len(fields), "batting_shared_rows": identical,
            "career_key_repeats": {code: len(data[code]) - len(idx) for code, idx in indexes.items()}}


def result_probe(group):
    if len(group) not in (1, 2):
        return "ambiguous"
    if len({r["Inns"] for r in group}) != len(group) or len({r["Team"] for r in group}) != len(group):
        return "ambiguous"
    outcomes = {r["Result"] for r in group}
    if outcomes == {"tied"}:
        return "tied"
    if not outcomes <= {"won", "lost"}:
        return "unresolved"
    winners = {r["Team"] if r["Result"] == "won" else r["Opposition"].removeprefix("v ") for r in group}
    return "consistent" if len(winners) == 1 else "contradiction"


def link_performances(rows, groups, bowling):
    """Check the batting side before attributing a team total to a performance."""
    counts = dict(rows=len(rows), fixture_visible=0, one_target=0, ambiguous=0,
                  above_team_runs=0, explicit_wickets=0, above_team_wickets=0)
    for row in rows:
        candidates = groups.get(match_key(row), [])
        counts["fixture_visible"] += int(bool(candidates))
        if bowling:
            # W01 names the bowling team. Its opponent is batting in this innings.
            batting = row["Opposition"].removeprefix("v ")
            hits = [t for t in candidates if t["Team"] == batting and t["Inns"] == row["Inns"]]
        else:
            hits = [t for t in candidates if t["Team"] == row["Team"]]
        if len(hits) > 1:
            counts["ambiguous"] += 1
        if len(hits) == 1:
            counts["one_target"] += 1
            score = hits[0]["Score"].split("/")
            counts["above_team_runs"] += int(int(row["Runs"].removesuffix("*")) > int(score[0]))
            if bowling and len(score) == 2:
                counts["explicit_wickets"] += 1
                counts["above_team_wickets"] += int(int(row["Wkts"]) > int(score[1]))
    return counts


def fixture_checks(data):
    groups = index_rows(data["T01"] + data["T02"], match_key)
    dated = {code: {match_key(row) for row in data[code]} for code in DATED}
    universe = set.union(*dated.values())
    years = sorted({k[0][:4] for k in universe})
    by_table = {}
    for code, keys in dated.items():
        dates = [key[0] for key in keys]
        by_table[code] = {"source_rows": len(data[code]), "first": min(dates), "last": max(dates),
                          "keys": len(keys), "also_in_team_lists": len(keys & groups.keys()),
                          "years": sorted({day[:4] for day in dates}),
                          "single_digit_day_rows": sum(r["Match Date"][1] == " " for r in data[code])}
    yearly = {y: {"team_list_keys": sum(k[0][:4] == y for k in groups),
                  "all_dated_keys": sum(k[0][:4] == y for k in universe)} for y in years}
    ranges = {}
    for code in ("T01", "T02"):
        values = [int(r["Score"].split("/")[0]) for r in data[code]]
        ranges[code] = [min(values), max(values)]
    sizes = Counter(map(len, groups.values()))
    outcomes = Counter(result_probe(rows) for rows in groups.values())
    links = {code: link_performances(data[code], groups, code == "W01") for code in ("B01", "B04", "W01")}
    return {"tables": by_table, "performance_links": links, "calendar_years": yearly, "grounds": sorted({k[1] for k in universe}),
            "team_innings": sum(map(len, groups.values())), "team_keys": len(groups),
            "one_innings": sizes[1], "two_innings": sizes[2],
            "outcomes": dict(sorted(outcomes.items())), "all_dated_keys": len(universe),
            "other_keys": len(universe - groups.keys()), "score_ranges": ranges}


def team_checks(data):
    timeline = data["L01"]
    cities = [key for key in timeline[0] if key != ""]
    previous = dict.fromkeys(cities, 0)
    bad_steps = []
    for n, row in enumerate(timeline, 1):
        current = {city: int(row[city]) for city in cities}
        delta = [current[c] - previous[c] for c in cities]
        if row[""] != f"Match # {n}" or min(delta) < 0 or sum(delta) != 1:
            bad_steps.append(n)
        previous = current
    comparisons = []
    for row in data["T03"]:
        city, short = row["Team"].split(" ", 1)
        require(city in cities, f"Unknown timeline alias: {city}")
        total = int(row["Won"]) + int(row["Tie+W"])
        comparisons.append({"team": row["Team"], "short": short, "city": city,
                            "summary": total, "timeline": previous[city], "difference": total - previous[city]})
    labels = {label for code in DATED for r in data[code]
              for label in (r["Team"], r["Opposition"].removeprefix("v "))}
    return {"comparisons": comparisons, "unmatched_short_labels": sorted(labels - {r["short"] for r in comparisons}),
            "step_count": len(timeline), "bad_steps": bad_steps, "timeline_total": sum(previous.values()),
            "ordinary_wins": sum(int(r["Won"]) for r in data["T03"]),
            "tie_wins": sum(int(r["Tie+W"]) for r in data["T03"]),
            "team_appearances": sum(int(r["Mat"]) for r in data["T03"])}


def validate(data):
    """Return counts and one-based data record numbers for failed consistency checks."""
    checks = {}

    def test(name, code, n, condition):
        check = checks.setdefault(name, {"tested": 0, "exceptions": []})
        check["tested"] += 1
        if not condition:
            check["exceptions"].append([code, n])

    for code, rows in data.items():
        for n, r in enumerate(rows, 1):
            if "Span" in r:
                years = r["Span"].split("-")
                test("Ordered four-digit span", code, n, len(years) == 2 and
                     all(re.fullmatch(r"\d{4}", y) for y in years) and years[0] <= years[1])
            if "Match Date" in r:
                day(r["Match Date"])  # invalid or ambiguous dates stop key construction
            if code in CAREERS:
                test("Career innings within appearances", code, n, 0 <= int(r["Inns"]) <= int(r["Mat"]))
            if code.startswith("B"):
                runs = r["Runs"]
                faced = int(r.get("BF", r.get("Balls")))
                valid = re.fullmatch(r"\d+\*?", runs) is not None and faced > 0
                test("Batting runs and positive balls faced", code, n, valid)
                if valid:
                    rate = 100 * int(runs.removesuffix("*")) / faced
                    test("Batting strike rate", code, n, abs(rate - float(r["SR"])) <= 0.01000001)
            if code in ("T01", "T02", "W01"):
                test("Innings number 1 or 2", code, n, r["Inns"] in {"1", "2"})
            if "Overs" in r:
                legal = balls(r["Overs"])
                if code == "W02":
                    test("Career overs agree with balls", code, n, legal == int(r["Balls"]))
                if code.startswith("W"):
                    runs, printed = int(r["Runs"]), float(r["Econ"])
                    if code == "W01":
                        test("Wickets in one bowling innings", code, n, 0 <= int(r["Wkts"]) <= 10)
                else:
                    score = r["Score"]
                    test("Score format and explicit wickets", code, n,
                         re.fullmatch(r"\d+(?:/(?:[0-9]|10))?", score) is not None)
                    runs, printed = int(score.split("/")[0]), float(r["RR"])
                test("Economy" if code.startswith("W") else "Team run rate", code, n,
                     legal > 0 and runs >= 0 and abs(6 * runs / legal - printed) <= 0.01000001)
            if code == "F02" and all(r[f].isdigit() for f in ("Dis", "Ct", "St")):
                test("Keeper dismissals equal catches plus stumpings", code, n,
                     int(r["Dis"]) == int(r["Ct"]) + int(r["St"]))
            if code == "T03":
                outcomes = ("Won", "Lost", "Draw", "Tied", "Tie+W", "Tie+L", "NR")
                test("Team outcomes sum to matches", code, n, sum(int(r[f]) for f in outcomes) == int(r["Mat"]))
    return checks


def audit(root, manifest):
    check_files(root, manifest["files"])
    data = {}
    for source in manifest["files"]:
        blob = (root / source["path"]).read_bytes()
        require(sha256(blob).hexdigest() == source["sha256"], "Input changed during read")
        data[source["id"]] = read_table(blob).to_dict(orient="records")
    result = {"source": manifest["source"], "archive_sha256": manifest["archive_sha256"],
              "players": player_checks(data), "batting": batting_links(data["B01"], data["B04"]),
              "fixtures": fixture_checks(data), "teams": team_checks(data), "validation": validate(data)}
    check_files(root, manifest["files"])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="Create missing reports only")
    mode.add_argument("--check", action="store_true", help="Compare with both reports")
    args = parser.parse_args()
    result = audit(RAW, load_manifest())
    bat, fix, teams = result["batting"], result["fixtures"], result["teams"]
    print(f"Batting: {bat['unique_pairs']} candidate innings, {bat['exact']} exact, {bat['star_only']} star-only")
    print(f"Team totals: {fix['team_innings']} innings, {fix['team_keys']} candidate fixtures")
    print(f"Timeline: {teams['timeline_total']} wins. Team summary with tie-breaks: "
          f"{teams['ordinary_wins'] + teams['tie_wins']}.")
    for item in teams["comparisons"]:
        if item["difference"]:
            print(f"REVIEW: {item['team']} summary {item['summary']}, timeline {item['timeline']}")
    if args.check or args.write:
        save_or_check(result, ROOT / "reports", args.write)
        print("PASS: both relationship reports match the assigned CSVs.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError) as exc:
        raise SystemExit(f"Relationship audit stopped: {exc}") from exc
