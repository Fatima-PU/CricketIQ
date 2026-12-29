"""Assigned-data route checks. Provider tests explicitly use mocks."""
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient
import httpx
import pytest

from analysis.clean_dataset import OUT
from backend.main import create_app

PATH = "/api/v1/assistant"


@pytest.fixture(scope="module")
def client():
    if not (OUT / "manifest.json").is_file():
        pytest.skip("Needs the assigned processed tables")
    with TestClient(create_app()) as api:
        yield api


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)


def ask(client, q, **kw):
    result = client.post(PATH, json=dict(question=q, **kw))
    assert result.status_code == 200
    return result.json()


@pytest.mark.parametrize("year,expected", [(2023, 12.02), (2024, 10.7), (2018, None)])
def test_numeric_agrees_with_stats_and_overview(client, year, expected):
    a = ask(client, f"Multan Sultans run rate in Rawalpindi {year} T01")
    params = dict(team="Multan Sultans", source="T01", venue="Rawalpindi", year=year)
    b = client.get("/api/v1/stats", params=dict(**params, metric_id="team_run_rate")).json()
    c = client.get("/api/v1/overview", params=params).json()
    assert a["route"] == "statistic" and a["stats"] == b
    assert b["summary"] == c["team_run_rate"]
    value = b["summary"]["value"]
    assert (round(value, 2) if value is not None else None) == expected


def test_ambiguous_player(client):
    a = ask(client, "Mohammad Irfan wickets")
    assert a["route"] == "clarification" and {i["row"] for i in a["choices"]} == {17, 48}
    for row in [17, 48]:
        b = ask(client, "Mohammad Irfan wickets", choice=row)
        assert b["stats"]["identity"]["source_row"] == row
    assert ask(client, "Mohammad Irfan wickets", choice=1)["stats"] is None


@pytest.mark.parametrize("q", [
    "PSL 10 standings on equal points", "Who won the PSL 12 final?", "Lahore weather",
    "Babar Azam runs 2023", "T01 Multan Sultans run rate 2099", "T01 T02 Multan Sultans runs",
    "Bad Team run rate in Rawalpindi", "Multan Sultans run rate at Atlantis",
    "Multan Sultans vs Karachi Kings runs", "How many runs did he score?",
])
def test_no_bad_call(client, q):
    with patch("backend.assistant.statistics") as tool:
        a = ask(client, q)
        assert not a["stats"] and a["route"] in {"unsupported", "clarification"}
        tool.assert_not_called()


def test_request_limits(client):
    for body in [{"question": " "}, {"question": "a"*321}, {"question": "runs", "choice": 0},
                 {"question": "runs", "source_row": 7}, {"question": "runs", "metric_id": "unsafe"}]:
        assert client.post(PATH, json=body).status_code == 422
    assert client.post(PATH+"?foo=1", json={"question": "runs"}).status_code == 422
    assert client.get(PATH).status_code == 405
    origin = "http://127.0.0.1:5173"
    assert client.options(PATH, headers={"Origin":origin, "Access-Control-Request-Method":"POST",
                                       "Access-Control-Request-Headers":"content-type"}).status_code == 200


def test_documents_and_mixed(client):
    pytest.importorskip("faiss")
    from backend.retrieval import CACHE
    if not (CACHE / "manifest.json").exists():
        pytest.skip("Build the local index first")
    d = ask(client, "What is batting strike rate?")
    assert d["route"] == "document" and d["mode"] == "retrieval_only"
    c = d["citations"][0]
    assert c["text"] == d["message"] and c["path"] == "docs/METRICS.md" and c["section"] == "Definitions"
    a = ask(client, "Explain strike rate and show Babar Azam's strike rate")
    assert a["route"] == "mixed" and a["citations"] == d["citations"]
    assert a["stats"]["summary"]["value"] == pytest.approx(3504*100/2750)
    q = ask(client, "Quetta wins")
    assert all(token in q["message"] for token in ("44", "43", "unresolved"))


def test_unavailable_evidence_does_not_fabricate(client):
    with patch("backend.assistant.evidence", side_effect=ValueError("private file")):
        a = ask(client, "Explain Babar Azam strike rate")
        assert a["mode"] == "statistics" and a["stats"]["source"] == "B02"
        assert not a["citations"] and "private" not in a["message"]
    with patch("backend.assistant.evidence", return_value=("evidence", [{"id":"broken"}])):
        a = ask(client, "What is batting average?")
        assert a["mode"] == "notice" and not a["citations"]


def test_statistics_unavailable(client):
    with patch("backend.assistant.statistics", side_effect=ValueError("private path")):
        r = client.post(PATH, json={"question":"Babar Azam runs"})
        assert r.status_code == 503 and "private" not in r.text


@pytest.mark.parametrize("answer, expected", [(None,"retrieval_only"), ("Fake claim.","retrieval_only"),
                                             ("A verified sentence.","local_extract")])
def test_mock_local_provider(client, monkeypatch, answer, expected):
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    monkeypatch.setenv("LLM_MODEL", "test")
    fake = AsyncMock()
    if answer is None:
        fake.side_effect = httpx.ConnectError("offline")
    else:
        fake.return_value = httpx.Response(200, json={"response":answer}, request=httpx.Request("POST","http://localhost"))
    hit = dict(id="test", text="A verified sentence. A second sentence.", publisher="Example",
               dataset="v1", season=None, title="Example", path="docs/METRICS.md", line=1,
               section="Definitions", review_date="2026-12-28")
    with patch("backend.assistant.evidence", return_value=("evidence",[hit])), patch.object(httpx.AsyncClient,"post",fake):
        a = ask(client,"What is batting strike rate?")
        assert a["mode"] == expected and "Fake claim" not in a["message"]
        assert fake.call_args.args[0] == "http://127.0.0.1:11434/api/generate"



def test_distinguish_team_from_venue(client):
    a = ask(client, "Run rate for Multan Sultans in Multan 2023")
    assert a["stats"]["filters"] == dict(team="Multan Sultans", venue="Multan", year=2023)
    assert ask(client, "Karachi run rate")["route"] == "clarification"
    assert ask(client, "Babar Azam ke kitne runs hain?")["stats"]["summary"]["value"] == 3504


def test_mixed_roman_urdu(client):
    a = ask(client, "Strike rate kya hai aur Babar Azam ka kitna tha?")
    assert a["route"] == "mixed" and a["stats"]["identity"]["source_row"] == 1


def test_unavailable_tables():
    with TestClient(create_app(loader=lambda folder: None)) as empty:
        assert empty.post(PATH, json={"question":"Babar Azam runs"}).status_code == 503
