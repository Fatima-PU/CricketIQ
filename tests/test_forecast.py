"""Real snapshot checks are optional on an empty checkout."""
import hashlib
from itertools import combinations
import json
import pytest
from fastapi.testclient import TestClient

from backend.main import create_app
from backend.forest import load, LOCK
from backend.prematch import ARCHIVE, MODEL, TEAMS, audit, split
from backend.prediction import Forecast
from backend.forest import predict

URL = "/api/v1/predict"
A, B = "Multan Sultans", "Quetta Gladiators"
pair = {"first": A, "second": B}
snapshot = pytest.mark.skipif(not MODEL.exists(),reason="Make the local model first")


def test_missing_snapshot_and_input_validation(tmp_path):
    with TestClient(create_app(data_dir=tmp_path)) as c:
        assert c.post(URL, json=pair).status_code == 503
        for invalid in ({"second":A},{"first":"Unknown"},{"date":"2019-01-01"},
                        {"winner":B},{"toss":A},{"runs":900}):
            assert c.post(URL, json={**pair,**invalid}).status_code == 422
        assert c.post(URL+"?day=2024", json=pair).status_code == 422


@pytest.mark.skipif(not ARCHIVE.exists(), reason="Cricsheet archive unavailable")
def test_reviewed_source_and_time_blocks():
    games, excluded, ties = audit()
    assert len(games)==354 and len(ties)==4 and len(excluded)==3
    blocks = [{g.key for g in games if split(g.day)==s} for s in ("train","validation","test")]
    assert list(map(len,blocks)) == [246,32,76]
    assert len(set.union(*blocks))==354
    assert set(ties) <= set.union(*blocks)
    assert not set(excluded) & set.union(*blocks)


@snapshot
def test_reversal_and_reload_parity():
    offline = load()
    with TestClient(create_app(data_dir=MODEL.parent.parent)) as c:
        for a,b in combinations(TEAMS,2):
            f = c.post(URL, json={"first":a,"second":b}).json()
            r = c.post(URL, json={"first":b,"second":a}).json()
            assert f["first"]==r["second"] and f["second"]==r["first"]
            assert f == Forecast(teams=list(TEAMS),**predict(offline,a,b)).model_dump()
            assert f["first"]["team"]==a and f["second"]["team"]==b
            p,q = f["first"]["probability"], f["second"]["probability"]
            assert 0 <= p <= 1 and 0 <= q <= 1 and p+q == pytest.approx(1)
            assert f["trained_through"] < "2025" < f["cutoff"] < f["as_of"]
        assert c.post(URL,json=pair).json()["first"]["probability"] == pytest.approx(.688310723)
        assert c.post(URL,json=pair).json()["first"]["h2h"] == 10


@snapshot
def test_stale_data_and_bad_integrity(tmp_path):
    file = tmp_path/"model.json"
    lock = tmp_path/"lock.json"
    file.write_bytes(b"{}")
    with pytest.raises(ValueError):
        load(file,LOCK)
    for k in ("version","source","features"):
        data=json.loads(MODEL.read_bytes())
        data[k]="bad"
        file.write_text(json.dumps(data))
        lock.write_text(json.dumps(dict(sha256=hashlib.sha256(file.read_bytes()).hexdigest())))
        with pytest.raises(ValueError):
            load(file,lock)


@snapshot
@pytest.mark.skipif(not ARCHIVE.exists(),reason="Requires reviewed source")
def test_offline_fit_reproduces_predictions():
    pytest.importorskip("sklearn")
    from scripts.train_forecast import build
    data, _, report = build()
    assert report["scores"]["test"]==load()["evaluation"]
    assert json.loads(data)["history"] == json.loads(MODEL.read_bytes())["history"]
    assert len(report["errors"])==38
