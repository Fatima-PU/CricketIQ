"""Cross-check v1 using the real snapshot, the Python query and the ASGI routes."""
import pytest
from fastapi.testclient import TestClient

from analysis.clean_dataset import OUT
from backend.analytics import query
from backend.filters import Filters
from backend.main import create_app


@pytest.fixture(scope="module")
def api():
    if not (OUT / "manifest.json").is_file():
        pytest.skip("Build the assigned v1 snapshot first")
    with TestClient(create_app(data_dir=OUT.parent)) as client:
        assert client.get("/health").json()["data_version"] == "v1"
        yield client


@pytest.mark.parametrize("year,rows,runs,balls,display", [
    (2023, 3, 711, 355, "12.02"),
    (2024, 2, 428, 240, "10.70"),
    (2018, 0, None, None, None),
])
def test_same_selection_across_layers(api, year, rows, runs, balls, display):
    where = Filters(year=year, team="Multan Sultans", venue="Rawalpindi")
    base = dict(source="T01", **where.active())
    result = query(api.app.state.snapshot.tables, "T01", "team_run_rate", where)
    overview = api.get("/api/v1/overview", params=base).raise_for_status().json()
    stats = api.get("/api/v1/stats", params=dict(**base, metric_id="team_run_rate")).raise_for_status().json()
    chat = api.post("/api/v1/assistant", json={
        "question": f"Multan Sultans run rate in Rawalpindi {year} T01"
    }).raise_for_status().json()
    assert chat["route"] == "statistic" and chat["stats"] == stats
    for value in (result, overview, stats):
        assert (value["data_version"], value["source"], value["filters"]) == ("v1", "T01", where.active())
    rate = stats["summary"]
    assert rate == overview["team_run_rate"] == {k: result[k] for k in rate}
    assert (rate["rows"], rate["usable_rows"], rate["numerator"], rate["denominator"]) == (rows, rows, runs, balls)
    if rows:
        assert rate["value"] == pytest.approx(6 * runs / balls)
        assert f'{rate["value"]:.2f}' == display
    else:
        assert rate["value"] is None and rate["reason"] == "no_records"


@pytest.mark.parametrize("route,status", [
    ("overview?team=Unknown", 422),
    ("stats?source=B02&metric_id=bat_runs&source_row=99999", 404),
    ("players/W02/0", 422),
    ("comparison?source=B02&left=1&right=99999", 404),
    ("overview?season=2023", 422),
])
def test_reject_invalid_selections(api, route, status):
    response = api.get("/api/v1/" + route)
    assert response.status_code == status
    assert set(response.json()) == {"detail"}


def test_choice_belongs_to_requested_name(api):
    def ask(row):
        return api.post("/api/v1/assistant", json={
            "question": "Mohammad Irfan wickets", "choice": row
        }).raise_for_status().json()
    for row, wickets in [(17, 45), (48, 22)]:
        stats = ask(row)["stats"]
        assert (stats["source"], stats["identity"]["source_row"], stats["summary"]["value"]) == ("W02", row, wickets)
    wrong = ask(1)
    assert wrong["route"] == "clarification" and wrong["stats"] is None
