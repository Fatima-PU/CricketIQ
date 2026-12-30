# 09 · Prediction se pehle ka data

Prediction ka waqt toss se pehle rakha hai. Match ke baad ki koi information features mein aa jaye to test score misleading ho sakta hai. Isay target leakage kehte hain.

**Aap ka kaam** — Aik match chunein aur us se pehle ke results khud gin lein. Phir us match ka result test copy mein change karwa kar usi match ke inputs compare karein.

## Task instructions

```text
CricketIQ | 09 | Prediction se pehle ka data
Read AGENTS.md, docs/REQUIREMENTS.md, docs/STATUS.md and docs/DECISIONS.md first. Work on step 09 only. Check existing work and prerequisites. Preserve unrelated changes.

First verify from the audit that one record per decided match can be established with two outcome-independent team identities, a valid winner and credible time order. If not, write a specific gap note with minimum supplemental data and stop this ML path. Never infer or synthesize fixtures from aggregates. Other analytics and RAG work may proceed independently.
Define prediction before the toss. Canonically order two stable team IDs independent of result, batting order and toss. Define y=1 if canonical A wins, else 0 for canonical B. Exclude unresolved results with counts and document official tie-break decisions. One match must not appear on both sides of a split.
Specify the chronological train, earlier validation if viable, and final untouched test boundary before fitting. For each match compute history from strictly earlier completed games only. Batch equal timestamps or same-day games if exact times are unknown. For season-only data use prior seasons only. Document a cold-start policy. Consider prior win fractions, prior head-to-head and historical counts where supported. Exclude same-match scores, toss, margins, player of match, end-of-season or career summaries and post-match fields.
Build a shared as-of feature function. Record availability time and provenance of every input in docs/FEATURES.md. Test that editing the current winner or future results does not change earlier or current inputs, then test order independence, same-time games, no prior history and split integrity. Do not fit a model yet.

Run focused checks. Update relevant docs and docs/STATUS.md with actual evidence, gaps and the next action. Explain in simple Roman Urdu. Give one manual check, one viva question and a suggested commit message. Stop here. Do not commit, push or publish.
```

**Check** — Current match ka winner ya future results change karne se us match ke inputs nahi badalne chahiye. Agar required records nahi milte to is step ko blocked rakhein.

**Viva** — Poore season ki win percentage ko usi season ke pehle match ki prediction mein kyun nahi le sakte?
