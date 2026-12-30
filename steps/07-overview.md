# 07 · React overview aur filters

Pehle sirf ek screen ko end to end chalayenge. Season change karein to KPI aur chart dono saath update hon.

**Aap ka kaam** — Backend aur frontend alag terminals mein chalayen. Browser Network tab mein season badalne par request aur response dekhein.

## Task instructions

```text
CricketIQ | 07 | React overview aur filters
Read AGENTS.md, docs/REQUIREMENTS.md, docs/STATUS.md and docs/DECISIONS.md first. Work on step 07 only. Check existing work and prerequisites. Preserve unrelated changes.

Build only the first working React screen in frontend/ using Recharts, TypeScript and Vite if compatible with local Node. Reuse existing setup when present. Use one typed API client aligned to FastAPI OpenAPI and the configured public base URL. Add a repeatable contract check.
Design a responsive cricket dashboard with clear hierarchy, labeled controls, accessible colors and keyboard navigation. Fetch filter choices, available KPI cards for seasons, matches, teams, runs and wickets, and an appropriate season trend chart with a meaningful tooltip. Show metric definitions, denominator or coverage and active filters. Handle loading, error with retry, empty, reset and stale requests. Disable unsupported views with an honest reason. All production values must come from real endpoints.
Run type checks, tests and a production build. Verify one live filtered workflow with both servers if possible, compare to the reference query and document the two-terminal commands. Test the error state when the API is unavailable. Do not build the remaining pages yet.

Run focused checks. Update relevant docs and docs/STATUS.md with actual evidence, gaps and the next action. Explain in simple Roman Urdu. Give one manual check, one viva question and a suggested commit message. Stop here. Do not commit, push or publish.
```

**Check** — Python result, API aur screen ka number same ho. Backend band karne par visible error aaye. Slow response purani selection overwrite na kare.

**Viva** — Frontend mein hardcoded KPI kyun ghalat hai, chahe uski value sahi ho?
