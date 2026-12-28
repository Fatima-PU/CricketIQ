"""Select records without changing source tables or inferring player identities."""
from dataclasses import dataclass, fields
from numbers import Integral

import pandas as pd

from analysis.cleaning_report import KEYS, unique
from analysis.cleaning_rules import CITY, CLUBS, SHORT

DATED = ("B01", "B04", "W01", "T01", "T02")
CAREERS = ("B02", "B03", "W02", "F01", "F02")
TEAM_LISTS = ("T01", "T02")
COMBINED = "team_innings"
ALIASES = {**CITY, **SHORT, **{team: team for team in CLUBS}}


def team_id(label, *, opponent=False):
    """Canonical ID is the full franchise label in v1."""
    if opponent and isinstance(label, str):
        label = label.removeprefix("v ")
    if not isinstance(label, str) or label not in ALIASES:
        raise ValueError(f"Unknown team alias {label!r}")
    return ALIASES[label]


@dataclass(frozen=True)
class Filters:
    year: int | None = None
    venue: str | None = None
    team: str | None = None
    opponent: str | None = None
    player: str | None = None
    span: str | None = None
    season: str | None = None

    def __post_init__(self):
        if self.season is not None:
            raise ValueError("No verified season ID. Use year on dated lists.")
        if self.year is not None and (type(self.year) is not int or not 1 <= self.year <= 9999):
            raise ValueError("Use an integer calendar year.")
        for value in (self.player, self.venue, self.span):
            if value is not None and (not isinstance(value, str) or not value or value.strip() != value):
                raise ValueError("Use a non-empty exact label without outer spaces.")
        if self.team is not None:
            object.__setattr__(self, "team", team_id(self.team))
        if self.opponent is not None:
            object.__setattr__(self, "opponent", team_id(self.opponent, opponent=True))
        if self.team is not None and self.team == self.opponent:
            raise ValueError("Team and opponent must differ.")

    def active(self):
        return {f.name: getattr(self, f.name) for f in fields(self) if getattr(self, f.name) is not None}


def checked_table(tables, code):
    """Accept exactly one named input. Check lineage before applying any filter."""
    if code not in KEYS or code not in tables:
        raise ValueError(f"Missing or unsupported table {code}")
    frame = tables[code]
    if not frame.columns.is_unique or set(frame.source_table.dropna().unique()) - {code}:
        raise ValueError(f"{code}: mixed lists or duplicate columns")
    unique(frame, ["source_table", "source_row"], code)
    unique(frame, KEYS[code], code)
    if not all(isinstance(n, Integral) and not isinstance(n, bool) and n > 0 for n in frame.source_row):
        raise ValueError(f"{code}: invalid source row")
    return frame


def select_rows(tables, code, filters=Filters(), *, fixtures=False):
    """Return a copy. Contribution filters are directional, fixture filters match either side."""
    if code == "L01":
        raise ValueError("Use timeline_wins for cumulative steps.")
    if fixtures and code not in (*TEAM_LISTS, COMBINED):
        raise ValueError("Fixture scope requires team innings.")
    if code == COMBINED:
        frame = pd.concat([checked_table(tables, c) for c in TEAM_LISTS], ignore_index=True)
    else:
        frame = checked_table(tables, code)
    if code in (*TEAM_LISTS, COMBINED):
        unique(frame, ["fixture_key", "team"], "team innings")
        unique(frame, ["fixture_key", "innings_number"], "innings order")
        if not frame.innings_number.isin([1, 2]).all():
            raise ValueError("Unexpected team innings number")

    labels = filters.active()
    allowed = {"team", "span"} if code == "T03" else {"player", "span"}
    if code in (*DATED, COMBINED):
        allowed = {"year", "venue", "team", "opponent"}
        if code in ("B01", "B04", "W01"):
            allowed.add("player")
    invalid = set(labels) - allowed
    if invalid:
        raise ValueError(f"{code}: unsupported filters {sorted(invalid)}")
    if fixtures and filters.opponent and not filters.team:
        raise ValueError("Specify a team when requesting a fixture opponent.")

    # A fixture may have only the opponent's innings in the selected score lists.
    if fixtures and filters.team:
        side = labels.pop("team")
        other = labels.pop("opponent", None)
        mask = frame.team.eq(side) | frame.opponent.eq(side)
        if other:
            mask &= frame.team.eq(other) | frame.opponent.eq(other)
        frame = frame.loc[mask]
    for key, value in labels.items():
        column = {"venue": "ground", "player": "player_label"}.get(key, key)
        values = frame.match_date.dt.year if key == "year" else frame[column]
        frame = frame.loc[values.eq(value)]
    return frame.copy()
