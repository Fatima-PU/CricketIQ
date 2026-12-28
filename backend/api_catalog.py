"""Validated fields for the read-only explorer. All identifiers are local to v1."""
from datetime import date
from typing import Annotated, Literal

from pydantic import Field, field_validator

from backend.api_models import Contract, DatedQuery, Measure, Overview, Source

Career = Literal["B02", "B03", "W02", "F01", "F02"]
SpanSource = Literal[Career, "T03"]
StatSource = Literal[SpanSource, Source]
MetricID = Literal[
    "bat_runs", "bat_sr", "bat_avg", "bat_sixes", "bowl_wickets", "bowl_economy",
    "field_catches", "keeper_dismissals", "keeper_catches", "keeper_stumpings",
    "team_runs", "team_run_rate", "team_wickets_lost", "span_matches",
    "ordinary_wins", "tiebreak_wins", "decided_wins", "decided_win_pct",
]
Group = Literal["team", "opponent", "year", "venue"]
Row = Annotated[int, Field(ge=1, le=1_000_000)]
Team = Annotated[str, Field(min_length=1, max_length=60)]
Search = Annotated[str, Field(min_length=1, max_length=60, pattern=r"^[a-zA-Z0-9()./ -]+$")]


class PageQuery(Contract):
    page: int = Field(1, ge=1, le=10000)
    page_size: int = Field(10, ge=1, le=50)
    search: Search | None = Field(None, description="Literal substring, ignoring case.")

    @field_validator("search")
    @classmethod
    def valid_search(cls, value):
        if value is not None and (not value.strip() or value != value.strip()):
            raise ValueError("Remove outer spaces.")
        return value


class TeamsQuery(Contract):
    team: Team | None = None


class SidesQuery(DatedQuery):
    team: Team
    opponent: Team


class PlayersQuery(PageQuery):
    source: Career = "B02"
    sort: Literal["name", "row"] = "name"


class PairQuery(Contract):
    source: Career
    left: Row = Field(description="First source_row from the players list.")
    right: Row = Field(description="A different source_row in the same list.")


class RankingQuery(PageQuery):
    source: SpanSource
    metric_id: MetricID = Field(description="Use a metric supported by this span table.")


class MatchesQuery(PageQuery, DatedQuery):
    team: Team | None = Field(None, description="Either side of the fixture.")
    opponent: Team | None = Field(None, description="Second side. Requires team.")
    sort: Literal["newest", "oldest"] = "newest"


class StatsQuery(DatedQuery):
    source: StatSource
    metric_id: MetricID
    group_by: Group | None = Field(None, description="Team innings only. One grouping dimension.")
    source_row: Row | None = Field(None, description="Required only for a player span.")


class Result(Contract):
    data_version: str
    source: str
    scope: str
    filters: dict[str, str | int]


class Page(Result):
    total: int
    page: int
    page_size: int
    sort: str


class Statistic(Measure):
    metric_id: MetricID


class Timeline(Contract):
    source: Literal["L01"]
    step: int | None
    rows: int
    unit: str
    value: int | None
    reason: Literal["missing_input", "no_records"] | None


class Summary(Contract):
    team: str
    span: str
    source_row: int
    metrics: list[Statistic]
    losses: int | None
    tie_break_losses: int | None
    no_results: int | None
    timeline_wins: Timeline
    wins_disagree: bool | None


class Teams(Result):
    total: int
    items: list[Summary]


class Outcomes(Contract):
    team_wins: int
    opponent_wins: int
    tied: int
    unresolved: int


class HeadToHead(Result):
    outcomes: Outcomes
    candidate_fixtures: int
    single_innings: int
    paired_innings: int
    selected_innings: int
    sides: list[Overview]


class Identity(Contract):
    label: str
    span: str
    source_row: int
    review_identity: bool


class Player(Identity):
    matches: int | None
    innings: int | None
    metrics: list[Statistic]


class Players(Page):
    items: list[Identity]


class Band(Contract):
    low: int
    high: int
    frequency: int
    selected: bool


class Distribution(Contract):
    metric_id: MetricID
    unit: str
    usable: int
    total: int
    bins: list[Band]


class Performance(Contract):
    day: date
    source_row: int
    venue: str
    value: int | None


class Examples(Contract):
    source: Literal["B01", "B04", "W01"]
    unit: Literal["runs", "wickets"]
    points: list[Performance]
    median_runs: float | None
    iqr_runs: float | None
    reason: Literal["small_sample", "no_records", "missing_input", "identity_review"] | None


class Profile(Result):
    distribution: Distribution
    examples: Examples | None
    item: Player


class Comparison(Result):
    left: Player
    right: Player


class Ranked(Identity, Statistic):
    rank: int


class Ranking(Page):
    metric_id: MetricID
    unit: str
    minimum: int
    minimum_unit: str
    rows: int
    unavailable: int
    below_minimum: int
    eligible: int
    items: list[Ranked]


class Innings(Contract):
    source: Literal["T01", "T02"]
    source_row: int
    innings_number: Literal[1, 2]
    team: str
    opponent: str
    team_runs: int
    legal_balls: int
    wickets_lost: int | None
    result: str


class Fixture(Contract):
    fixture_key: str
    match_date: date
    venue: str
    both_listed: bool
    innings: list[Innings]


class Matches(Page):
    selected_innings: int
    items: list[Fixture]


class GroupValue(Contract):
    key: int | str
    measure: Statistic


class Stats(Result):
    span: str | None = None
    identity: Identity | None = None
    summary: Statistic
    group_by: Group | None = None
    groups: list[GroupValue] = Field(default_factory=list)
