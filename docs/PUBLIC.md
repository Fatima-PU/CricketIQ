# CricketIQ on Railway

[Open CricketIQ](https://cricketiq-production-435498a7.up.railway.app/?v=19#welcome) · [Direct dashboard](https://cricketiq-production-435498a7.up.railway.app/#dashboard) · [Readiness](https://cricketiq-production-435498a7.up.railway.app/ready) · [API health](https://cricketiq-production-435498a7.up.railway.app/health)

On 30 December 2026, the public GitHub main branch showed [PR #19](https://github.com/Fatima-PU/CricketIQ/pull/19) at [af70339](https://github.com/Fatima-PU/CricketIQ/commit/af703397f4dca053f92018ba9cdb7b21690fdf50). Its source tree matched the tested working copy before the documentation update. The public JavaScript and CSS matched the production build. These checks do not identify a private Railway build ID or guarantee future availability.

## Reproduce the public checks

| Action | Observed result |
| --- | --- |
| Open the welcome link on the presentation laptop and phone | Both displayed the university cover. The phone user confirmed the versioned link. |
| Click Explore Dashboard and then the CricketIQ logo | Overview opens at `#dashboard`. The logo returns to `#welcome`. |
| Request `/ready` and `/health` | The service returned `ready` and health status `ok` for v1. |
| Filter Highest totals to 2023, Multan Sultans, Rawalpindi, all opponents | Three innings, 711 runs and 355 legal balls, or 12.02 runs per over. The live assistant returned the same counts. |
| Reverse Multan Sultans and Quetta Gladiators in Prediction | The live API kept Multan at 68.8% and Quetta at 31.2% in either order. This example uses the model snapshot dated 4 May 2026. |
| Ask “PSL 8 standings on equal points” | The response cites the PCB playing conditions, section 16.10.2. |

The root loads the cover. A saved URL ending in `#dashboard` opens Overview directly. If a phone reopens an old tab, open the welcome link above in a new tab. The query string gives the browser a separate URL. The precise cause of the earlier mobile behavior was not established.

## Runtime and reproducibility

[Dockerfile.web](../Dockerfile.web) builds the React application with `VITE_API_BASE_URL=same-origin` and packages FastAPI with the reviewed notes. [The launcher](../scripts/hosted.py) validates the runtime inputs before serving. Public chat uses the statistics API and local document retrieval. Qwen extraction belongs to the optional classroom setup.

The source checkout requires both reviewed archives for full reproduction. Follow the [setup](../README.md#set-up-a-fresh-checkout), [model card](MODEL_CARD.md) and [demo](DEMO.md). To check a prepared Windows checkout with the same routing as production, use PowerShell in the project root.

```powershell
$env:VITE_API_BASE_URL = 'same-origin'
npm.cmd --prefix frontend run build
Remove-Item Env:VITE_API_BASE_URL
.\.venv\Scripts\python.exe -B -m scripts.hosted --prepare
.\.venv\Scripts\python.exe -B -m scripts.hosted --local
```

Open http://127.0.0.1:10000/ unless the shell sets another PORT. The local mode reads the private runtime file under artifacts. The container entry point expects the same file at `/etc/secrets/cricketiq.txt` and its matching `CRICKETIQ_SHA256`. Never publish the file or credentials. Keep raw tables, trained artifacts and indexes outside the repository. Check [data attribution](DATA_SOURCE.md) and [model terms](MODEL_CARD.md) before redistribution.

## Operational limits

This classroom demonstration depends on the Railway service remaining available. Check the active deployment and current plan in Railway before the viva. If the network fails, use the [prepared local demo](DEMO.md). No billing, infrastructure, account settings or private Railway configuration were changed during this review.
