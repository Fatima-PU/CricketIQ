# CricketIQ on Render

**30 December 2026 • R7 and R9 • Public deployment required, live check pending**

Use a single [Docker web service](https://render.com/docs/docker) from the existing GitHub repository. [Dockerfile.web](../Dockerfile.web) builds React, copies its production files into the FastAPI runtime and builds the 59-passage index. All three client request paths use the browser origin. The development defaults and the local API-only Dockerfile still work independently.

## Before publishing

Confirm instructor access, the right to serve the derived data and attribution, and the service terms for your account. See [sources](DATA_SOURCE.md) and Data guide. The Kaggle license is recorded by the project. The data card could not be independently reread during this preparation. Keep raw files, the model, the runtime file and all credentials outside Git. A private runtime file keeps those files out of the repository. Anyone with the public URL can still query statistics and predictions.

Run from the prepared Windows checkout with Docker Desktop in Linux mode.

```powershell
.\.venv\Scripts\python.exe -B -m scripts.hosted --prepare
.\.venv\Scripts\python.exe -B -m scripts.hosted --docker
git check-ignore -- artifacts/cricketiq.txt
git status -sb -uall
```

The first command verifies the processed tables and model. It writes a private encoded file containing 12 processed CSVs, the manifest and the forecast JSON. Encoding provides no encryption. The second command builds the combined image, runs with a 512 MiB memory cap and probes the React entry, health, analytics, forecast and chat over loopback. It then stops the temporary container. Keep the matching file and SHA-256 together for restart and rollback. Do not paste the file in a chat, issue or pull request.

## Service settings

Review the changes and merge them into the existing main branch before using main as the deploy target. Sign in to the [Render dashboard](https://dashboard.render.com/), choose New, then Web Service. Connect only the intended repository and review the selected revision.

| Render setting | Value |
| --- | --- |
| Source | Fatima-PU/CricketIQ, main after the deployment change |
| Runtime | Docker |
| Root directory | Leave blank for the repository root |
| Dockerfile path | ./Dockerfile.web |
| Build context | Repository root |
| Docker command | Leave blank to use the image command |
| Instance | Free only if available and acceptable. Stop at any unapproved charge. |
| Auto-Deploy | Off for manual control |
| Health check path | /ready |
| Environment | CRICKETIQ_SHA256 set to just the 64 hexadecimal characters printed by --prepare |
| Secret Files | cricketiq.txt with the exact contents of artifacts/cricketiq.txt |

Under Advanced, set the health path, variable and secret file before deployment if available. If the creation form does not expose Secret Files, set it in the service Environment tab and redeploy. The service cannot start without both settings. In Notepad open the local file, select all, copy, paste into the secret file contents and clear the clipboard afterwards. Never put it into a VITE_ variable. No API key or database is required. Leave PORT at the Render default and do not configure FRONTEND_ORIGIN, DATA_DIR, LLM_PROVIDER or VITE_API_BASE_URL. The image sets the frontend to same-origin. Public chat uses local FAISS retrieval, citations and API tools. Ollama remains on the presentation laptop.

[Render's runtime files](https://render.com/docs/configure-environment-variables) share a 1 MB limit. [Docker secret files](https://render.com/docs/docker-secrets) are mounted under /etc/secrets. The image uses group 1000, excludes the file from the build context and restores the checked files into a temporary directory on every start. It serves only the React build as static files. The service listens on [0.0.0.0 and PORT](https://render.com/docs/web-services). A missing index stops startup. The [readiness check](https://render.com/docs/health-checks) requires both analytics and model availability.

[Free limits](https://render.com/docs/free) reviewed 30 December 2026 include sleep after 15 idle minutes, roughly one minute to wake and 750 instance hours shared by a workspace each month. Verify current [pricing](https://render.com/pricing), payment settings, build minutes and bandwidth before creating the service. An account may run out of allowance or incur charges. This is a classroom demonstration. The API shares a 360-request budget per minute per worker. Each JSON POST is limited to 16 KiB. These controls do not ensure availability under abuse.

## Verify the actual public URL

1. Stop the local classroom server. Open the assigned HTTPS address on a phone using mobile data. Wait for a cold start. Check /ready for ready and /health for ok with v1.
2. In Overview choose Highest totals, 2023, Multan Sultans, all opponents and Rawalpindi. Confirm 711 runs, 355 balls and 12.02 runs per over. In the browser Network tab verify that the overview request uses the public HTTPS hostname.
3. Swap Multan and Quetta in Prediction. The estimates must follow the teams. Ask the assistant for PSL 8 standings on equal points and open the PCB citation. Check the Data guide credits.
4. Record the URL only after the hosted browser retrieves real data. Capture the date, deployed commit, checks and any limits. Update README, coverage, status and the submission report. Never attach secret values to evidence.
5. For a bad release suspend access. Use [rollback](https://render.com/docs/rollbacks) to restore the last tested image, restore its matching runtime file and digest separately and repeat the checks. If no version worked, suspend the service and use the [local demo](DEMO.md) while investigating.
