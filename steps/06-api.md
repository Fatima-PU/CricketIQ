# 06 · FastAPI se live numbers

React jab season select karega to backend sirf us scope ke numbers return karega. Pehla goal aik verified number ko browser tak le jana hai.

**Aap ka kaam** — API ki interactive docs se reference query run karein. Usi query ko season change karke phir run karein. Dono responses mein filters dekhein.

## Task instructions

```text
CricketIQ | 06 | FastAPI se live numbers
Read AGENTS.md, docs/REQUIREMENTS.md, docs/STATUS.md and docs/DECISIONS.md first. Work on step 06 only. Check existing work and prerequisites. Preserve unrelated changes.

Create a FastAPI application over the shared analytics layer. Start with GET /health, /api/v1/filters and /api/v1/overview. Extend to the supported teams, leaderboards, players, comparison, matches and /api/v1/stats endpoints. Define a small read-only whitelist of statistic requests with validated metric IDs, filters and optional groupings for later tool use. Never accept arbitrary code or SQL.
Use typed request and response models. Include data version, applied filters, counts, units, scope and unsupported/missing reasons. Implement bounded pagination, stable sorting and search where appropriate. Ensure valid JSON without NaN or Infinity. Document not-found, empty, invalid input and missing-data cases. Configure local frontend origins and settings via environment. Load data efficiently. No invented response values.
Document OpenAPI as the interface contract in docs/API.md with working local examples. Add TestClient checks for the real reference query where data are present, isolated fixtures, filter combinations, malicious or unknown parameters, pagination and missing artifacts. Capture actual status codes and test results. Show how to run the API from the repository root.

Run focused checks. Update relevant docs and docs/STATUS.md with actual evidence, gaps and the next action. Explain in simple Roman Urdu. Give one manual check, one viva question and a suggested commit message. Stop here. Do not commit, push or publish.
```

**Check** — Reference value Python aur JSON mein same ho. Invalid filter ke liye clear error aur valid empty filter ke liye empty result mile.

**Viva** — Agar backend khud saari rows har request par wapas bhej de to kya masla hoga?
