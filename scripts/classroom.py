"""Serve the local classroom bundle and FastAPI on the same loopback port."""
from pathlib import Path
import os
import sys
import subprocess
import tempfile
import webbrowser
from fastapi.staticfiles import StaticFiles
import uvicorn
from backend.main import app
from backend.forest import load
from scripts.setup_dataset import ROOT

PORT = int(os.getenv("CRICKETIQ_DEMO_PORT", "8765"))
if PORT not in {8765, 8766}:
    raise SystemExit("Use the port chosen for the classroom build.")
BASE = f"http://127.0.0.1:{PORT}/"


def check_selection(answer, topic, formula):
    if answer.get("mode") != "local_extract":
        raise SystemExit(f"No verified local excerpt for {topic}. Check Ollama, the model and the index.")
    refs = answer.get("citations") or []
    text = answer.get("message", "")
    if (len(refs) != 1 or refs[0]["path"] != "docs/METRICS.md"
            or not refs[0]["id"].startswith(topic + "-")
            or not text or text not in refs[0]["text"] or formula not in text):
        raise SystemExit(f"Check the formula and source for {topic}.")
    print(f"PASS {topic} | local_extract | docs/METRICS.md line {refs[0]['line']}")


def check_ollama(client, strike):
    check_selection(strike, "strike", "Multiply batter runs by 100 and divide by balls faced.")

    def ask(question):
        return client.post("/api/v1/assistant", json={"question": question}).raise_for_status().json()

    economy = ask("Explain bowling economy and show Rashid Khan's economy.")
    check_selection(economy, "economy", "Multiply conceded runs by six and divide by legal balls.")
    stats = economy.get("stats") or {}
    summary = stats.get("summary") or {}
    if (stats.get("source") != "W02" or (stats.get("identity") or {}).get("source_row") != 18
            or summary.get("metric_id") != "bowl_economy" or summary.get("value") is None
            or round(summary["value"], 2) != 6.14):
        raise SystemExit("Rashid Khan statistic mismatch.")
    average = ask("How is batting average calculated?")
    check_selection(average, "average", "Divide runs by dismissals to calculate batting average.")
    print("PASS Ollama | 3 cited formulas | Rashid Khan W02 row 18 = 6.14")


def main():
    if "--ollama" not in sys.argv:
        return serve(ROOT / "artifacts/demo")
    os.environ.update(LLM_PROVIDER="ollama", LLM_MODEL="qwen2.5:0.5b")
    print("Local Qwen enabled. Check for 'Local model' on cited answers. Retrieval fallback available.")
    artifacts = ROOT / "artifacts"
    artifacts.mkdir(exist_ok=True)
    # Build only from this checkout. Keep generated files separate from frontend/dist.
    with tempfile.TemporaryDirectory(prefix="chat-", dir=artifacts) as folder:
        npm = "npm.cmd" if os.name == "nt" else "npm"
        args = [npm, "run", "build", "--", "--outDir", "../artifacts/" + Path(folder).name]
        result = subprocess.run(args, cwd=ROOT / "frontend",
                                env=dict(os.environ, VITE_API_BASE_URL=BASE.rstrip("/")))
        if result.returncode:
            raise SystemExit("The frontend build failed. Check the first build error.")
        return serve(Path(folder))


def serve(folder):
    if not (folder / "index.html").is_file():
        raise SystemExit("Build classroom assets first. See README.md.")
    load()
    app.mount("/", StaticFiles(directory=folder, html=True), name="classroom")
    if "--check" in sys.argv:
        from fastapi.testclient import TestClient
        with TestClient(app) as c:
            assert c.get("/").status_code == 200
            assert c.get("/health").json()["status"]=="ok"
            answer=c.post("/api/v1/assistant",json={"question":"What is batting strike rate?"}).json()
            assert answer["citations"][0]["path"]=="docs/METRICS.md"
            print("Evidence mode:", answer["mode"])
            if "--ollama" in sys.argv:
                check_ollama(c, answer)
            if "--require-model" in sys.argv and answer["mode"] != "local_extract":
                raise SystemExit("No verified local model extract. Check Ollama and the model tag. Offline chat remains available.")
            chat = c.post("/api/v1/assistant",json={"question":"Babar ne kitne runs banaye?"}).json()
            assert chat["stats"]["summary"]["value"] == 3504
            request={"first":"Multan Sultans","second":"Quetta Gladiators"}
            forecast=c.post("/api/v1/predict",json=request).json()
            assert round(forecast["first"]["probability"]*100,1)==68.8
            pred = c.post("/api/v1/assistant",json={"question":"Predict Multan vs Quetta"}).json()
            assert pred["forecast"] == forecast
            def lookup(text):
                return c.post("/api/v1/assistant", json={"question": text}).raise_for_status().json()
            rule = lookup("PSL 8 standings on equal points")
            assert rule["mode"] == "edition" and "16.10.2" in rule["citations"][0]["section"]
            recap = lookup("PSL 11 summary")
            assert [(r["season"], r["topic"]) for r in recap["citations"]] == [
                ("PSL 11", "final"), ("PSL 11", "award")]
            missing = lookup("PSL 10 standings on equal points")
            assert missing["mode"] == "notice" and not missing["citations"]
            print("PASS PSL archive | PSL 8 rule, PSL 11 recap, PSL 10 rule withheld")
            print("PASS local demo | UI assets, v1 data, citation, player and chat forecast")
        return

    class Classroom(uvicorn.Server):
        async def startup(self,sockets=None):
            await super().startup(sockets)
            if self.started:
                print("Open",BASE," | Press Ctrl+C to stop.",flush=True)
                try:
                    webbrowser.open(BASE)
                except (OSError,webbrowser.Error):
                    pass

    Classroom(uvicorn.Config(app,host="127.0.0.1",port=PORT,access_log=False)).run()


if __name__=="__main__":
    main()
