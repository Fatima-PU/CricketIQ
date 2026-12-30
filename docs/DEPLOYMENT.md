# CricketIQ release review

**Current release, 30 December 2026.** [Open CricketIQ](https://cricketiq-production-435498a7.up.railway.app/?v=19#welcome). The combined service passed the [Railway checks](PUBLIC.md). See [test evidence](../reports/testing.md#final-review) for the exact dataset and checks.

## Historical review of the separate API deployment

The notes below record the earlier design and its constraints. The current combined build uses a single origin and its own launch procedure. Follow [the current guide](PUBLIC.md) for the deployed version.

**28 December 2026 · R7–R9 · Local demonstration ready. Public deployment blocked.**

The React build can be served as static files. The browser still needs FastAPI, the assigned v1 tables and the local search index. No service, live URL, billing setup or hosted test is recorded. [PR 11](https://github.com/Fatima-PU/CricketIQ/pull/11) merged Docker support into GitHub. It did not deploy an application.

## Earlier two-host limitations

1. The [API origin validator](../backend/main.py) accepts loopback origins only. An exact hosted HTTPS origin raised a configuration error in a local test. Leaving loopback defaults would instead block cross-origin browser access. The [client](../frontend/src/api.ts) and [assistant](../frontend/src/ask.ts) also default to the viewer's own computer.
2. Git excludes the processed tables. The [image](../Dockerfile) expects a read-only v1 folder at runtime. With that snapshot absent, both health and filters returned HTTP 503 locally. A Git build alone cannot bootstrap those records.
3. The assigned archive remains the source for analytics. The separate Cricsheet archive is for prediction only. Public redistribution, repository visibility, provider account limits and the public abuse controls have not been confirmed. Keep the local demo until the owner resolves them.

## Hosting comparison

Official pages reviewed 28 December 2026. Render is a candidate for a coursework preview. No account was connected. Verify prices, quotas and available compute again before any decision.

| Question | [Render Static Site](https://render.com/docs/static-sites) | [Render Docker web service](https://render.com/docs/docker) |
| --- | --- | --- |
| Workload | CDN serves the Vite build. No persistent Python process. | One Linux amd64 Uvicorn worker runs the API and local CPU retrieval. Confirm architecture and build capacity on the selected service. |
| Size and memory | Local dist had 13 files, 819,594 bytes total. Largest was 390,430 bytes. Build memory and hosted build time unmeasured. | The [pricing table](https://render.com/pricing) lists 512 MB on Free. One Linux API process peaked at about 122 MiB in our small smoke run. Worker peaks under traffic, container memory, CPU throttling and build limits remain unverified. |
| State | Rebuild on public API address changes. Never upload CSVs, the FAISS index or local settings to the static site. | 219,337 bytes in 14 v1 files. The Step 19 Linux index used 105,537 bytes plus a 36,278-byte manifest for 59 notes and 447 dimensions. Remeasure the container before hosting. Free storage is ephemeral with no persistent disk. A laptop bind mount cannot follow the app. |
| Availability | Cached assets may load while API requests are still waking the service. Offer retry. | [Free service limits](https://render.com/docs/free) describe sleep after 15 idle minutes, roughly a minute to wake and 750 shared instance hours per workspace each month. Exhaustion can suspend services. No production uptime assumption. |
| Expense | Check outbound traffic, build minutes and auto-deploy settings before linking Git. | Compute may be eligible for a zero-price tier. Shared build and bandwidth overages, storage or an upgrade can cost money. Check account billing and spend controls first. No cost guarantee. |

Measurements came from the isolated Linux copy with Python 3.12.16, the minimal runtime lock, a local snapshot and a production frontend served over loopback. The API process high-water mark was 125,024 KiB from Linux procfs after HTTP and Chromium checks. These figures exclude Docker layers, browser memory and load tests. [Windows container results](../reports/testing.md) are separate.

**Inference.** Local TF-IDF, FAISS and the statistics endpoint need no paid embeddings, LLM API key or per-request model call. Leave generation disabled. A subsequent [local trial](../reports/assistant.md) verified optional Ollama extraction on Linux. No hosted model or resource budget has been verified. A remote model would require separate privacy, latency, token pricing and spending review. Review [season source permissions](PSL.md) before public use. The [prediction update](MODEL_CARD.md) adds a second local artifact. Include a read-only forecast mount alongside v1. The earlier resource measurements predate this addition.

## GitHub and data review

Use the single [Fatima-PU/CricketIQ repository](https://github.com/Fatima-PU/CricketIQ). The [board](STATUS.md) records earlier work and limitations. The supplied history shows PRs 8–11 for the data gap, retrieval, assistant and Docker. The feature branch for this review starts at the PR 11 merge d874acb. The local review checks reachable refs. It cannot establish GitHub visibility, remote-only refs, issue status, branch protection or CI approval.

Run from the root of a complete checkout, including again after staging. Inspect the staged changes locally before any later publication.

```powershell
.\.venv\Scripts\python.exe -B -m scripts.check_release
git diff --cached --stat
git diff --cached --check
```

The [local screen](../scripts/check_release.py) checks reachable commits, tags and blobs, historical names including deleted paths, the index and visible working files. It flags data, generated artifacts, model and credential paths, objects over 5 MiB and selected credential patterns. The size threshold is a project review choice. Oversized objects trigger review before content inspection. Findings print only counts. Ignored untracked files, reflogs, detached remote objects and external LFS payloads are outside this check. Pattern matching can miss secrets or flag harmless examples. Review any finding privately. Revoke or rotate an exposed credential immediately and follow [GitHub guidance](https://docs.github.com/en/code-security/concepts/secret-security/secret-scanning) before proceeding.

**Data attribution.** See the [source record](DATA_SOURCE.md). Muhammad Khalid's [Pakistan Super League Datasets](https://www.kaggle.com/datasets/muhammadkhalid/pakistan-super-league-datasets) credits ESPNcricinfo. The project records CC BY 4.0. The card's license field could not be independently re-read during this review. Confirm terms and upstream rights before any public data service. Keep source credit, the [license link](https://creativecommons.org/licenses/by/4.0/) and a notice that CricketIQ cleans fields, calculates rates and links provisional fixtures. Check attribution on the UI and API. Keep complete tables, ZIPs, generated indexes and credentials outside Git. Keep the prediction dataset separate. Credit Cricsheet under [ODC-By 1.0](https://cricsheet.org/licensing/).

## Configuration

| Variable | Where and when | Local setting or future requirement |
| --- | --- | --- |
| VITE_API_BASE_URL | Frontend build | http://127.0.0.1:8000 locally. Later use the approved HTTPS API origin without /api/v1. Rebuild after changes. [Vite exposes these values](https://vite.dev/guide/env-and-mode) to the browser. |
| NODE_VERSION | Static build only | Use a tested [Node 24 version](https://render.com/docs/node-version). Windows used 24.13.1. |
| FRONTEND_ORIGIN | API startup | http://127.0.0.1:5173 locally. First add and test an exact HTTPS allowlist for a future separate host. No wildcard. |
| DATA_DIR | API startup | data/processed on host or /app/data/processed in Docker. The loader appends v1. |
| PORT | Future [Render port setting](https://render.com/docs/web-services) | Set to 8000 to match the fixed image command and health check. Render defaults to 10000. Changing PORT alone does not reconfigure Uvicorn. |
| LLM_PROVIDER, LLM_MODEL | Optional host process | Leave unset for retrieval. Never enter credentials in Vite settings, Docker build arguments or Git. |

## Build and rehearse locally

Use the [fresh checkout setup](../README.md#set-up-a-fresh-checkout) and [retrieval setup](RAG.md) once if needed. Use the existing project environment on a prepared machine. Only on a fresh machine, restore the instructor's exact ZIP with the [assigned data instructions](../README.md#set-up-and-inspect-the-assigned-data), build the tables with `python -B -m analysis.clean_dataset --write` and run `python -B -m scripts.check_retrieval --build` using that environment. For an unprepared frontend use `npm.cmd --prefix frontend ci --ignore-scripts --include=dev --include=optional`. Prepare packages, the bundle and the tagged Docker image while online. Run the following from the project root in PowerShell.

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py -B -m scripts.setup_dataset
& $py -B -m analysis.clean_dataset --check
& $py -B -m scripts.check_retrieval --check
& $py -B -m scripts.check_overview_contract --check
& $py -B -m pytest tests/test_release.py tests/test_integration.py -q -p no:cacheprovider
$env:VITE_API_BASE_URL = 'http://127.0.0.1:8000'
npm.cmd --prefix frontend run typecheck
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run build
docker build --platform linux/amd64 -t cricketiq-api:demo-d874acb .
```

Stop on the first failure. Keep the known-good dist, matching snapshot, lock, image ID and Git revision together locally. Use separate terminals. The loopback server serves only built assets. It is for demonstration only.

**Terminal 1 with Docker Desktop in Linux mode**

```powershell
$v1 = (Resolve-Path .\data\processed\v1).Path
$forecast = (Resolve-Path .\data\processed\forecast).Path
docker run --rm --pull=never --platform linux/amd64 --read-only --tmpfs /tmp:rw,nosuid,size=64m -p 127.0.0.1:8000:8000 --mount "type=bind,src=$v1,dst=/app/data/processed/v1,readonly" --mount "type=bind,src=$forecast,dst=/app/data/processed/forecast,readonly" cricketiq-api:demo-d874acb
```

**Fallback for Terminal 1 if Docker is unavailable**. Use the previously prepared host environment, tables and index.

```powershell
$env:DATA_DIR = 'data/processed'
$env:FRONTEND_ORIGIN = 'http://127.0.0.1:5173'
$env:LLM_PROVIDER = ''
$env:LLM_MODEL = ''
.\.venv\Scripts\python.exe -B -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

**Terminal 2**

```powershell
.\.venv\Scripts\python.exe -B -m scripts.check_container --port 8000
.\.venv\Scripts\python.exe -B -m http.server 5173 --bind 127.0.0.1 --directory frontend/dist
```

Open the [local dashboard](http://127.0.0.1:5173/). Confirm health v1. Choose Highest totals, 2023, Multan Sultans, all opponents, Rawalpindi. Expect 711 runs on 355 legal balls and 12.02 runs per over. Ask the assistant for the same T01 rate, then ask for batting strike rate and expand the Definitions citation. In 2018 expect no listed innings for those filters. Rehearse without internet before the presentation. Ctrl+C stops each foreground process.

## Earlier two-host checklist

1. Check visibility in the chosen GitHub account. Use public visibility only when appropriate, or document instructor-approved access. Review PR changes, findings and attribution. Keep one repository and review the exact revision.
2. Confirm account quotas, region, build resources and all charges. Keep automatic deploys off until approval. Do not proceed if the account would incur unapproved costs.
3. Resolve both technical blockers in a later reviewed change. Add exact hosted-origin validation with positive and negative preflight tests. Arrange an approved private, versioned artifact for the assigned snapshot with integrity verification against trusted hashes before API startup. A startup fetch would need implementation, limited credentials, timeouts, safe extraction and fail-closed health checks on each cold start. No remote downloader exists today. Plan request limits, monitoring and abuse controls. CORS alone does not protect an API.
4. Only after approval, configure a Docker web service from the repository root with Dockerfile, health path /health, PORT 8000 and the approved settings. The current image launch command is `python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --no-access-log`. Integrate the snapshot bootstrap before it. Verify healthy startup and restart with the approved artifact.
5. On the static service set the root to frontend, build with `npm ci --ignore-scripts --include=dev --include=optional && npm run build` and publish dist only. Set the actual public API base and allow the exact UI origin on the server. Verify HTTPS, allowed and rejected origins, health and the browser checks above. A status page alone cannot validate the data path.
6. Record a public link only after a separate read-only check from the hosted UI to the real backend. Record date, revision, service plan, response and limitations. **Hosted verification pending.** No deployed URL was supplied.

**Rollback.** If smoke tests, integrity or attribution fail, halt rollout and restrict access. Restore the last verified API image, matching v1 artifact, settings and static build together. Use the provider's [rollback](https://render.com/docs/rollbacks) where available and recheck configuration separately. Repeat health, browser and citation checks before reopening. Without a verified hosted version keep the service offline and use the local pair. Never force-push or rewrite history as part of this procedure.
