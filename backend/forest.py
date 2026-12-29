"""Predict from numeric nodes exported from a fitted sklearn pipeline. Never unpickle."""
import hashlib
import json
from pathlib import Path
from struct import pack, unpack

from backend.prematch import MODEL, SOURCE, VERSION, FEATURES, Game, vector

LOCK = Path(__file__).with_name("forecast_manifest.json")


def probability(trees, row):
    # sklearn's tree implementation casts prediction inputs to float32.
    values = unpack("6f", pack("6f", *row))
    total = 0.0
    for tree in trees:
        index = 0
        while True:
            feature, cut, left, right, prediction = tree[index]
            if left == -1:
                total += prediction
                break
            index = left if values[feature] <= cut else right
    return total / len(trees)


def load(path=MODEL, lock=LOCK):
    data = path.read_bytes()
    manifest = json.loads(lock.read_text(encoding="utf-8-sig"))
    if hashlib.sha256(data).hexdigest() != manifest["sha256"]:
        raise ValueError("Model integrity check failed")
    m = json.loads(data)
    if (m["version"] != VERSION or m["source"] != SOURCE or m["features"] != list(FEATURES)
            or m["classes"] != [0, 1] or not m["trees"]):
        raise ValueError("Model and feature versions differ")
    m["history"] = [Game(**g) for g in m["history"]]
    if len(m["history"]) != 354 or max(g.day for g in m["history"]) != m["cutoff"]:
        raise ValueError("Unexpected history")
    return m


def predict(m, first, second):
    features, a, b = vector(m["history"], first, second, m["as_of"])
    p = probability(m["trees"], features)
    a["probability"], b["probability"] = p, 1-p
    if a["team"] != first:
        a, b = b, a
    return dict(first=a, second=b, as_of=m["as_of"], cutoff=m["cutoff"],
                trained_through=m["trained_through"], training_games=m["training_games"],
                version=m["version"], sample=len(m["history"]), importance=m["importance"],
                evaluation=m["evaluation"])
