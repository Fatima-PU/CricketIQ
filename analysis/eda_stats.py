"""Prepare the ten descriptive views from verified CricketIQ v1 tables."""
from collections import Counter
import csv
from dataclasses import dataclass

import numpy as np
import pandas as pd

from analysis.check_metrics import verify_reference
from analysis.clean_dataset import load_table
from backend.analytics import (coverage, fixture_summary, leaderboard, query,
                               score_spread, timeline_wins)
from backend.filters import COMBINED, TEAM_LISTS, Filters, select_rows
from scripts.setup_dataset import RAW, check_files, load_manifest, require


@dataclass
class Study:
    annual: pd.DataFrame
    wins: pd.DataFrame
    corr: pd.DataFrame
    totals: dict
    spread: dict
    venues: pd.DataFrame
    batting: pd.DataFrame
    averages: pd.DataFrame
    bowling: pd.DataFrame
    repeated: pd.DataFrame
    checks: dict


def yearly(tables, source):
    """Independently count original team pairings without parsing the v1 fixture key."""
    raw = Counter()
    for item in source["files"]:
        if item["id"] in TEAM_LISTS:
            with (RAW / item["path"]).open(encoding="utf-8-sig", newline="") as stream:
                for row in csv.DictReader(stream):
                    teams = tuple(sorted((row["Team"], row["Opposition"].removeprefix("v "))))
                    raw[row["Match Date"], row["Ground"], teams] += 1
    require(set(raw.values()) <= {1, 2}, "Unexpected candidate size")
    groups = Counter((int(date.split()[-1]), size) for (date, _, _), size in raw.items())
    result = []
    for year in coverage(tables)["years"]:
        where = Filters(year=year)
        fixture = fixture_summary(tables, where)
        single, paired = fixture["single_innings"], fixture["paired_innings"]
        require((single, paired) == (groups[year, 1], groups[year, 2]), "Raw pair counts differ")
        row = dict(year=year, single=single, paired=paired, keys=fixture["candidate_fixtures"])
        for code in TEAM_LISTS:
            rate = query(tables, code, "team_run_rate", where)
            require(rate["reason"] in (None, "no_records"), f"Unavailable rate in {code}")
            row[code] = rate["value"] if rate["rows"] else np.nan
            row[code + "_n"] = rate["rows"]
        require(row["T01_n"] + row["T02_n"] == single + 2 * paired, "Unbalanced innings")
        result.append(row)
    frame = pd.DataFrame(result)
    require(frame["keys"].sum() == len(raw), "Missing fixture year")
    return frame


def players(tables, code, metric):
    """Keep each span separate, even if the short display name is ambiguous."""
    board = leaderboard(tables, code, metric)
    original = select_rows(tables, code)
    frame = pd.DataFrame(board["entries"]).merge(
        original, on=["source_row", "span", "review_identity"], validate="one_to_one", how="left")
    require(frame.label.equals(frame.player_label) or (frame.label == frame.player_label).fillna(False).all(),
            f"Player identity changed in {code}")
    require(len(frame) == board["eligible"], "Dropped leaderboard entry")
    frame.attrs.update({key: board[key] for key in
                        ("minimum", "eligible", "rows", "below_minimum", "unavailable")})
    return frame


def associations(bat):
    """Spearman's rho is Pearson correlation of average ranks, including tied ranks."""
    columns = bat[["matches", "balls_faced", "runs", "highest_runs", "value"]].copy()
    columns.columns = ["Matches", "Balls faced", "Runs", "High score", "Strike rate"]
    require(not columns.isna().any().any(), "Unexpected missing values in batting matrix")
    return columns.rank(method="average").corr()


def describe_scores(scores):
    q1, med, q3 = np.quantile(scores, [.25, .5, .75], method="linear")
    iqr = q3 - q1
    flagged = (scores < q1 - 1.5 * iqr) | (scores > q3 + 1.5 * iqr)
    return dict(n=len(scores), low=int(scores.min()), high=int(scores.max()), median=float(med),
                q1=float(q1), q3=float(q3), iqr=float(iqr), flags=int(flagged.sum()))


def repeated_highs(tables):
    entries = []
    groups = select_rows(tables, "B01").groupby("player_label", sort=True)
    for name, group in groups:
        result = score_spread(tables, "B01", Filters(player=name))
        if result["reason"] == "small_sample":
            continue
        require(result["reason"] is None, f"Review B01 identity or runs for {name}")
        dist = describe_scores(group.runs.to_numpy(dtype=int))
        require((result["median_runs"], result["iqr_runs"]) == (dist["median"], dist["iqr"]),
                "Quartiles disagree with the shared metric")
        entries.append(dict(name=name, **dist))
    return pd.DataFrame(entries).sort_values(["iqr", "name"]).reset_index(drop=True)


def study():
    source = load_manifest()
    check_files(RAW, source["files"])
    tables = {item["id"]: load_table(item["id"]) for item in source["files"]}
    ref = verify_reference(tables, source)
    annual = yearly(tables, source)
    wins = pd.DataFrame(leaderboard(tables, "T03", "decided_win_pct")["entries"])
    timeline = timeline_wins(tables, "Quetta Gladiators")
    batting = players(tables, "B02", "bat_sr")
    averages = players(tables, "B02", "bat_avg")
    bowling = players(tables, "W02", "bowl_economy")
    team = select_rows(tables, COMBINED)
    require(team.legal_balls.gt(0).fillna(False).all(), "Invalid exposure")
    require(team.wickets_lost.dropna().between(0, 10).all(), "Wickets outside 0 to 10")
    totals = {code: select_rows(tables, code).team_runs.to_numpy(dtype=int) for code in TEAM_LISTS}
    spread = {code: describe_scores(values) for code, values in totals.items()}
    require(spread["T02"]["high"] < spread["T01"]["low"], "Review score selection")
    venues = team.groupby("ground").wickets_lost.agg(["size", "count", "mean"])
    venues = venues.sort_values("mean", ascending=False)
    require(venues["count"].gt(0).all(), "A venue has no explicit wicket counts")
    checks = dict(reference=ref["value"], quetta=int(wins.loc[wins.label.eq("Quetta Gladiators"),
                                                            "numerator"].item()),
                  timeline=timeline["value"], step=timeline["step"],
                  labels=tables["B01"].player_label.nunique(), high_rows=len(tables["B01"]),
                  unknown={c: int(tables[c].wickets_lost.isna().sum()) for c in TEAM_LISTS})
    return Study(annual, wins, associations(batting), totals, spread, venues, batting, averages,
                 bowling, repeated_highs(tables), checks)
