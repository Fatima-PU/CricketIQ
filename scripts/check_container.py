"""Check a running local API, or build and smoke-test an isolated local container."""
import argparse
from http.client import HTTPConnection
import json
import os
import shutil
import subprocess
import time
from urllib.parse import urlencode

from scripts.setup_dataset import ROOT, require


def smoke(port):
    def request(path, body=None):
        conn = HTTPConnection("127.0.0.1", port, timeout=20)
        try:
            conn.request("GET" if body is None else "POST", path,
                         None if body is None else json.dumps(body),
                         {"Content-Type": "application/json"} if body else {})
            response = conn.getresponse()
            require(response.status == 200, f"HTTP {response.status} on {path}")
            return json.loads(response.read())
        finally:
            conn.close()

    health = request("/health")
    require(health.get("status") == "ok" and health.get("data_version") == "v1", "Snapshot unavailable")
    filters = dict(year=2023, team="Multan Sultans", venue="Rawalpindi")
    overview = request("/api/v1/overview?" + urlencode(dict(source="T01", **filters)))
    rate = overview["team_run_rate"]
    require(overview["data_version"] == "v1" and overview["source"] == "T01" and overview["filters"] == filters
            and (rate["rows"], rate["numerator"], rate["denominator"]) == (3, 711, 355)
            and round(rate["value"], 2) == 12.02, "Overview mismatch")
    chat = request("/api/v1/assistant", {"question": "Multan Sultans run rate in Rawalpindi 2023 T01"})
    require(chat["stats"]["summary"] == rate and chat["stats"]["filters"] == filters, "Assistant mismatch")
    cite = request("/api/v1/assistant", {"question": "What is batting strike rate?"})
    require(cite["citations"] and cite["citations"][0]["path"] == "docs/METRICS.md"
            and cite["citations"][0]["section"] == "Definitions", "Missing local citation")
    rule = request("/api/v1/assistant", {"question": "PSL 8 standings on equal points"})
    require(rule["mode"] == "edition" and rule["citations"][0]["season"] == "PSL 8"
            and "16.10.2" in rule["citations"][0]["section"], "Edition mismatch")
    print("PASS: PSL 8 standings and source")
    pair = request("/api/v1/assistant", {"question":"Compare Babar Azam and Fakhar Zaman"})
    require(["Runs","3,504","2,525"] in pair["table"]["rows"], "Player comparison mismatch")
    top = request("/api/v1/assistant", {"question":"Top 5 wicket takers"})
    require(len(top["table"]["rows"]) == 5 and "W02" in top["table"]["source"], "Ranking mismatch")
    print("PASS: assistant comparison and wicket ranking")
    if (ROOT / "data/processed/forecast/forest.json").exists():
        a, b = "Multan Sultans", "Quetta Gladiators"
        f = request("/api/v1/predict", {"first":a,"second":b})
        r = request("/api/v1/predict", {"first":b,"second":a})
        require(f["first"] == r["second"] and f["second"] == r["first"]
                and f["evaluation"]["forest"]["n"] == 76, "Prediction mismatch")
        card = request("/api/v1/assistant", {"question":"Predict Multan vs Quetta"})
        require(card["forecast"] == f, "Assistant prediction mismatch")
        print("PASS: prediction reversal, holdout size and chat forecast")
    print("PASS: health v1 | T01 711 runs, 355 balls, 12.02 RPO | assistant and citation")


def docker(*args):
    return subprocess.check_output(["docker", *args], text=True, cwd=ROOT).strip()


def container():
    require(shutil.which("docker"), "Docker CLI unavailable. Container checks unrun.")
    host = os.environ.get("DOCKER_HOST")
    if os.environ.get("DOCKER_CONTEXT") or not host:
        host = docker("context", "inspect", "--format", "{{.Endpoints.docker.Host}}")
    require(host.startswith(("npipe://", "unix://")), "Use a local Docker engine.")
    require(docker("info", "--format", "{{.OSType}}") == "linux", "Use Linux containers.")
    folder = ROOT / "data/processed/v1"
    require(folder.resolve() == folder and (folder / "manifest.json").is_file() and "," not in str(folder),
            "Check the local v1 path and manifest.")
    print("Building the API for linux/amd64. The first build downloads the base image and wheels.", flush=True)
    image = docker("build", "--quiet", "--platform", "linux/amd64", ".").splitlines()[-1]
    require(image.startswith("sha256:"), "Missing local image ID.")
    print("Built", image, flush=True)
    extra = []
    model = folder.parent / "forecast"
    if (model / "forest.json").is_file():
        extra = ["--mount", f"type=bind,src={model},dst=/app/data/processed/forecast,readonly"]
    cid = docker("run", "--rm", "-d", "--platform", "linux/amd64", "--read-only",
                 "--tmpfs", "/tmp:rw,nosuid,size=64m", "--cap-drop=ALL", "--security-opt=no-new-privileges",
                 "--publish", "127.0.0.1::8000", "--mount", f"type=bind,src={folder},dst=/app/data/processed/v1,readonly", *extra, image)
    try:
        deadline = time.monotonic() + 90
        while True:
            state = docker("inspect", "--format", "{{.State.Health.Status}}", cid)
            if state == "healthy":
                break
            require(state == "starting" and time.monotonic() < deadline, "Health check failed. Verify the v1 mount.")
            time.sleep(2)
        address, port = docker("port", cid, "8000/tcp").rsplit(":", 1)
        require(address == "127.0.0.1", "Expected a loopback port.")
        smoke(int(port))
        print("PASS: container health check and real HTTP requests")
    finally:
        subprocess.run(["docker", "stop", "--time", "10", cid], check=True, stdout=subprocess.DEVNULL)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--port", type=int, help="Check an already running local API only")
    mode.add_argument("--docker", action="store_true", help="Build and run a temporary container")
    args = parser.parse_args()
    if args.docker:
        container()
    else:
        require(0 < args.port <= 65535, "Invalid port.")
        smoke(args.port)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, IndexError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"STOPPED: {error}") from None
