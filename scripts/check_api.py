"""Exercise the API on a temporary loopback port. No persistent server or external traffic."""
from http.client import HTTPConnection
import json
from math import isclose
from socket import socket
from threading import Thread
from time import monotonic, sleep
from urllib.parse import urlencode

import uvicorn

from analysis.check_metrics import REFERENCE, verify_reference
from analysis.clean_dataset import load_table
from backend.main import app
from scripts.setup_dataset import load_manifest, require

OVERVIEW = "/api/v1/overview"


def fetch(port, path, expected=200, **params):
    target = path + ("?" + urlencode(params) if params else "")
    connection = HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        connection.request("GET", target)
        response = connection.getresponse()
        require(response.status == expected, f"{target} returned HTTP {response.status}")
        result = json.loads(response.read())
        json.dumps(result, allow_nan=False)
        print(f"GET {target} -> {response.status}", flush=True)
        return result
    finally:
        connection.close()


def check(port):
    require(fetch(port, "/health")["status"] == "ok", "Data unavailable")
    options = fetch(port, "/api/v1/filters")
    require("Rawalpindi" in options["venues"] and not options["supports_season"], "Check filters")
    paths = fetch(port, "/openapi.json")["paths"]
    require(all("get" in paths[p] for p in (OVERVIEW, "/api/v1/filters", "/health")), "Check OpenAPI")
    expected = verify_reference({"T01": load_table("T01")}, load_manifest())
    params = dict(source="T01", **REFERENCE.active())
    for year, n, runs, balls, value in ((2023, 3, 711, 355, expected["value"]), (2024, 2, 428, 240, 10.7)):
        params["year"] = year
        result = fetch(port, OVERVIEW, **params)
        rate = result["team_run_rate"]
        require(result["filters"]["year"] == year and result["source"] == "T01"
                and (rate["rows"], rate["numerator"], rate["denominator"]) == (n, runs, balls)
                and isclose(rate["value"], value, rel_tol=0, abs_tol=1e-12), "Unexpected overview rate")
        print(f"PASS: {year} | {n} selected innings | {runs} runs | {balls} balls | {value:.2f} runs per over")
    params["year"] = 2018
    empty = fetch(port, OVERVIEW, **params)
    require(empty["team_run_rate"]["reason"] == "no_records"
            and empty["team_run_rate"]["value"] is None, "Expected an empty selection")
    fetch(port, OVERVIEW, 422, season=2023)
    print("PASS: valid empty selection and unsupported season handled separately.")
    check_explorer(port, paths)


def check_explorer(port, paths):
    """Cross-check selected records on the actual loopback service."""
    prefix = "/api/v1/"

    def get(path, expected=200, **params):
        return fetch(port, prefix + path, expected, **params)

    routes = ("teams", "teams/compare", "players", "players/{source}/{source_row}",
              "comparison", "matches", "leaderboards", "stats")
    require(all("get" in paths[prefix + path] for path in routes), "Missing explorer route")
    team = get("teams", team="Quetta")["items"][0]
    wins = next(m["value"] for m in team["metrics"] if m["metric_id"] == "decided_wins")
    require((wins, team["timeline_wins"]["value"], team["wins_disagree"]) == (44, 43, True),
            "Check separate win counts")
    filters = dict(team="Multan Sultans", opponent="Quetta Gladiators", venue="Rawalpindi", year=2023)
    comparison = get("teams/compare", **filters)
    matches = get("matches", **filters)
    require(matches["total"] == comparison["candidate_fixtures"] == 1, "Check pairing")
    scores = [row["team_runs"] for row in matches["items"][0]["innings"]]
    require(scores == [262, 253] == [side["team_runs"]["value"] for side in comparison["sides"]],
            "Head-to-head score mismatch")
    print("PASS: T03 and L01 wins remain separate | Multan 262 and Quetta 253 in one candidate fixture")

    bats = get("leaderboards", source="B02", metric_id="bat_runs", page_size=2)["items"]
    require(bats[0]["value"] == 3504 and bats[0]["label"].startswith("Babar Azam "), "Check batter")
    bowl = get("leaderboards", source="W02", metric_id="bowl_economy", page_size=1)["items"][0]
    require(bowl["label"].startswith("Rashid Khan ") and round(bowl["value"], 2) == 6.14,
            "Check economy order")
    irfan = get("players", source="W02", search="Mohammad Irfan")
    require(irfan["total"] == 2 and all(r["review_identity"] for r in irfan["items"]), "Check names")
    first, second = (x["source_row"] for x in bats)
    profile = get(f"players/B02/{first}")
    player = profile["item"]
    require(comparison["outcomes"]["team_wins"] == 1, "Check selected fixture outcome")
    require(sum(b["frequency"] for b in profile["distribution"]["bins"]) == 150, "Check distribution")
    require(len(profile["examples"]["points"]) == 9, "Check separate B01 label selection")
    pair = get("comparison", source="B02", left=first, right=second)
    require(pair["left"] == player and pair["right"]["label"] == bats[1]["label"], "Check profiles")
    print("PASS: batting and economy rankings | two distinct Irfan entries | profiles and comparison")

    params = dict(source="T01", metric_id="team_run_rate", team="Multan", venue="Rawalpindi")
    yearly = get("stats", group_by="year", **params)
    rates = {g["key"]: g["measure"] for g in yearly["groups"]}
    for year in (2023, 2024):
        require(rates[year] == get("stats", year=year, **params)["summary"], "Check year grouping")
    require(round(rates[2023]["value"], 2) == 12.02 and rates[2024]["value"] == 10.7,
            "Reference rates differ")
    get("players/B02/99999", 404)
    get("stats", 422, group_by="season", **params)
    get("matches", 422, page_size=51)
    print("PASS: yearly rates 12.02 and 10.70 | missing row 404 | unsupported grouping and page size 422")


def main():
    config = uvicorn.Config(app, host="127.0.0.1", port=0, lifespan="on", access_log=False,
                            log_level="warning", ws="none", loop="asyncio")
    server = uvicorn.Server(config)
    with socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
        worker = Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        worker.start()
        try:
            deadline = monotonic() + 20
            while worker.is_alive() and not server.started and monotonic() < deadline:
                sleep(.05)
            require(server.started, "Local API did not start")
            check(port)
        finally:
            server.should_exit = True
            worker.join(timeout=10)
        require(not worker.is_alive(), "Check local server shutdown")
    print("PASS: temporary loopback server stopped.")


if __name__ == "__main__":
    main()
