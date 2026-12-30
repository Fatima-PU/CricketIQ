# 15 · GitHub aur deployment

GitHub ki history shuru se banti rahegi. Is step mein release ki tayari aur hosting ki limits check hongi.

**Aap ka kaam** — Repo ki visibility instructor ki requirement se match karein. Publish karne se pehle staged files, dataset permissions, provider costs aur environment variables review karein.

## Task instructions

```text
CricketIQ | 15 | GitHub aur deployment
Read AGENTS.md, docs/REQUIREMENTS.md, docs/STATUS.md and docs/DECISIONS.md first. Work on step 15 only. Check existing work and prerequisites. Preserve unrelated changes.

Prepare a deployment and GitHub readiness review. Do not publish, create remote services, expose secrets or spend money in this step. Inspect Git changes/history for accidental large data, model files and secrets without printing sensitive content. Review branch history, board and PR evidence. Keep one public or instructor-approved repository.
Check current official hosting documentation if available. Compare a practical static frontend and container backend against actual memory, storage, cold starts, data licensing, embeddings, inference/API costs, origin settings and runtime limits. Record verification dates and links or explicitly state unverified items. Do not promise free hosting. Produce docs/DEPLOYMENT.md with deployment commands, required variable names, artifact bootstrapping, smoke tests, rollback and an offline demo plan.
Give the student a short checklist for publishing with their chosen account. If the student later supplies a deployed URL, verify it with a separate read-only check and document only observed results. Otherwise state pending or blocked with the reason. Keep GitHub setup separate from the final release.

Run focused checks. Update relevant docs and docs/STATUS.md with actual evidence, gaps and the next action. Explain in simple Roman Urdu. Give one manual check, one viva question and a suggested commit message. Stop here. Do not commit, push or publish.
```

**Check** — Live link tabhi likhein jab frontend se actual backend ka response check ho. Agar deployment possible na ho to exact limitation aur local demo method likhein.

**Viva** — Kya static frontend host khud Python model aur FAISS chala raha hai?
