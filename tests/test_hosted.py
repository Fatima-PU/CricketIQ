"""Regression tests for the single service. No provider and no external network."""
from base64 import b64encode
from hashlib import sha256
import json
import zlib

import pytest
from fastapi.testclient import TestClient

from scripts.hosted import NAMES, pack, restore, site
from scripts.setup_dataset import ROOT


def test_wrong_digest(tmp_path):
    with pytest.raises(ValueError, match="runtime file"):
        restore(b"abc", "0" * 64, tmp_path)
    assert not list(tmp_path.iterdir())


def test_rejects_unexpected_names(tmp_path):
    payload = b64encode(zlib.compress(json.dumps({"../other": ""}).encode()))
    with pytest.raises(ValueError, match="layout"):
        restore(payload, sha256(payload).hexdigest(), tmp_path)
    assert not list(tmp_path.iterdir())


def test_no_data_no_readiness(tmp_path):
    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / "index.html").write_text("test UI")
    with TestClient(site(tmp_path, dist)) as client:
        assert client.get("/ready").status_code == 503
        assert client.post("/api/v1/predict", json={"x": "a" * 17000}).status_code == 413
        assert client.post("/api/v1/assistant", content="test").status_code == 415
        assert client.get("/docs").status_code == 404
        assert client.get("/").text == "test UI"
        assert "access-control-allow-origin" not in client.get("/health", headers={"Origin":"http://localhost:5173"}).headers


def test_runtime_roundtrip(tmp_path, monkeypatch):
    root = ROOT / "data/processed"
    if not (root / "forecast/forest.json").exists() or not (root / "v1/manifest.json").exists():
        pytest.skip("Prepare both snapshots for the full web test.")
    monkeypatch.setenv("LLM_PROVIDER", "")
    encoded = pack(root)
    restore(encoded + b"\r\n", sha256(encoded).hexdigest(), tmp_path)
    assert len(NAMES) == 14
    for name in NAMES:
        assert (tmp_path / name).read_bytes() == (root / name).read_bytes()
    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / "index.html").write_text("test UI")
    app = site(tmp_path, dist)
    with TestClient(app) as client:
        assert client.get("/ready").text == "ready"
        assert client.get("/health").json()["data_version"] == "v1"
        assert client.get("/v1/T01.csv").status_code == 404
        assert client.get("/forecast/forest.json").status_code == 404
        assert client.get("/etc/secrets/cricketiq.txt").status_code == 404
        assert client.post("/api/v1/assistant", json={"question":"PSL 8 standings on equal points"}).json()["mode"] == "edition"
        answer = client.post("/api/v1/predict", json={"first":"Multan Sultans","second":"Quetta Gladiators"})
        assert answer.json()["evaluation"]["forest"]["n"] == 76
        app.count = 360
        assert client.get("/api/v1/filters").status_code == 429
        assert client.get("/ready").status_code == 200
    (tmp_path / "forecast/forest.json").write_bytes(b"invalid")
    with TestClient(site(tmp_path, dist)) as client:
        assert client.get("/ready").status_code == 503
