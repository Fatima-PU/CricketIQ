"""Serve the local classroom bundle and FastAPI on the same loopback port."""
from pathlib import Path
import sys
import webbrowser
from fastapi.staticfiles import StaticFiles
import uvicorn
from backend.main import app
from backend.forest import load
from scripts.setup_dataset import ROOT

BASE = "http://127.0.0.1:8765/"


def main():
    folder = ROOT / "artifacts/demo"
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
            request={"first":"Multan Sultans","second":"Quetta Gladiators"}
            forecast=c.post("/api/v1/predict",json=request).json()
            assert round(forecast["first"]["probability"]*100,1)==68.8
            print("PASS local demo | UI, v1 data, citation and forecast")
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

    Classroom(uvicorn.Config(app,host="127.0.0.1",port=8765,access_log=False)).run()


if __name__=="__main__":
    main()
