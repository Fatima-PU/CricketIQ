"""Build and serve the same-origin classroom app. Nothing here uploads files."""
import argparse
from base64 import b64decode, b64encode
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic, sleep
from urllib.request import urlopen
import zlib

from scripts.setup_dataset import ROOT, require, plain_path

FILE = "cricketiq.txt"
LOCAL = ROOT / "artifacts" / FILE
NAMES = ("v1/manifest.json", "forecast/forest.json", *(
    f"v1/{k}.csv" for k in "B01 B02 B03 B04 F01 F02 L01 T01 T02 T03 W01 W02".split()
))
MAX_TEXT = 950_000
MAX_RAW = 2_000_000


def pack(folder):
    # An explicit list keeps the archive, .env, arbitrary extra files and raw data out.
    from backend.api_data import load_snapshot
    from backend.forest import load
    plain_path(folder)
    plain_path(folder / "forecast")
    for name in NAMES:
        plain_path(folder / name)
    load_snapshot(folder / "v1")
    load(folder / "forecast/forest.json")
    # Preserve exact original bytes, including line endings, for the existing hash checks.
    payload = {name: b64encode((folder / name).read_bytes()).decode() for name in NAMES}
    raw = json.dumps(payload, separators=(",", ":")).encode()
    result = b64encode(zlib.compress(raw, 9))
    require(len(raw) <= MAX_RAW and len(result) <= MAX_TEXT, "Review snapshot size.")
    return result


def restore(encoded, expected, folder):
    encoded = encoded.strip()
    require(len(encoded) <= MAX_TEXT and sha256(encoded).hexdigest() == expected,
            "Check the runtime file and CRICKETIQ_SHA256.")
    stream = zlib.decompressobj()
    raw = stream.decompress(b64decode(encoded, validate=True), MAX_RAW + 1)
    require(len(raw) <= MAX_RAW and stream.eof and not stream.unused_data, "Invalid snapshot.")
    items = json.loads(raw)
    require(isinstance(items, dict) and set(items) == set(NAMES), "Unexpected snapshot layout.")
    for parent in ("v1", "forecast"):
        (folder / parent).mkdir()
    for name in NAMES:
        with (folder / name).open("xb") as target:
            target.write(b64decode(items[name], validate=True))


def site(folder, dist):
    from fastapi.staticfiles import StaticFiles
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.responses import PlainTextResponse
    from backend.main import create_app
    from backend.retrieval import Search
    Search.verified()
    require((dist / "index.html").is_file(), "Missing UI build.")
    api = create_app(data_dir=folder)
    # The original localhost policy stays unchanged in the development server.
    api.user_middleware = [m for m in api.user_middleware if m.cls is not CORSMiddleware]

    @api.get("/ready", include_in_schema=False)
    def ready():
        ok = api.state.snapshot is not None and api.state.forecast is not None
        return PlainTextResponse("ready" if ok else "unavailable", status_code=200 if ok else 503)

    api.mount("/", StaticFiles(directory=dist, html=True), name="web")
    return PublicApp(api)


class PublicApp:
    """Limit public requests before parsing JSON. One worker and one shared API budget."""
    def __init__(self, app):
        self.app, self.start, self.count = app, monotonic(), 0

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        from starlette.responses import PlainTextResponse

        async def reject(status):
            await PlainTextResponse("Request declined", status_code=status)(scope, receive, send)

        path = scope["path"]
        if path.startswith(("/docs", "/redoc", "/openapi.json")):
            return await reject(404)
        if path.startswith("/api/"):
            now = monotonic()
            if now - self.start >= 60:
                self.start, self.count = now, 0
            self.count += 1
            if self.count > 360:
                return await reject(429)
        if scope["method"] == "POST":
            if path not in ("/api/v1/assistant", "/api/v1/predict"):
                return await reject(405)
            if dict(scope["headers"]).get(b"content-type", b"").lower().split(b";")[0].strip() != b"application/json":
                return await reject(415)
            body = bytearray()
            while True:
                msg = await receive()
                if msg["type"] == "http.disconnect":
                    return
                body.extend(msg.get("body", b""))
                if len(body) > 16384:
                    return await reject(413)
                if not msg.get("more_body"):
                    break
            pending = True

            async def replay():
                nonlocal pending
                if pending:
                    pending = False
                    return {"type": "http.request", "body": bytes(body), "more_body": False}
                return await receive()
        else:
            replay = receive

        async def headers(event):
            if event["type"] == "http.response.start":
                event["headers"] = list(event.get("headers", [])) + [
                    (b"x-content-type-options", b"nosniff"), (b"referrer-policy", b"no-referrer"),
                    (b"content-security-policy", b"default-src 'self'; style-src 'self' 'unsafe-inline'; "
                     b"img-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")]
            await send(event)
        await self.app(scope, replay, headers)


