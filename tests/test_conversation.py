"""Exercise the assistant through the application, including its fixed local HTTP tools."""
from itertools import combinations
from unittest.mock import patch
import httpx
import pytest
from fastapi.testclient import TestClient

from backend.main import create_app
from backend.prematch import TEAMS


@pytest.fixture(scope="module")
def api():
    with TestClient(create_app()) as client:
        if client.app.state.snapshot is None:
            pytest.skip("Needs assigned v1 snapshot")
        yield client


def answer(api, text):
    return api.post("/api/v1/assistant",json={"question":text}).raise_for_status().json()


@pytest.mark.parametrize("q", [
    "Babar ne kitne runs banaye?", "Babar ke total runs batao",
    "Tell me Babar Azam's total runs.", "PSL mein Babar Azam ne kitny runs banay?",
])
def test_player_question(api,q):
    d=answer(api,q)
    assert d["stats"]["identity"]["source_row"]==1
    assert d["stats"]["summary"]["value"]==3504


@pytest.mark.parametrize("q,metric,source,count",[
    ("Who are the top 5 batsmen by runs?","bat_runs","B02",5),
    ("Top five by strike rate","bat_sr","B02",5),
    ("Show me the top 10 wicket takers.","bowl_wickets","W02",10),
    ("Who has the best bowling economy?","bowl_economy","W02",1),
    ("PSL mein sabse zyada sixes kis ne lagaye?","bat_sixes","B03",1),
    ("Which team has a better recorded win percentage?","decided_win_pct","T03",1),
    ("Top 3 batting average","bat_avg","B02",3),
])
def test_rank_and_source_match_original_tool(api,q,metric,source,count):
    table=answer(api,q)["table"]
    items=api.get("/api/v1/leaderboards",params=dict(source=source,metric_id=metric,page_size=count)).json()["items"]
    assert source in table["source"] and len(items)==len(table["rows"])==count
    for actual,expected in zip(table["rows"],items):
        assert actual[:2]==[str(expected["rank"]),expected["label"]]
        assert actual[3].endswith("#"+str(expected["source_row"]))
        assert float(actual[2].replace(",",""))==pytest.approx(expected["value"],abs=.0051)


def test_comparison_and_team_sources(api):
    r=answer(api,"Compare Babar Azam and Fakhar Zaman")
    assert "979" in r["message"]
    assert ["Runs","3,504","2,525"] in r["table"]["rows"]
    assert "W02" in answer(api,"Rashid Khan vs Wahab Riaz wickets")["table"]["source"]
    r=answer(api,"Lahore aur Karachi ka head to head record batao")
    assert r["teams"]==["Lahore Qalandars","Karachi Kings"]
    assert "13" in r["message"] and "T01 + T02" in r["table"]["source"]
    d=answer(api,"Compare Multan and Quetta win percentage")
    assert "T03" in d["table"]["source"] and "L01" in d["table"]["note"]


@pytest.mark.parametrize("q", [
    "Predict Lahore vs Karachi on 2023", "Compare Babar Azam with Babar Azam",
    "Predict Mumbai vs Karachi", "Top 0 sixes", "Top 30 wickets","Top 5 players in 2022",
    "Lahore vs Lahore", "Compare Mohammad Irfan vs Rashid Khan wickets",
    "Top 5 bowlers in IPL","Predict Quetta vs Lahore at Rawalpindi",
    "Predict Multan vs Karachi vs Quetta", "Top 5 runs and wickets",
    "Compare Babar and Fakhar in 2024", "Top 5 teams by runs", "Predict PSL 8 final",
])
def test_unsafe_or_unsupported_scope(api,q):
    with patch("backend.conversation.invoke") as call:
        d=answer(api,q)
        assert not (d["table"] or d["forecast"] or d["stats"])
        call.assert_not_called()


def test_predictions_match_direct_responses_in_both_orders(api):
    if api.app.state.forecast is None:
        pytest.skip("Needs the forecast snapshot")
    for a,b in combinations(TEAMS,2):
        f=answer(api,f"Predict {a} vs {b}")["forecast"]
        swap=answer(api,f"{b} vs {a} kon jeetay ga?")["forecast"]
        assert f==api.post("/api/v1/predict",json=dict(first=a,second=b)).json()
        assert f["first"]==swap["second"] and f["second"]==swap["first"]


def test_failed_forecast_does_not_leak_or_guess(api):
    with patch.object(api.app.state,"forecast",None):
        r=api.post("/api/v1/assistant",json=dict(question="Predict Multan vs Quetta"))
        assert r.status_code==503 and "probability" not in r.text


@pytest.mark.parametrize("text,expected",[
    ('{"first":1,"last":1}',"local_extract"),
    ('{"first":0,"last":1}',"retrieval_only"),
    ('{"first":2,"last":1}',"retrieval_only"),
    ('{"first":1,"last":9}',"retrieval_only"),
    ('{"first":true,"last":1}',"retrieval_only"),
    ('{"first":1,"last":1,"text":"Made up"}',"retrieval_only"),
])
def test_ollama_must_point_to_valid_evidence(api,monkeypatch,text,expected):
    monkeypatch.setenv("LLM_PROVIDER","ollama")
    monkeypatch.setenv("LLM_MODEL","local-test")
    hit=dict(id="a",text="A sentence. More evidence.",title="Example",path="docs/METRICS.md",
             section="Definitions",publisher="Example",season=None,line=1,dataset="v1",review_date="2026-12-29")
    fake=httpx.Response(200,json={"response":text},request=httpx.Request("POST","http://localhost"))
    with patch("backend.assistant.evidence",return_value=("evidence",[hit])),patch.object(httpx.AsyncClient,"post",return_value=fake):
        out=answer(api,"What is strike rate?")
        assert out["mode"]==expected and out["message"] in hit["text"]
