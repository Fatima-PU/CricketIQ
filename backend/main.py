"""Run from the project root with python -m uvicorn backend.main:app --host 127.0.0.1."""
from contextlib import asynccontextmanager
import os
from pathlib import Path
import re
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.api_data import Snapshot, checked_filters, load_snapshot, overview
from backend.api_models import Error, FilterOptions, Health, Overview, OverviewQuery
from backend.api_routes import current, router
from backend.assistant import router as assistant_router
from backend.prediction import router as prediction_router
from backend.forest import load as load_forecast
from scripts.setup_dataset import ROOT

DEFAULT_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173"
INVALID = "Use each documented parameter once. Check the names, allowed values and limits in /docs."


def local_origins():
    origins = [part.strip() for part in os.getenv("FRONTEND_ORIGIN", DEFAULT_ORIGINS).split(",")]
    for origin in origins:
        match = re.fullmatch(r"https?://(?:localhost|127\.0\.0\.1)(?::([1-9][0-9]{0,4}))?", origin)
        if not match or (match[1] and int(match[1]) > 65535):
            raise ValueError("FRONTEND_ORIGIN must contain only local HTTP or HTTPS origins.")
    return origins


def no_parameters(request: Request):
    if request.query_params:
        raise HTTPException(422, detail="This route takes no query parameters.")


def create_app(*, loader=load_snapshot, data_dir: Path | None = None) -> FastAPI:
    """Use an injected loader in tests. The normal application reads a local build once."""
    directory = data_dir if data_dir is not None else Path(os.getenv("DATA_DIR", "data/processed"))
    folder = ROOT / directory / "v1"

    @asynccontextmanager
    async def lifespan(api):
        api.state.snapshot = None
        try:
            api.state.snapshot = loader(folder)
        except (OSError, KeyError, ValueError, TypeError, AttributeError, IndexError, OverflowError):
            # Do not expose paths, manifest contents or exceptions in HTTP responses.
            api.state.snapshot = None
        try:
            api.state.forecast = load_forecast(folder.parent / "forecast" / "forest.json")
        except (OSError, KeyError, ValueError, TypeError):
            api.state.forecast = None
        try:
            yield
        finally:
            api.state.forecast = None
            api.state.snapshot = None

    api = FastAPI(title="CricketIQ Analytics", version="1.4.0", lifespan=lifespan,
                  description="Read-only statistics from selected PSL records. Years are calendar years.")
    api.add_middleware(CORSMiddleware, allow_origins=local_origins(), allow_methods=["GET", "POST"],
                       allow_credentials=False)

    @api.exception_handler(RequestValidationError)
    async def invalid_query(request: Request, exc: RequestValidationError):
        return JSONResponse({"detail": INVALID}, status_code=422)

    invalid = {"model": Error, "description": "Invalid or unsupported parameter"}
    errors = {422: invalid, 503: {"model": Error, "description": "Snapshot unavailable"}}

    @api.get("/health", response_model=Health, dependencies=[Depends(no_parameters)],
             responses={422: invalid, 503: {"model": Health, "description": "Data unavailable"}})
    def health(request: Request, response: Response):
        """Check whether this process loaded all required tables."""
        snapshot = request.app.state.snapshot
        if snapshot is None:
            response.status_code = 503
            return Health(status="unavailable", data_version=None, reason="data_unavailable")
        return Health(status="ok", data_version=snapshot.options.data_version, reason=None)

    @api.get("/api/v1/filters", response_model=FilterOptions, responses=errors,
             dependencies=[Depends(no_parameters)])
    def filters(snapshot: Annotated[Snapshot, Depends(current)]):
        """List valid dimensions across T01 and T02, including the canonical team names."""
        return snapshot.options

    @api.get("/api/v1/overview", response_model=Overview, responses=errors)
    def get_overview(request: Request, params: Annotated[OverviewQuery, Query()],
                     snapshot: Annotated[Snapshot, Depends(current)]):
        """Summarise selected batting innings. A valid empty selection returns null measures."""
        pairs = request.query_params
        if len(pairs.multi_items()) != len(pairs) or set(pairs) - OverviewQuery.model_fields.keys():
            raise HTTPException(422, detail=INVALID)
        try:
            where = checked_filters(snapshot, params)
        except ValueError:
            raise HTTPException(422, detail="Check the filter list and choose two different sides.") from None
        return overview(snapshot, params.source, where)

    api.include_router(router)
    api.include_router(assistant_router)
    api.include_router(prediction_router)
    return api


app = create_app()
