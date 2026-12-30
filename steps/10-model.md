# 10 · Baseline aur Random Forest

Baseline aik simple comparison hai. Agar Random Forest is se behtar perform na kare tab bhi asal result aur uski possible reasons report karni hain.

**Aap ka kaam** — Chronological split ki dates, class counts aur confusion matrix ke chaar cells check karein. Test set par baar baar tuning na karein.

## Task instructions

```text
CricketIQ | 10 | Baseline aur Random Forest
Read AGENTS.md, docs/REQUIREMENTS.md, docs/STATUS.md and docs/DECISIONS.md first. Work on step 10 only. Check existing work and prerequisites. Preserve unrelated changes.

Proceed only with audited features and passing leakage checks. Use the recorded split. Keep the latest suitable block untouched for final testing and document whether earlier completed holdout games update history during walk-forward evaluation. Model weights and preprocessing stay fixed in the holdout. If evidence is insufficient for viable training and testing, document the limitation and stop without fake metrics.
Use Scikit-learn Pipeline or ColumnTransformer for train-only preprocessing as needed. Train a simple DummyClassifier baseline and RandomForestClassifier with reproducible seeds. Compare on identical match IDs. Tune, if justified, only on earlier chronological validation. Use a fixed decision rule and state class definitions.
Save actual split ranges and sizes, class counts, test accuracy, precision, recall, F1 (define positive class and averaging), labeled confusion matrices, and example errors with small-sample caveats in reports/model/ and docs/MODEL_CARD.md. Address undefined metrics explicitly. Discuss whether the forest beats baseline. Estimate global feature importance with method and limitations, preferably on temporal validation. Avoid causal claims.
Persist the fitted pipeline, data version, feature order, cutoff and metadata as a local artifact. Document regeneration. Test deterministic reruns, held-out separation, prediction probability bounds and reload parity. Do not choose a model by reusing the final test.

Run focused checks. Update relevant docs and docs/STATUS.md with actual evidence, gaps and the next action. Explain in simple Roman Urdu. Give one manual check, one viva question and a suggested commit message. Stop here. Do not commit, push or publish.
```

**Check** — Baseline aur model ke liye same test matches hon. Accuracy, precision, recall, F1, confusion matrix aur actual errors ki interpretation ho. Support counts likhe hon.

**Viva** — Agar model 60% accurate ho aur baseline 62% to aap kya conclude karenge? Yeh sirf practice numbers hain.
