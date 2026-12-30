# 14 · Integration tests aur Docker

Ab poori app ko clean environment mein chalana hai. Is se pata chalega ke project sirf aik laptop ki settings par depend to nahi karta.

**Aap ka kaam** — Kisi fresh directory mein README se setup repeat karein. Docker available ho to container ka health aur aik actual data route bhi check karein.

## Task instructions

```text
CricketIQ | 14 | Integration tests aur Docker
Read AGENTS.md, docs/REQUIREMENTS.md, docs/STATUS.md and docs/DECISIONS.md first. Work on step 14 only. Check existing work and prerequisites. Preserve unrelated changes.

Run a cross-layer review against docs/REQUIREMENTS.md. Connect the real frontend to FastAPI. Compare the reference query through Python, API, dashboard and the assistant statistics tool for the same version, filter and rounding. Add regressions for one alternate season, no results and invalid IDs. Exercise match search, team/player comparisons, prediction order and citations where available. Use practical browser tests and record actual runs.
Package FastAPI in a Dockerfile with reproducible dependency installation, .dockerignore, a health check and explicit startup instructions. Keep raw data, .env, credentials and large generated assets out of the image. Document read-only mounts or a verified build step for permitted data, model and index. Include Docker Compose if useful. Explain host vs container URLs, frontend origins and model paths. Ensure settings match .env.example.
Run backend tests, frontend tests/typecheck/build, container build and startup with a real API smoke check where possible. Verify setup in a clean directory without deleting existing work. Record exact commands, results, missing prerequisites and remaining gaps in reports/testing.md. Do not claim checks passed if the tool was unavailable.

Run focused checks. Update relevant docs and docs/STATUS.md with actual evidence, gaps and the next action. Explain in simple Roman Urdu. Give one manual check, one viva question and a suggested commit message. Stop here. Do not commit, push or publish.
```

**Check** — Browser se overview, comparison, search, prediction aur chat ka test ho. Har result pass, fail, blocked ya unrun ke taur par record ho.

**Viva** — Docker image ke andar raw data aur API key copy karne se kya issues aa sakte hain?
