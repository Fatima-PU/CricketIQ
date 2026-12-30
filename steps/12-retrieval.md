# 12 · Documents aur FAISS search

RAG ka pehla kaam relevant paragraph dhoondna hai. Embeddings text ko numbers mein represent karti hain aur FAISS milte-julte passages search karta hai.

**Aap ka kaam** — Official rules ka season aur clause khud dekh kar verify karein. Tournament summaries, player aur team profiles aur project dictionary ka source record rakhein.

## Task instructions

```text
CricketIQ | 12 | Documents aur FAISS search
Read AGENTS.md, docs/REQUIREMENTS.md, docs/STATUS.md and docs/DECISIONS.md first. Work on step 12 only. Check existing work and prerequisites. Preserve unrelated changes.

This step can proceed if modeling is blocked. Start from docs/DATA_SOURCE.md. Inventory only verified, permitted documents and project-authored summaries with source references. Cover edition-specific PSL rules, tournament summaries, player/team background and dataset documentation. Verify URLs, sections, dates and use rights. If sources are missing, specify the gaps and do not invent passages. Never commit restricted raw files.
Use LangChain to load and split the available documents into coherent passages with stable IDs, publisher, title, URL or local path, season, page or section and date. Select a feasible embedding model, record model ID and dimensions, build a local FAISS index and a repeatable rebuild command. Avoid sending private text to a remote service. Load trusted local artifacts only.
Create a simple retrieval check set with answerable, wrong-season and unsupported questions. Examine top-k evidence, record retrieval hits and misses and handle weak or conflicting evidence. Document environment, cost assumptions, manifest and results in docs/RAG.md. Test metadata survival, edition handling and rebuild behavior. Separate retrieval quality from generated answer quality. Do not build chat yet.

Run focused checks. Update relevant docs and docs/STATUS.md with actual evidence, gaps and the next action. Explain in simple Roman Urdu. Give one manual check, one viva question and a suggested commit message. Stop here. Do not commit, push or publish.
```

**Check** — Retrieved passage mein answer ka evidence aur correct edition ho. Search par unrelated question ke liye weak match ko fact na banaya jaye.

**Viva** — Rules document ka year store karna kyun zaroori hai?
