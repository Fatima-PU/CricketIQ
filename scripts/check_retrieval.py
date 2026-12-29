"""Build or check the local evidence search. No answer generation."""
import argparse
import json

from backend.retrieval import Search

EXPECTED = {
    "PSL 8 standings on equal points": "psl8-equal",
    "Who won the PSL 11 final?": "psl11-final",
    "PSL 2024 player of the tournament": "psl9-award",
    "PSL 8 ka final kis ne jeeta?": "psl8-final",
    "PSL XI team sheets before the toss": "psl11-lineup",
    "PSL IX playoff format": "psl9-playoffs",
    "PSL 8 net run rate": "psl8-nrr",
    "PSL 9 reserve day": "psl9-reserve",
    "PSL 8 super overs": "psl8-super",
    "PSL 11 league points": "psl11-points",
    "What is batting strike rate?": "strike",
    "Team run rate formula": "rate",
    "How is batting average calculated?": "average",
    "How is bowling economy calculated?": "economy",
    "Why keep Mohammad Irfan entries separate?": "identity",
    "How are candidate fixture keys formed?": "fixture",
    "What does a dash mean?": "missing",
    "How do overs convert to legal balls?": "overs",
    "Why are wickets missing?": "wickets",
    "What are T01 and T02?": "selection",
    "What is the dataset coverage?": "coverage",
    "Babar Azam profile": "batters",
    "Rashid Khan profile": "bowlers",
    "Multan Sultans profile": "teams",
    "Which team aliases refer to Karachi Kings?": "alias",
    "What does a star after a score mean?": "star",
    "What is the decided win percentage formula?": "percentage",
    "Tied matches and missing winners": "ties",
}
LIMITS = {
    "PSL 10 standings on equal points": "no_edition",
    "PSL 8 final in 2024": "no_edition",
    "PSL 12 winner": "no_edition",
    "PSL 11 strike rate": "no_edition",
    "Bowling economy in 2023": "no_edition",
    "Who won the final?": "unsupported",
    "Weather in Lahore": "unsupported",
    "How many runs did Babar Azam score?": "needs_statistics",
    "Quetta Gladiators wins": "conflict",
    "Quantum mechanics": "weak",
    "runs": "weak",
}


def evaluate(engine):
    top1 = hits = limits = 0
    for query, target in EXPECTED.items():
        status, rows = engine.search(query)
        notes = [r["note"] for r in rows] if status == "evidence" else []
        top1 += notes[:1] == [target]
        hits += target in notes
        print("HIT" if target in notes else "MISS", query, "->", notes)
    for query, target in LIMITS.items():
        status, rows = engine.search(query)
        ok = status == target and (bool(rows) and all(r["conflict"] for r in rows)
                                   if target == "conflict" else not rows)
        limits += ok
        print("OK" if ok else "FAIL", query, "->", status)
    print(f"Top 1 {top1}/{len(EXPECTED)} | Top 3 {hits}/{len(EXPECTED)} | Limits {limits}/{len(LIMITS)}")
    return top1 == hits == len(EXPECTED) and limits == len(LIMITS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--build", action="store_true")
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--query")
    parser.add_argument("--season")
    args = parser.parse_args()
    if args.build:
        Search().build()
    engine = Search.verified()
    if args.query is not None:
        status, results = engine.search(args.query, season=args.season)
        print(json.dumps({"status": status, "results": results}, indent=2))
    else:
        print(f"Local FAISS | {engine.index.ntotal} passages | {engine.index.d} dimensions")
        if not evaluate(engine):
            raise SystemExit("Retrieval check failed. Review queries above.")


if __name__ == "__main__":
    main()