def serve(local):
    import uvicorn
    os.environ.update(LLM_PROVIDER="", LLM_MODEL="")
    file = LOCAL if local else Path("/etc/secrets") / FILE
    with file.open("rb") as f:
        data = f.read(MAX_TEXT + 4)
    require(len(data) < MAX_TEXT + 4, "Oversized runtime file.")
    digest = sha256(data.strip()).hexdigest() if local else os.environ.get("CRICKETIQ_SHA256", "")
    with TemporaryDirectory(prefix="cricketiq-") as tmp:
        folder = Path(tmp).resolve()
        restore(data, digest, folder)
        app = site(folder, ROOT / "frontend/dist")
        uvicorn.run(app, host="127.0.0.1" if local else "0.0.0.0",
                    port=int(os.environ.get("PORT", "10000")), access_log=False,
                    limit_concurrency=32, timeout_keep_alive=5)


def docker_check():
    require(LOCAL.read_bytes() == pack(ROOT / "data/processed"), "Run --prepare first.")
    def docker(*args):
        return subprocess.check_output(["docker", *args], cwd=ROOT, text=True).strip()
    engine = os.getenv("DOCKER_HOST")
    if os.getenv("DOCKER_CONTEXT") or not engine:
        engine = docker("context", "inspect", "--format", "{{.Endpoints.docker.Host}}")
    require(engine.startswith(("npipe://", "unix://")), "Use a local Docker engine.")
    require(docker("info", "--format", "{{.OSType}}") == "linux", "Use Linux containers.")
    image = docker("build", "-q", "--platform", "linux/amd64", "-f", "Dockerfile.web", ".").splitlines()[-1]
    require(image.startswith("sha256:"), "Image build failed.")
    # Temporary directory is private. Its file must be readable by the non-root container UID.
    with TemporaryDirectory() as folder:
        mounted = Path(folder).resolve() / FILE
        mounted.write_bytes(LOCAL.read_bytes())
        if os.name != "nt":
            mounted.chmod(0o644)
        check_image(docker, image, mounted)


def check_image(docker, image, mounted):
    from scripts.check_container import smoke
    cid = docker("run", "--rm", "-d", "--platform", "linux/amd64", "--read-only",
                 "--tmpfs", "/tmp:rw,nosuid,size=64m", "--memory=512m", "--cap-drop=ALL",
                 "--mount", f"type=bind,src={mounted},dst=/etc/secrets/{FILE},readonly",
                 "-e", "CRICKETIQ_SHA256=" + sha256(mounted.read_bytes()).hexdigest(),
                 "-p", "127.0.0.1::10000", image)
    try:
        host, port = docker("port", cid, "10000/tcp").rsplit(":", 1)
        require(host == "127.0.0.1", "Check loopback binding.")
        deadline = monotonic() + 100
        while True:
            state = docker("inspect", "--format", "{{.State.Health.Status}}", cid)
            if state == "healthy":
                break
            require(state == "starting" and monotonic() < deadline, "Docker readiness failed.")
            sleep(2)
        with urlopen(f"http://127.0.0.1:{int(port)}/", timeout=10) as res:
            require(b'id="root"' in res.read(), "Missing React page.")
        smoke(int(port))
        print("PASS Docker web image and real HTTP requests on loopback.")
    finally:
        docker("stop", cid)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    for name in ("prepare", "docker", "local", "serve"):
        group.add_argument("--" + name, action="store_true")
    args = parser.parse_args()
    if args.prepare:
        payload = pack(ROOT / "data/processed")
        plain_path(LOCAL.parent)
        LOCAL.parent.mkdir(exist_ok=True)
        plain_path(LOCAL)
        with TemporaryDirectory(dir=LOCAL.parent) as temp:
            file = Path(temp) / FILE
            file.write_bytes(payload)
            if os.name != "nt":
                file.chmod(0o600)
            file.replace(LOCAL)
        print(f"Prepared artifacts/{FILE} ({len(payload)} bytes). Keep the contents private.")
        print("CRICKETIQ_SHA256=" + sha256(payload).hexdigest())
    elif args.docker:
        docker_check()
    else:
        serve(args.local)


if __name__ == "__main__":
    main()
