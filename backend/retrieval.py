"""Retrieval over reviewed notes with separate v1 and edition scopes."""
from collections import Counter
from hashlib import sha256
from importlib.metadata import version
import json
import math
from pathlib import Path
from tempfile import NamedTemporaryFile
import re

from backend import editions

import faiss
from langchain_core.document_loaders import BaseLoader
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "knowledge/index"
ARCHIVE = "dd0d9aa53126932f36f1ed8d79ae856317f453482ef8c1f74c42474b34edfd59"
MODEL = "cricketiq/local-tfidf-v1"
SOURCES = {"docs/DATA_DICTIONARY.md", "docs/METRICS.md", "docs/FEATURES.md",
           "reports/relationships.md", "reports/data_audit.md", "reports/eda.md"}
STOP = set(("a about all an and are as at be by calculate calculated can did do does explain for from "
            "has have how i in is it me mean of on or psl show tell the this to what why with "
            "we can t karti kya hai hain ko ka ki kaise hota matlab").split())


def read(path):
    return path.read_text(encoding="utf-8-sig")


def digest(data):
    return sha256(data).hexdigest()


class Notes(BaseLoader):
    """Only load reviewed local notes with a unique evidence anchor in their cited section."""

    def lazy_load(self):
        if json.loads(read(ROOT / "docs/dataset_manifest.json"))["archive_sha256"] != ARCHIVE:
            raise ValueError("Dataset version changed. Review the notes.")
        seen = set()
        for row in json.loads(read(ROOT / "knowledge/psl_v1.json")):
            key, path = row["id"], row["path"]
            if key in seen or not re.fullmatch("[a-z]+", key) or path not in SOURCES:
                raise ValueError("Unexpected source or duplicate note ID.")
            seen.add(key)
            lines = read(ROOT / path).splitlines()
            positions = [i for i, line in enumerate(lines) if row["anchor"] in line]
            if len(positions) != 1:
                raise ValueError(f"Review anchor for {key} in {path}")
            i = positions[0]
            section = next(s.strip("# ") for s in reversed(lines[:i+1]) if s.startswith("#"))
            if section != row["section"] or not row["text"].strip():
                raise ValueError(f"Review section or content for {key}")
            meta = dict(note=key, title=row["title"], path=path, section=section, line=i+1,
                        publisher="CricketIQ", dataset_author="Muhammad Khalid", dataset="v1",
                        season=None, review_date="2026-12-28", evidence_hash=digest(lines[i].encode()),
                        conflict=key == "conflict")
            yield Document(page_content=row["text"], metadata=meta)


class EditionNotes(BaseLoader):
    """Load reviewed, original short notes. Never download a document during a question."""

    def lazy_load(self):
        body = read(ROOT / editions.SOURCE)
        if digest(body.encode()) != editions.REVIEWED:
            raise ValueError("Edition notes changed. Check source links and review before indexing.")
        for line, row in enumerate(json.loads(body), 2):
            n, topic, text = row["edition"], row["topic"], row["text"]
            title = f"PSL {n} · {row['title']}"
            if (row["title"] != editions.TITLES[topic] or not text.startswith(f"PSL {n} ({2015+n}) · ")
                    or not 1 <= n <= 11 or len(text) > 320 or not re.fullmatch(
                        r"https://(?:www\.pcb\.com\.pk|psl-t20\.com)/[^\s]+", row["url"])):
                raise ValueError("Review edition metadata")
            meta = dict(note=f"psl{n}-{topic}", topic=topic, title=title, season=f"PSL {n}",
                        path=editions.SOURCE, line=line, section=row["section"],
                        publisher=row["publisher"], dataset="PSL archive", url=row["url"],
                        source_date=row["source_date"], review_date="2026-12-29",
                        evidence_hash=digest(body.splitlines()[line-1].encode()), conflict=False)
            yield Document(page_content=text, metadata=meta)


def passages():
    splitter = RecursiveCharacterTextSplitter(chunk_size=320, chunk_overlap=0,
                                              separators=["\n\n", ". ", " ", ""], keep_separator="end")
    docs = splitter.split_documents(Notes().load() + EditionNotes().load())
    for doc in docs:
        doc.id = doc.metadata["note"] + "-" + digest(doc.page_content.encode())[:16]
    if not docs or len({doc.id for doc in docs}) != len(docs):
        raise ValueError("Empty or duplicate passages.")
    return docs


def terms(text):
    aliases = {"keys": "key", "fixtures": "fixture", "rates": "rate", "profiles": "profile",
               "blanks": "missing", "treat": "treated"}
    return [aliases.get(t, t) for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOP]


class LocalTfidf(Embeddings):
    """Deterministic word embeddings of documents using a corpus vocabulary."""
    def __init__(self, texts):
        df = Counter(t for text in texts for t in set(terms(text)))
        self.weights = {t: 1 + math.log((1 + len(texts)) / (1 + df[t])) for t in sorted(df)}

    def embed_query(self, text):
        counts = Counter(terms(text))
        v = [math.log1p(counts[t]) * w for t, w in self.weights.items()]
        norm = math.sqrt(sum(x*x for x in v)) or 1
        return [x / norm for x in v]

    def embed_documents(self, texts):
        return [self.embed_query(t) for t in texts]


