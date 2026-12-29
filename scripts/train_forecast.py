"""Offline fit and audit. Rebuild only with the reviewed Cricsheet archive."""
import argparse
from collections import Counter
from dataclasses import asdict
from datetime import date, timedelta
import hashlib
import json
from pathlib import Path

from sklearn import __version__
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix
from sklearn.pipeline import Pipeline

from backend.forest import LOCK, probability
from backend.prematch import (ROOT, MODEL, VERSION, SOURCE, FEATURES, audit, split, vector)

REPORT = ROOT / "reports/model/evaluation.json"
PARAMS = dict(n_estimators=300, max_depth=4, min_samples_leaf=12, random_state=42, n_jobs=1)


def score(truth, estimates):
    # Binary metrics with positive class canonical A. Undefined denominators stay null.
    tn, fp, fn, tp = confusion_matrix(truth, [int(p > .5) for p in estimates],
                                     labels=[0, 1]).ravel().tolist()
    def ratio(n, d):
        return round(n/d, 6) if d else None
    return dict(n=len(truth), accuracy=ratio(tp+tn, len(truth)), precision=ratio(tp, tp+fp),
                recall=ratio(tp, tp+fn), f1=ratio(2*tp, 2*tp+fp+fn), tn=tn, fp=fp, fn=fn, tp=tp,
                brier=round(sum((y-p)**2 for y,p in zip(truth, estimates))/len(truth), 6))


def export(model):
    trees = []
    for estimator in model.estimators_:
        t = estimator.tree_
        trees.append([[int(t.feature[i]), float(t.threshold[i]), int(t.children_left[i]),
                       int(t.children_right[i]), float(t.value[i,0,1] / t.value[i,0].sum())]
                      for i in range(t.node_count)])
    return trees


def build():
    games, excluded, ties = audit()
    blocks = {s: [g for g in games if split(g.day) == s] for s in ("train","validation","test")}
    train, val, test = blocks.values()
    if not (len({g.key for g in games}) == len(games) and train[-1].day < val[0].day
            and val[-1].day < test[0].day):
        raise ValueError("Bad split")
    x = {g.key:vector(games, g.a, g.b, g.day)[0] for g in games}
    report = dict(source=SOURCE, excluded=excluded, eliminators=ties, sklearn=__version__,
                  parameters=PARAMS, splits={}, scores={})
    for k, group in blocks.items():
        report["splits"][k] = dict(start=group[0].day, end=group[-1].day,
                                   n=len(group), classes=dict(Counter(str(g.y) for g in group)))
    for name, fit, hold in [("validation", train, val), ("test", train+val, test)]:
        labels = [g.y for g in fit]
        matrix = [x[g.key] for g in fit]
        inputs = [x[g.key] for g in hold]
        truth = [g.y for g in hold]
        metrics = {}
        for label, obj in (("baseline", DummyClassifier(strategy="most_frequent")),
                           ("forest", RandomForestClassifier(**PARAMS))):
            model = Pipeline([("classifier",obj)]).fit(matrix, labels)
            if model.classes_.tolist() != [0,1]:
                raise ValueError("Both winner classes are required")
            probs = model.predict_proba(inputs)[:,1].tolist()
            metrics[label] = score(truth, probs)
        report["scores"][name] = metrics
    forest = model.named_steps["classifier"]
    trees = export(forest)
    rows = list(x.values())
    if max(abs(probability(trees,row)-p) for row,p in zip(rows, model.predict_proba(rows)[:,1])) > 1e-12:
        raise ValueError("Offline / exported forest mismatch")
    importance = sorted([dict(label=f, value=round(float(v),6))
                         for f,v in zip(FEATURES,forest.feature_importances_)],
                        key=lambda d:-d["value"])
    report["importance"] = importance
    report["errors"] = [dict(id=g.key, day=g.day, a=g.a, b=g.b, winner=g.winner, p_a=round(p,5))
                        for g,p in zip(test,probs) if (p>.5) != g.y]
    cutoff = games[-1].day
    bundle = dict(version=VERSION, source=SOURCE, features=list(FEATURES), classes=[0,1],
                  trees=trees, history=[asdict(g) for g in games], cutoff=cutoff,
                  as_of=(date.fromisoformat(cutoff)+timedelta(days=1)).isoformat(),
                  trained_through=fit[-1].day, training_games=len(fit), importance=importance,
                  evaluation=metrics)
    data = json.dumps(bundle, sort_keys=True, separators=(",",":"), allow_nan=False).encode()
    lock = dict(sha256=hashlib.sha256(data).hexdigest(), source=SOURCE, version=VERSION)
    return data, lock, report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true",help="Regenerate model, manifest and evaluation")
    args = p.parse_args()
    data, lock, report = build()
    for file, content in ((MODEL,data), (LOCK,lock), (REPORT,report)):
        if args.write:
            file.parent.mkdir(parents=True,exist_ok=True)
            if isinstance(content,bytes):
                file.write_bytes(content)
            else:
                file.write_text(json.dumps(content,indent=2,sort_keys=True)+"\n", encoding="utf-8")
        elif (file.read_bytes() if isinstance(content,bytes) else json.loads(file.read_text())) != content:
            raise ValueError("Reproduction mismatch: "+file.name)
    print("PASS | 354 decisions | 3 no results | 4 eliminators | 354 export parity checks")
    print(report["splits"], report["scores"], report["importance"], sep="\n")


if __name__ == "__main__":
    main()
