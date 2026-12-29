# CricketIQ | Classroom walkthrough

For the current assistant use the [PSL archive walkthrough](PSL.md) and the installed launcher on port 8765. The instructions below reproduce the earlier prediction demo.

## Quick start on the prepared laptop

Save the classroom ZIP in Downloads and leave it compressed. Open PowerShell at the existing project root. The laptop must have the previously tested Python environment, including the retrieval packages, and its verified `data/processed/v1` folder. The launcher starts a separate temporary copy. It uses the included forecast, builds a fresh local FAISS index and serves only the compiled frontend and API on loopback. It needs neither Docker nor an external model. After the demo press Ctrl+C. Never upload the ZIP as public source.

```powershell
Set-Location 'D:\CricketIQ_Codex_Starter\CricketIQ'
.\.venv\Scripts\python.exe -B "$HOME\Downloads\CricketIQ_Final.zip"
```

Open http://127.0.0.1:8765 if the browser does not open automatically. Use Ctrl+F5 if a previous version of the page was cached. For an API smoke test without launching the browser, add `--check` to the command. Leave the normal API and Vite ports alone. The ZIP includes the new code. The existing checkout stays unchanged unless you explicitly apply it.

## Suggested five-minute sequence

Both presenters should be able to explain every step. This is a rehearsal plan, not a claim about who performed each development task.

1. **Fatima · 0:00–0:50.** “Hamari original Kaggle files mein 1,378 rows hain. Dash ki 866 values unknown theen, is liye unhein zero nahi banaya. Highest aur lowest totals mein kuch matches dono lists se reh jate hain.”
2. **Fatima · 0:50–1:45.** On Overview choose Highest totals, 2023, Multan Sultans and Rawalpindi. “Teen innings ke runs 262 + 244 + 205 hain. Balls 120 + 115 + 120 hain. 711 ko 6 se multiply karke 355 par divide karein to 12.02 aata hai.” Add Quetta as opponent and verify 13.10. Show the match and a player comparison.
3. **Sana · 1:45–2:45.** “Prediction ke liye sir ki clarification ke baad humne Cricsheet ka alag match record liya. 357 mein teen no-results thay. Chaar ties ka recorded winner mila, is liye 354 matches use huay. Toss aur current score input mein nahi hain.” Open Prediction. Swap the teams and show Multan retaining 68.8%.
4. **Sana · 2:45–3:45.** “Pehle 246 games training aur 32 validation ke liye thay. Model ko 278 par dobara fit kar ke last 76 pe evaluate kiya. Forest 38 sahi kar saka aur simple baseline ne 44. Is liye hum isay educational estimate kehte hain.” Explain how previous games feed history.
5. **Both · 3:45–5:00.** Ask the assistant to explain Rashid Khan’s bowling economy, expand the source and show the 6.14 statistic. Ask about Mohammad Irfan and explain the two rows. Ask for PSL 8 equal points and then try the same question for PSL 10. Explain the coverage boundary. Show the model card and tests. Each member should practise a filter change and a metric test independently.

## Optional source update after rehearsal

Preserve the demo ZIP. Use a clean checkout at the supplied PR 13 base. If needed, put the ZIP outside the repository. Review the included source and launcher first.

```powershell
git status -sb
git switch -c feature/psl-prediction
.\.venv\Scripts\python.exe -B "$HOME\Downloads\CricketIQ_Final.zip" --apply
.\.venv\Scripts\python.exe -B -m scripts.check_retrieval --build
.\.venv\Scripts\python.exe -B -m scripts.check_overview_contract --check
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider
npm.cmd --prefix frontend run typecheck
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run build
git diff --check
git status -sb -uall
```

The patch checks the affected paths before writing. Stop if a file differs. Keep the two supplemental assets under `data/` ignored. The model reproduction test may skip if scikit-learn is absent. Follow [training setup](../README.md#prediction-setup) for that optional environment. The demo ZIP always opens its own frozen build. Run the conventional two-terminal setup from [README](../README.md#run-the-react-overview) to see any further source edits.

To rebuild the optional one-port bundle from source, set `$env:VITE_API_BASE_URL='http://127.0.0.1:8765'`, run `npm.cmd --prefix frontend run build -- --outDir ../artifacts/demo` and then `.\.venv\Scripts\python.exe -B -m scripts.classroom`. Clear the temporary setting before using Vite on 5173 again.
