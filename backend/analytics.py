"""Shared query functions for EDA, the future API and the assistant. No file access."""
import numpy as np

from backend.filters import (
    CAREERS, COMBINED, DATED, Filters, checked_table, select_rows, team_id,
)
from backend.metrics import calculate, count, definition

VERSION = "v1"
MIN_SCORES = 3


def context(code, filters):
    return dict(data_version=VERSION, source=code, filters=filters.active())


def query(tables, code, metric_id, filters=Filters()):
    """Use only the named side's contributions. Each span is its own observation."""
    definition(code, metric_id)
    rows = select_rows(tables, code, filters)
    if code in (*CAREERS, "T03") and len(rows) > 1:
        raise ValueError("Choose a single span record or request a leaderboard.")
    result = calculate(metric_id, rows.to_dict("records"))
    if code in (*CAREERS, "T03") and len(rows):
        result["span"] = str(rows.iloc[0]["span"])
    return {**context(code, filters), **result}


def leaderboard(tables, code, metric_id, filters=Filters(), *, limit=None):
    """Rank like spans within a source. Include ties at the requested rank."""
    if code not in (*CAREERS, "T03"):
        raise ValueError("Rank only within a single career or team summary list.")
    if limit is not None and (type(limit) is not int or limit < 1):
        raise ValueError("Use a positive rank limit.")
    spec = definition(code, metric_id)
    frame = select_rows(tables, code, filters)
    entries = []
    missing = too_small = 0
    for row in frame.to_dict("records"):
        measured = calculate(metric_id, [row])
        if measured["reason"]:
            missing += 1
            continue
        if spec.denominator and measured["denominator"] < spec.rank_minimum:
            too_small += 1
            continue
        label = row["team"] if code == "T03" else row["player_label"]
        entries.append(dict(label=label, span=row["span"], source_row=int(row["source_row"]),
                            review_identity=bool(row.get("review_identity", False)), **measured))
    sign = 1 if spec.lower_is_better else -1
    entries.sort(key=lambda r: (sign * r["value"], r["label"], r["span"], r["source_row"]))
    rank = 0
    for position, item in enumerate(entries, start=1):
        if position == 1 or item["value"] != entries[position - 2]["value"]:
            rank = position
        item["rank"] = rank
    shown = [r for r in entries if limit is None or r["rank"] <= limit]
    return dict(**context(code, filters), metric_id=metric_id, unit=spec.unit,
                minimum=spec.rank_minimum, minimum_unit=spec.denominator or "record",
                rows=len(frame), unavailable=missing, below_minimum=too_small,
                eligible=len(entries), entries=shown)


def fixture_summary(tables, filters=Filters()):
    """Search both sides. Count a provisional fixture once even when both scores appear."""
    rows = select_rows(tables, COMBINED, filters, fixtures=True)
    sizes = rows.groupby("fixture_key").size()
    return dict(**context(COMBINED, filters), scope="either side",
                selected_innings=len(rows), candidate_fixtures=len(sizes),
                single_innings=int(sizes.eq(1).sum()), paired_innings=int(sizes.eq(2).sum()))


def coverage(tables):
    """Fixed snapshot cards. Each measure states its own population."""
    dated = [select_rows(tables, code) for code in DATED]
    years = {int(y) for frame in dated for y in frame.match_date.dt.year}
    venues = {ground for frame in dated for ground in frame.ground}
    return dict(data_version=VERSION, dated_sources=list(DATED), years=sorted(years),
                grounds=sorted(venues), summary_teams=sorted(select_rows(tables, "T03").team.unique()),
                team_lists=fixture_summary(tables))


def score_spread(tables, code, filters):
    """Distribution for one label within one selected batting list."""
    if code not in ("B01", "B04") or not filters.player:
        raise ValueError("Choose one batting innings list and an exact player label.")
    rows = select_rows(tables, code, filters)
    scores = [count(v) for v in rows.runs]
    result = dict(**context(code, filters), unit="batter runs", rows=len(rows),
                  minimum=MIN_SCORES, median_runs=None, iqr_runs=None, reason=None)
    if not scores:
        result["reason"] = "no_records"
    elif rows.review_identity.any():
        result["reason"] = "identity_review"
    elif None in scores:
        result["reason"] = "missing_input"
    elif len(rows) < MIN_SCORES:
        result["reason"] = "small_sample"
    else:
        q1, middle, q3 = np.quantile(scores, [0.25, 0.5, 0.75], method="linear")
        result.update(median_runs=float(middle), iqr_runs=float(q3 - q1))
    return result


def timeline_wins(tables, team):
    """Return the last recorded step. No allocation by date or reconciliation with T03."""
    club = team_id(team)
    frame = checked_table(tables, "L01").sort_values("step_number")
    result = dict(data_version=VERSION, source="L01", team=club, metric_id="timeline_wins",
                  rows=len(frame), unit="cumulative wins", step=None, value=None, reason=None)
    if frame.empty:
        result["reason"] = "no_records"
        return result
    city = club.split()[0].lower()
    last = frame.iloc[-1]
    wins = count(last[city + "_wins"])
    result.update(step=int(last["step_number"]), value=wins,
                  reason="missing_input" if wins is None else None)
    return result
