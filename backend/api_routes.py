"""HTTP adapters for source-bound queries. Use the shared definitions for all measures."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from backend import api_catalog as schema
from backend import api_selections as selections
from backend import api_spans as spans
from backend.explorer import distribution, listed_examples
from backend.api_data import Snapshot
from backend.api_models import Error


def current(request: Request) -> Snapshot:
    data = request.app.state.snapshot
    if data is None:
        raise HTTPException(503, detail="data_unavailable")
    return data


def distinct(request: Request):
    pairs = request.query_params
    if len(pairs.multi_items()) != len(pairs):
        raise HTTPException(422, detail="Supply each query parameter once.")


def run(fn, *args):
    """Keep rejected input, internal errors and paths out of the public response."""
    try:
        return fn(*args)
    except spans.MissingRow:
        raise HTTPException(404, detail="No such row in this player list.") from None
    except ValueError:
        raise HTTPException(422, detail="Check the source, metric and compatible filters in /docs.") from None


Data = Annotated[Snapshot, Depends(current)]
MISSING = {404: {"model": Error, "description": "Unknown player row in this source"}}
router = APIRouter(prefix="/api/v1", dependencies=[Depends(distinct)], responses={
    422: {"model": Error, "description": "Unsupported query or combination"},
    503: {"model": Error, "description": "Snapshot unavailable"},
})


@router.get("/teams", response_model=schema.Teams, tags=["Teams"])
def get_teams(params: Annotated[schema.TeamsQuery, Query()], data: Data):
    """List T03 team spans with L01 final wins alongside. Compare the counts separately."""
    return run(spans.teams, data, params)


@router.get("/teams/compare", response_model=schema.HeadToHead, tags=["Teams"])
def compare_teams(params: Annotated[schema.SidesQuery, Query()], data: Data):
    """Head-to-head candidate fixtures and each side's listed batting innings in T01 and T02."""
    return run(selections.head_to_head, data, params)


@router.get("/leaderboards", response_model=schema.Ranking, tags=["Rankings"])
def get_leaderboard(params: Annotated[schema.RankingQuery, Query()], data: Data):
    """Rank spans within a single source, e.g. B02 with bat_runs or W02 with bowl_economy."""
    return run(spans.rankings, data, params)


@router.get("/players", response_model=schema.Players, tags=["Players"])
def get_players(params: Annotated[schema.PlayersQuery, Query()], data: Data):
    """Find original labels and row IDs in one span list. Search retains franchise suffixes."""
    return run(spans.players, data, params)


@router.get("/players/{source}/{source_row}", response_model=schema.Profile,
            responses=MISSING, tags=["Players"])
def get_profile(source: schema.Career, source_row: schema.Row, request: Request, data: Data):
    """Read one source span, including measures below ranking thresholds."""
    if request.query_params:
        raise HTTPException(422, detail="Use just the source and row in the path.")
    row = run(spans.player_row, data, source, source_row)
    return dict(**spans.context(source, spans.PLAYER_SCOPE, source_row=source_row),
                distribution=run(distribution, data.tables, source, source_row),
                examples=run(listed_examples, data.tables, source, row),
                item=run(spans.profile, data, source, source_row))


@router.get("/comparison", response_model=schema.Comparison, responses=MISSING, tags=["Players"])
def compare_players(params: Annotated[schema.PairQuery, Query()], data: Data):
    """Compare two different source rows within the same player list."""
    if params.left == params.right:
        raise HTTPException(422, detail="Choose two different player rows.")
    return dict(**spans.context(params.source, spans.PLAYER_SCOPE, left=params.left, right=params.right),
                left=run(spans.profile, data, params.source, params.left),
                right=run(spans.profile, data, params.source, params.right))


@router.get("/matches", response_model=schema.Matches, tags=["Matches"])
def get_matches(params: Annotated[schema.MatchesQuery, Query()], data: Data):
    """Search either side, ground or ISO date. Each item is one provisional fixture."""
    return run(selections.matches, data, params)


@router.get("/stats", response_model=schema.Stats, responses=MISSING, tags=["Statistics"])
def get_stats(params: Annotated[schema.StatsQuery, Query()], data: Data):
    """Team innings allow grouping. T03 needs one team. Player sources need one source_row."""
    return run(selections.stats, data, params)
