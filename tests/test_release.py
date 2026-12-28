"""Synthetic inputs for the release screen. No real credential or Git write."""
from collections import Counter

import pytest

from scripts import check_release as screen


def test_policy():
    for name in (b"data/raw/hidden", b"data/processed/v1/manifest.json", b"dataset.ZIP",
                 b"frontend/.env.local", b"x/credentials.json", b"weights.onnx",
                 b"model.joblib", b"knowledge/index/notes.faiss", b"frontend/dist/index.html"):
        assert screen.flagged(name)
    for name in (*screen.KEEP, b".env.example", b"knowledge/psl_v1.json", b"docs/FEATURES.md"):
        assert not screen.flagged(name)


def test_content_redaction(capsys):
    counts = Counter()
    for value in (b"ghp_" + b"x"*24, b"API_KEY=" + b"x"*12,
                  b"-----BEGIN " + b"PRIVATE KEY-----", b"https://user:" + b"x"*7 + b"@host"):
        screen.inspect_content(value, counts, "local")
    screen.inspect_content(b"token = original[field]", counts, "local")
    screen.inspect_content(b"LLM_MODEL=\n", counts, "local")
    screen.inspect_content(b"x" * (screen.LIMIT + 1), counts, "local")
    assert counts == {"local possible credential": 4, "local oversized": 1}
    assert not capsys.readouterr().out


def test_deleted_secret_and_index(monkeypatch):
    items = {b"1": b"test", b"2": b"sk-" + b"x"*24, b"3": b"unused", b"4": b"A\0B\n"}
    def fake(*args, stdin):
        assert args[0] == "cat-file"
        result = b""
        for oid in stdin.splitlines():
            data = items[oid]
            size = screen.LIMIT + 1 if oid == b"3" else len(data)
            result += oid + b" blob " + str(size).encode() + b"\n"
            if args[1] == "--batch":
                assert oid != b"3"
                result += data + b"\n"
        return result
    monkeypatch.setattr(screen, "git", fake)
    counts = Counter()
    assert screen.scan_objects(set(items), counts) == 3
    assert counts == {"Git oversized": 1, "Git possible credential": 1}


def test_missing_objects_stop_review(monkeypatch):
    monkeypatch.setattr(screen, "git", lambda *a, **kw: b"1 missing\n")
    with pytest.raises(ValueError):
        screen.scan_objects({b"1"}, Counter())


def test_history_path_even_if_deleted(monkeypatch, capsys):
    def fake(*args):
        if args[0] == "rev-parse":
            return b"false" if "shallow" in args[1] else b""
        if args[0] == "log":
            return b"old/.env\0README.md\0"
        if args[0] == "rev-list":
            return b"1\n"
        if "--stage" in args:
            return b"".join(b"100644 1 0\t" + p + b"\0" for p in screen.KEEP)
        return b""
    monkeypatch.setattr(screen, "git", fake)
    monkeypatch.setattr(screen, "scan_objects", lambda *a: 1)
    with pytest.raises(ValueError):
        screen.review()
    out = capsys.readouterr().out
    assert "restricted paths 1" in out and "old/" not in out
