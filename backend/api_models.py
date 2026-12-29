"""Public contracts for the read-only team innings overview."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat, field_validator

Source = Literal["T01", "T02", "team_innings"]
FilterName = Literal["year", "venue", "team", "opponent"]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class DatedQuery(Contract):
    year: int | None = Field(None, ge=1, le=9999, description="Calendar year from the filter list.")
    venue: str | None = Field(None, min_length=1, max_length=80, description="Exact ground name.")
    team: str | None = Field(None, min_length=1, max_length=60, description="Batting team.")
    opponent: str | None = Field(None, min_length=1, max_length=62, description="Opposing team.")

    @field_validator("year", mode="before")
    @classmethod
    def whole_year(cls, value):
        if isinstance(value, str) and not (len(value) == 4 and value.isascii() and value.isdigit()):
            raise ValueError("Use a four-digit calendar year.")
        return value


class OverviewQuery(DatedQuery):
    source: Source = Field(default="team_innings", description="T01 high, T02 low, or both lists.")


class Error(Contract):
    detail: str


class Health(Contract):
    status: Literal["ok", "unavailable"]
    data_version: str | None
    reason: Literal["data_unavailable"] | None


class FilterOptions(Contract):
    data_version: str
    scope: str
    sources: dict[Source, str]
    years: list[int]
    venues: list[str]
    teams: list[str]
    supports_season: Literal[False] = False
    supports_toss: Literal[False] = False


class Measure(Contract):
    metric_id: Literal["team_runs", "team_run_rate", "team_wickets_lost"]
    unit: str
    rows: int = Field(ge=0)
    usable_rows: int = Field(ge=0)
    numerator: int | None
    denominator: int | None
    value: int | FiniteFloat | None
    reason: Literal["no_records", "missing_input", "zero_denominator"] | None


class Overview(Contract):
    data_version: str
    source: Source
    scope: str
    filters: dict[FilterName, int | str]
    selected_innings: int = Field(ge=0)
    candidate_fixtures: int = Field(ge=0, description="Distinct provisional keys in the selection.")
    team_runs: Measure
    team_run_rate: Measure
    team_wickets_lost: Measure
    reported_wickets_lost: int | None = Field(
        ge=0, description="Wickets lost in innings with explicit counts. Null if none report wickets.")
