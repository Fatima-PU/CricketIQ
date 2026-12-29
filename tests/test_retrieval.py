"""Step 12 checks require the optional local retrieval dependencies."""
import json
from unittest.mock import patch

import pytest

pytest.importorskip("faiss")
pytest.importorskip("langchain_text_splitters")
from backend import retrieval as rag
from scripts.check_retrieval import evaluate


@pytest.fixture(scope="module")
def engine():
    return rag.Search()


def test_review_set(engine):
    assert evaluate(engine)


def test_repeatable_rebuild_and_metadata(tmp_path, engine):
    engine.build(tmp_path)
    rebuilt = rag.Search.verified(tmp_path)
    rebuilt.build(tmp_path)
    assert rebuilt.artifacts() == engine.artifacts()
    manifest = json.loads((tmp_path / "manifest.json").read_bytes())
    assert manifest["count"] == len({d["id"] for d in manifest["passages"]}) == 59
    assert manifest["dimensions"] == rebuilt.index.d
    for doc, meta in zip(rebuilt.docs, manifest["passages"], strict=True):
        assert meta == dict(id=doc.id, **doc.metadata)
        if meta["season"]:
            assert meta["dataset"] == "PSL archive" and meta["path"] == "knowledge/editions.json"
            assert meta["url"].startswith("https://") and meta["source_date"] and meta["section"]
            continue
        assert meta["season"] is None and meta["dataset"] == "v1"
        assert meta["section"] and meta["line"] and meta["path"] in rag.SOURCES


@pytest.mark.parametrize("path", ["notes.faiss", "manifest.json"])
def test_corrupt_index_is_rejected(tmp_path, engine, path):
    engine.build(tmp_path)
    (tmp_path / path).write_bytes(b"unexpected")
    with pytest.raises(ValueError, match="missing or stale"):
        rag.Search.verified(tmp_path)


def test_missing_index(tmp_path):
    with pytest.raises(ValueError, match="missing or stale"):
        rag.Search.verified(tmp_path)


def test_invalid_anchor():
    original = rag.read
    def changed(path):
        return original(path).replace("leave a dash null", "different") if path.name == "DATA_DICTIONARY.md" else original(path)
    with patch.object(rag, "read", changed), pytest.raises(ValueError, match="anchor"):
        rag.Search()


def test_conflict_is_not_resolved(engine):
    status, hits = engine.search("Quetta wins")
    assert status == "conflict"
    assert all(x in hits[0]["text"] for x in ("43", "44", "unresolved"))


def test_edition_cannot_fall_back_to_undated_text(engine):
    for season in ("8", "2023", "PSL 11"):
        assert engine.search("strike rate", season=season) == ("no_edition", [])
    assert engine.search("PSL VIII batting average") == ("no_edition", [])


def test_limits(engine):
    for k in (0, 6, True, 1.2):
        with pytest.raises(ValueError):
            engine.search("team runs", k=k)
    assert len(engine.search("strike rate kya hai", k=1)[1]) == 1
    assert engine.search("Babar Azam total score") == ("needs_statistics", [])
    assert engine.search("PSL rules") == ("unsupported", [])
    assert engine.search("zxqv") == ("weak", [])


def test_reviewed_paths_only():
    original = rag.read
    def changed(path):
        return original(path).replace("docs/METRICS.md", "../outside") if path.name == "psl_v1.json" else original(path)
    with patch.object(rag, "read", changed), pytest.raises(ValueError, match="source"):
        rag.Search()
