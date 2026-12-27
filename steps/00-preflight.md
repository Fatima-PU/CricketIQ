# 00 · Setup check

Pehle dekhte hain Codex sahi folder mein hai aur kaun se tools pehle se maujood hain. Is step mein code change nahi hoga.

**Aap ka kaam** — ZIP extract karein. Apne laptop par Codex mein woh CricketIQ folder kholein jahan AGENTS.md, README.md, docs aur steps aik saath hon. Codex chat mein neeche wala prompt paste karein.

## Codex prompt

```text
CricketIQ | 00 | Setup check
Read AGENTS.md, docs/REQUIREMENTS.md, docs/STATUS.md and docs/DECISIONS.md first. 

Run Step 00 only, in read-only mode. Do not create or edit files, initialize Git, install packages, download anything or run project code.
Identify the environment you are actually inspecting. If you cannot tell whether this is my local computer or a remote workspace, say so. Do not infer my laptop setup from a cloud run. Verify that the open folder contains README.md, AGENTS.md, steps/ and docs/. Check the OS and shell, Git repository root and branch if present, Git version, available Python launcher/interpreter and pip, Node.js, npm, Docker and Compose versions. Use shell-appropriate read-only checks. Never print environment variables, secrets or personal paths. If a command is unavailable or blocked, distinguish that from a confirmed missing tool. Check whether data/raw/ contains real files, ignoring .gitkeep. Read docs/DATA_SOURCE.md. Do not assume columns.
Respond in easy Roman Urdu with (1) a tool/status/needed-at-step table, (2) what blocks Step 01 now versus what can wait, (3) one paragraph tracing a filtered leaderboard from React to Python and back, (4) any difference between the open folder and Git root, and (5) the exact next action for my OS. No code changes. Stop.
```

**Check** — Root, Python aur Git ka status, baad mein chahiye honay wale tools, aur missing dataset ka clear jawab milna chahiye. Agar files missing dikhain to pehle folder check karein.

**Viva** — Python aur React ka kaam alag kyun rakha hai?