class Search:
    def __init__(self):
        self.docs = passages()
        self.texts = [d.metadata["title"] + " " + d.page_content for d in self.docs]
        self.encoder = LocalTfidf(self.texts)
        vectors = np.asarray(self.encoder.embed_documents(self.texts), dtype="float32")
        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)

    def artifacts(self):
        binary = faiss.serialize_index(self.index).tobytes()
        manifest = dict(archive_sha256=ARCHIVE, model=MODEL, dimensions=self.index.d,
                        packages={name: version(name) for name in
                                  ("faiss-cpu", "langchain-core", "langchain-text-splitters", "numpy")},
                        index_sha256=digest(binary), count=len(self.docs),
                        passages=[dict(id=d.id, **d.metadata) for d in self.docs])
        return {"notes.faiss": binary,
                "manifest.json": (json.dumps(manifest, sort_keys=True, indent=2) + "\n").encode()}

    def build(self, directory=CACHE):
        directory.mkdir(parents=True, exist_ok=True)
        if directory.is_symlink() or directory.resolve() != directory.absolute():
            raise ValueError("Use a local index directory.")
        for name, data in self.artifacts().items():
            path = directory / name
            if path.is_symlink():
                raise ValueError("Unexpected index link.")
            if not path.exists() or path.read_bytes() != data:
                with NamedTemporaryFile(dir=directory, delete=False) as fp:
                    fp.write(data)
                Path(fp.name).replace(path)

    @classmethod
    def verified(cls, directory=CACHE):
        # Tiny collection. Recreate in RAM and compare bytes, never parse an untrusted binary.
        engine = cls()
        for name, data in engine.artifacts().items():
            path = directory / name
            if path.resolve() != path.absolute() or not path.is_file() or path.stat().st_size != len(data) or path.read_bytes() != data:
                raise ValueError("Local index missing or stale. Review the sources and rebuild.")
        return engine

    def edition_hits(self, request):
        if request.error:
            return []
        found = []
        for topic in request.topics:
            query = f"PSL {request.number} {editions.TITLES[topic]}"
            vector = np.asarray([self.encoder.embed_query(query)], dtype="float32")
            scores, ids = self.index.search(vector, len(self.docs))
            for score, idx in zip(scores[0], ids[0]):
                doc = self.docs[idx]
                if (doc.metadata["season"] == f"PSL {request.number}"
                        and doc.metadata.get("topic") == topic and score > 0):
                    found.append(dict(id=doc.id, score=round(float(score), 4),
                                      text=doc.page_content, **doc.metadata))
                    break
        if len(found) != len(request.topics):
            raise ValueError("Missing verified edition evidence.")
        return found

    def search(self, question, *, season=None, k=3):
        if (not isinstance(question, str) or not question.strip() or len(question) > 400
                or type(k) is not int or not 1 <= k <= 5):
            raise ValueError("Supply a question of 1 to 400 characters and k from 1 to 5.")
        request = editions.intent(question, season)
        if request:
            rows = self.edition_hits(request)
            return ("evidence", rows[:k]) if rows else ("no_edition", [])
        q = question.lower()
        if season is not None or re.search(r"\b(?:season|edition)s?\b|\bpsl[\s-]*(?:\d+|[ivx]+)\b|\b(?:19|20)\d{2}\b", q):
            return "no_edition", []
        outside = (r"\b(rules?|ipl|football|trophies|birthday|captain|captaincy|world cup|squad|"
                   r"countries|country|wives|wife|income|home town|height|religion|retirement|"
                   r"super overs?|champions?|finals?|toss|weather|points table|net run rate|"
                   r"standings|auction|birth|born|age|salary|live)\b")
        if re.search(outside, q):
            return "unsupported", []
        person = r"\b(babar|david|rashid|wahab|irfan|multan|islamabad|lahore|karachi|peshawar)\b"
        metric = r"\b(runs?|score|strike rate|average|economy|wickets?|wins?|centuries|sixes)\b"
        exact = r"\b(how many|kitne|kitni|total (?:runs|score)|exact|highest scorer|scored|score of)\b"
        if re.search(exact, q) or (re.search(person, q) and re.search(metric, q)):
            return "needs_statistics", []
        keys = set(terms(q))
        if not keys:
            return "weak", []
        vector = np.asarray([self.encoder.embed_query(q)], dtype="float32")
        scores, ids = self.index.search(vector, len(self.docs))
        hits = []
        for score, idx in zip(scores[0], ids[0]):
            if self.docs[idx].metadata["season"] is not None:
                continue
            overlap = keys.intersection(terms(self.texts[idx]))
            if score < 0.16 or len(overlap) / len(keys) < 0.55:
                continue
            if len(overlap) < 2 and not overlap.intersection({"overs", "dash", "asterisk", "t01", "t02", "irfan", "quetta", "economy"}):
                continue
            doc = self.docs[idx]
            hits.append(dict(id=doc.id, score=round(float(score), 4),
                             text=doc.page_content, **doc.metadata))
        if not hits:
            return "weak", []
        if any(h["conflict"] for h in hits):
            return "conflict", [h for h in hits if h["conflict"]][:k]
        return "evidence", hits[:k]
