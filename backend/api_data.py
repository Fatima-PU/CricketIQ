"""Load one local v1 snapshot and prepare selections with shared filter and metric rules."""
from dataclasses import dataclass
import json
from pathlib import Path

import pandas as pd

from analysis.clean_dataset import load_table
from backend.analytics import VERSION
from backend.api_models import FilterOptions, Overview, OverviewQuery
from backend.filters import CAREERS, COMBINED, TEAM_LISTS, Filters, checked_table, select_rows, team_id
from backend.metrics import calculate
from scripts.setup_dataset import load_manifest, plain_path, require

TABLES = (*TEAM_LISTS, "T03", "L01", *CAREERS, "B01", "B04", "W01")
SOURCES = {"T01": "Highest totals", "T02": "Lowest totals", COMBINED: "Both team totals lists"}
SCOPE = "Selected batting innings only. Candidate keys are provisional. Season coverage is incomplete."


@dataclass(frozen=True)
class Snapshot:
    tables: dict[str, pd.DataFrame]
    options: FilterOptions


def prepare(tables):
    """The same startup path validates real inputs and isolated test frames."""
    rows = select_rows(tables, COMBINED)
    fields = ["team", "opponent", "match_date", "ground", "legal_balls", "team_runs"]
    require(len(rows) and not rows[fields].isna().any().any(), "Incomplete team records")
    require(rows.legal_balls.gt(0).all() and rows.team_runs.ge(0).all(), "Invalid score exposure")
    require(rows.wickets_lost.dropna().between(0, 10).all(), "Invalid wicket count")
    require(not rows.team.eq(rows.opponent).any(), "Team is its own opponent")
    teams = sorted({team_id(x) for x in set(rows.team) | set(rows.opponent)})
    options = FilterOptions(data_version=VERSION, scope=SCOPE, sources=SOURCES,
                            years=sorted({int(y) for y in rows.match_date.dt.year}),
                            venues=sorted(set(rows.ground)), teams=teams)
    return Snapshot(tables, options)


def load_snapshot(folder: Path):
    """Load all twelve API tables from one verified build. Fail as a unit."""
    plain_path(folder.parent)
    plain_path(folder)
    manifest = folder / "manifest.json"
    plain_path(manifest)
    before = manifest.read_bytes()
    info = json.loads(before)
    assigned = load_manifest()
    require(info["version"] == 1 and info["archive_sha256"] == assigned["archive_sha256"]
            and info["source"] == assigned["source"], "Wrong data source or build")
    tables = {}
    for code in TABLES:
        plain_path(folder / f"{code}.csv")
        tables[code] = load_table(code, folder)
        checked_table(tables, code)
        require(len(tables[code]) and tables[code].source_table.eq(code).fillna(False).all(),
                "Unexpected table identity")
    require(manifest.read_bytes() == before, "Build changed during startup")
    return prepare(tables)


def checked_filters(snapshot: Snapshot, params: OverviewQuery) -> Filters:
    """Distinguish an unknown dimension from a valid combination with no entries."""
    return dimensions(snapshot, Filters(**params.model_dump(exclude={"source"}, exclude_none=True)))


def dimensions(snapshot: Snapshot, filters: Filters) -> Filters:
    """Validate public team, year and venue values against this snapshot."""
    options = snapshot.options
    if filters.year is not None and filters.year not in options.years:
        raise ValueError("Unknown calendar year")
    if filters.venue is not None and filters.venue not in options.venues:
        raise ValueError("Unknown ground")
    if any(team is not None and team not in options.teams for team in (filters.team, filters.opponent)):
        raise ValueError("Unknown team")
    return filters


def overview(snapshot: Snapshot, source: str, filters: Filters) -> Overview:
    """Select once and apply the same three calculations as backend.analytics.query."""
    rows = select_rows(snapshot.tables, source, filters)
    records = rows.to_dict("records")
    # Use the same filtered scores and metric rules for the separately labelled subtotal.
    reported = rows.loc[rows.wickets_lost.notna(), ["wickets_lost"]].to_dict("records")
    return Overview(data_version=VERSION, source=source, scope=f"{SOURCES[source]}. {SCOPE}",
                    filters=filters.active(), selected_innings=len(records),
                    candidate_fixtures=rows.fixture_key.nunique(),
                    team_runs=calculate("team_runs", records),
                    team_run_rate=calculate("team_run_rate", records),
                    team_wickets_lost=calculate("team_wickets_lost", records),
                    reported_wickets_lost=calculate("team_wickets_lost", reported)["value"])
