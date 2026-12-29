"""Edition isolation and citation integrity, including the boundary with v1."""
import json
from unittest.mock import patch
from urllib.parse import urlsplit

from fastapi.testclient import TestClient
import pytest

pytest.importorskip("faiss")
pytest.importorskip("langchain_text_splitters")
from backend import editions, retrieval
from backend.main import create_app
from analysis.clean_dataset import OUT

PATH = "/api/v1/assistant"


@pytest.fixture(scope="module")
def search():
    return retrieval.Search()


@pytest.mark.parametrize("n,champion,award", [
    (1, "Islamabad United", "Ravi Bopara"), (2, "Peshawar Zalmi", "Kamran Akmal"),
    (3, "Islamabad United", "Luke Ronchi"), (4, "Quetta Gladiators", "Shane Watson"),
    (5, "Karachi Kings", "Babar Azam"), (6, "Multan Sultans", "Sohaib Maqsood"),
    (7, "Lahore Qalandars", "Mohammad Rizwan"), (8, "Lahore Qalandars", "Ihsanullah"),
    (9, "Islamabad United", "Shadab Khan"), (10, "Lahore Qalandars", "Hasan Nawaz"),
    (11, "Peshawar Zalmi", "Sufyan Moqim"),
])
def test_recap_and_rule_scope(search, n, champion, award):
    state, rows = search.search(f"PSL {2015+n} recap")
    assert state == "evidence"
    assert [r["topic"] for r in rows] == ["final", "award"]
    assert len({r["url"] for r in rows}) == 2
    assert champion + " beat " in rows[0]["text"] and award in rows[1]["text"]
    assert all(r["season"] == f"PSL {n}" for r in rows)
    state, rows = search.search(f"PSL {n} mein points barabar hon to kya ho?")
    if n in (8, 9, 11):
        assert rows[0]["note"] == f"psl{n}-equal" and "16.10.2" in rows[0]["section"]
    else:
        assert (state, rows) == ("no_edition", [])


def test_each_note_has_a_real_local_anchor(search):
    lines = retrieval.read(retrieval.ROOT / editions.SOURCE).splitlines()
    docs = [d for d in search.docs if d.metadata["season"]]
    assert len(docs) == 40
    for d in docs:
        meta = d.metadata
        line = lines[meta["line"] - 1]
        assert json.loads(line.rstrip(","))["text"] == d.page_content
        assert meta["evidence_hash"] == retrieval.digest(line.encode())
        url = urlsplit(meta["url"])
        assert url.scheme == "https" and url.netloc in {"www.pcb.com.pk", "psl-t20.com"}


def test_no_guessing_or_cross_edition_substitution(search):
    for prompt in ("PSL 8 final 2024", "PSL 11 Super Over limit", "PSL 9 team sheets",
                   "PSL 8 points table", "PSL 10 equal points", "PSL XII winner",
                   "PSL 8 final score", "PSL 8 winner and playoff format", "PSL 9 Babar runs", "PSL 8 final Super Over"):
        assert search.search(prompt) == ("no_edition", []), prompt
    assert search.search("PSL 8 final", season="2024") == ("no_edition", [])
    assert search.search("Who won the final?", season="2023")[1][0]["note"] == "psl8-final"
    assert editions.intent("What happens if two teams have equal points in PSL 8?").topics == ("equal",)
    assert editions.intent("Multan Sultans run rate in Rawalpindi 2023 T01") is None
    assert all(r["season"] is None for r in search.search("Team run rate formula")[1])


def test_match_and_tournament_awards_are_distinct(search):
    assert "Shaheen" in search.search("PSL VIII player of the match")[1][0]["text"]
    assert "Ihsanullah" in search.search("PSL 8 player of the tournament")[1][0]["text"]
    assert len(search.search("PSL 8 final and tournament award")[1]) == 2


def test_edited_document_rejected(tmp_path, monkeypatch):
    original = retrieval.read(retrieval.ROOT / editions.SOURCE)
    (tmp_path/"notes.json").write_text(original.replace("Lahore", "Edited"), encoding="utf-8")
    monkeypatch.setattr(editions, "SOURCE", tmp_path/"notes.json")
    with pytest.raises(ValueError, match="Edition notes changed"):
        retrieval.EditionNotes().load()


@pytest.mark.skipif(not (OUT / "manifest.json").is_file(), reason="Needs v1")
def test_api_uses_full_reviewed_notes_and_fails_closed():
    with TestClient(create_app()) as c, patch("backend.assistant.generate") as model:
        result = c.post(PATH, json={"question":"PSL 8 ka final kisne jeeta?"}).raise_for_status().json()
        assert result["mode"] == "edition" and result["message"] == result["citations"][0]["text"]
        assert not result["stats"] and "1 run" in result["message"]
        missing = c.post(PATH, json={"question":"PSL 10 league points"}).json()
        assert missing["mode"] == "notice" and not missing["citations"]
        with patch.object(retrieval.Search, "verified", side_effect=ValueError("stale")):
            assert c.post(PATH, json={"question":"PSL 9 playoffs"}).status_code == 503
        model.assert_not_called()
