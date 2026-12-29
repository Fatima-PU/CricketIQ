"""The only supported scenario is the next hypothetical meeting after the snapshot."""
from fastapi import APIRouter, HTTPException, Request
from pydantic import Field
from backend.api_models import Contract, Error
from backend.forest import predict
from backend.prematch import TEAMS, pair

router = APIRouter()


class ForecastRequest(Contract):
    first: str = Field(min_length=1, max_length=45)
    second: str = Field(min_length=1, max_length=45)


class Side(Contract):
    team: str
    games: int
    wins: int
    last5: int
    last10: int
    meetings: int
    h2h: int
    streak: int
    probability: float = Field(ge=0, le=1)


class Importance(Contract):
    label: str
    value: float


class Scores(Contract):
    n: int
    accuracy: float
    precision: float | None
    recall: float | None
    f1: float | None
    brier: float
    tn: int
    fp: int
    fn: int
    tp: int


class Evaluation(Contract):
    baseline: Scores
    forest: Scores


class Forecast(Contract):
    first: Side
    second: Side
    teams: list[str]
    as_of: str
    cutoff: str
    trained_through: str
    training_games: int
    version: str
    sample: int
    importance: list[Importance]
    evaluation: Evaluation


@router.post("/api/v1/predict", response_model=Forecast, tags=["Prediction"],
             responses={422: {"model": Error}, 503: {"model": Error}})
def forecast(body: ForecastRequest, request: Request):
    """Fixed pre-toss snapshot. No date, toss, score, venue or historical replay."""
    if request.query_params:
        raise HTTPException(422, "Use only the two JSON team fields.")
    try:
        pair(body.first, body.second)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None
    model = request.app.state.forecast
    if model is None:
        raise HTTPException(503, "Forecast unavailable. Restore the verified snapshot and restart.")
    return Forecast(teams=list(TEAMS), **predict(model, body.first, body.second))
