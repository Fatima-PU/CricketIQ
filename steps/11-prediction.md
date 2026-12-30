# 11 · Match prediction screen

User ko dono teams ka estimate, model ki history aur reliability ki limitation nazar aani chahiye. Global importance batati hai ke model aam tor par kis input se faida leta hai.

**Aap ka kaam** — Teams ka order reverse karein. Wohi probability ab bhi usi team ke saath honi chahiye. Kisi unseen team ya missing history ka case bhi try karein.

## Task instructions

```text
CricketIQ | 11 | Match prediction screen
Read AGENTS.md, docs/REQUIREMENTS.md, docs/STATUS.md and docs/DECISIONS.md first. Work on step 11 only. Check existing work and prerequisites. Preserve unrelated changes.

If Step 10 produced a valid model, add POST /api/v1/predict and a React prediction page. Validate two distinct eligible teams and supported pre-toss context. Limit dates to supported forecast use. Never let a model trained on later matches masquerade as a historical pre-match forecast. Use exactly the saved preprocessing and as-of feature implementation. Never train in a request.
Map probabilities from the fitted classes back to the named teams after canonical ordering. Show sample counts, model date, history cutoff, missing history policy, evaluation versus baseline and an explicit uncertainty warning. Present a “Why this prediction?” panel showing actual input comparisons alongside separately labeled global importance. If presenting individual contributions, compute and test a valid local method. Do not imply global ranking explains this match or claim a guaranteed result.
Test reversed team order, invalid IDs, identical teams, unsupported dates, probabilities summing to one, data/model version mismatch, missing model and parity with offline predictions. Update the API contract and UI tests. If the model is blocked, record the gap and show unavailability without percentages.

Run focused checks. Update relevant docs and docs/STATUS.md with actual evidence, gaps and the next action. Explain in simple Roman Urdu. Give one manual check, one viva question and a suggested commit message. Stop here. Do not commit, push or publish.
```

**Check** — Probability mapping, input validation, no-score policy, model version, uncertainty aur prediction ki explanation verify karein.

**Viva** — Global feature importance kisi aik match ki jeet ka sabab kyun prove nahi karti?
