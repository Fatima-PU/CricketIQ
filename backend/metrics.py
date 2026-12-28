"""Cricket calculations on verified counts. Nothing here reads files or rounds rates."""
from dataclasses import dataclass
from numbers import Integral

import pandas as pd

from backend.filters import COMBINED, TEAM_LISTS

BAT = ("B01", "B02", "B03", "B04")
BOWL = ("W01", "W02")
TEAM = (*TEAM_LISTS, COMBINED)


@dataclass(frozen=True)
class Metric:
    sources: tuple[str, ...]
    unit: str
    numerator: str
    denominator: str | None = None
    multiplier: int = 1
    rank_minimum: int = 1
    lower_is_better: bool = False


METRICS = {
    "bat_runs": Metric(BAT, "batter runs", "runs"),
    "bat_sr": Metric(BAT, "runs per 100 balls", "runs", "balls_faced", 100, 100),
    "bat_avg": Metric(("B02", "B03"), "runs per dismissal", "runs", "outs", 1, 10),
    "bat_sixes": Metric(("B03", "B04"), "sixes", "sixes"),
    "bowl_wickets": Metric(BOWL, "bowler wickets", "wickets"),
    "bowl_economy": Metric(BOWL, "runs charged per over", "runs_conceded", "legal_balls", 6, 120, True),
    "field_catches": Metric(("F01",), "fielder catches", "catches"),
    "keeper_dismissals": Metric(("F02",), "keeper dismissals", "dismissals"),
    "keeper_catches": Metric(("F02",), "keeper catches", "keeper_catches"),
    "keeper_stumpings": Metric(("F02",), "stumpings", "stumpings"),
    "team_runs": Metric(TEAM, "team runs", "team_runs"),
    "team_wickets_lost": Metric(TEAM, "wickets lost", "wickets_lost"),
    "team_run_rate": Metric(TEAM, "team runs per over", "team_runs", "legal_balls", 6),
    "span_matches": Metric(("T03",), "team appearances", "matches"),
    "ordinary_wins": Metric(("T03",), "ordinary wins", "wins"),
    "tiebreak_wins": Metric(("T03",), "tie-break wins", "tie_break_wins"),
    "decided_wins": Metric(("T03",), "wins including tie-breaks", "resolved_wins"),
    "decided_win_pct": Metric(("T03",), "% of decided games", "resolved_wins", "decisions", 100),
}


def definition(code, metric_id):
    spec = METRICS.get(metric_id)
    if spec is None or code not in spec.sources:
        raise ValueError(f"Unsupported metric {metric_id} for {code}")
    return spec


def count(value):
    if pd.isna(value):
        return None
    if isinstance(value, bool) or not isinstance(value, Integral) or value < 0:
        raise ValueError("Expected a non-negative integer or a missing count")
    return int(value)


def component(row, field):
    """Handle derived counts only when all their inputs were reported."""
    if field == "outs":
        inns, no = count(row["innings"]), count(row["not_outs"])
        if inns is None or no is None:
            return None
        if no > inns:
            raise ValueError("Not-outs exceed innings")
        return inns - no
    if field in ("resolved_wins", "decisions"):
        names = ["wins", "tie_break_wins"]
        if field == "decisions":
            names.extend(["losses", "tie_break_losses"])
        values = [count(row[k]) for k in names]
        return None if None in values else sum(values)
    return count(row[field])


def aggregate(metric_id, observations):
    """Combine (amount, exposure) pairs. For counts use (amount, None).

    The caller must select one compatible population before supplying pairs.
    If any required input is missing, suppress the whole requested value.
    """
    spec = METRICS[metric_id]
    rate = spec.denominator is not None
    n = usable = amount = exposure = 0
    for a, b in observations:
        n += 1
        a, b = count(a), count(b)
        if not rate and b is not None:
            raise ValueError("Count metrics take no denominator")
        if a is None or (rate and b is None):
            continue
        amount += a
        if rate:
            exposure += b
        usable += 1

    reason = None
    if n == 0:
        reason = "no_records"
    elif usable < n:
        reason = "missing_input"
    elif rate and exposure == 0:
        reason = "zero_denominator"

    value = None
    if reason is None:
        value = amount * spec.multiplier / exposure if rate else amount
    # Only complete totals are exposed. A genuine zero denominator stays visible.
    complete = n > 0 and n == usable
    return dict(metric_id=metric_id, unit=spec.unit, value=value, reason=reason,
                rows=n, usable_rows=usable, numerator=amount if complete else None,
                denominator=exposure if rate and complete else None)


def calculate(metric_id, rows):
    """Apply a definition to already selected records."""
    spec = METRICS[metric_id]
    return aggregate(metric_id, (
        (component(row, spec.numerator),
         component(row, spec.denominator) if spec.denominator else None)
        for row in rows
    ))
