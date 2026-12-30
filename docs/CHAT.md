# Ask CricketIQ

The Assistant tab accepts typed questions. Buttons are examples. Use English or common Roman Urdu phrases for the tasks below. The app answers from the prepared PSL archives and reviewed notes. See [PSL archive](PSL.md) for the required index rebuild, finals, awards and selected edition rules. Live fixtures and unreviewed rules remain outside coverage.

## Launch from the installed project

Use PowerShell in the repository root. The prepared checkout needs frontend dependencies, the Python environment, v1 tables, the forecast, the local index and a running Ollama with qwen2.5:0.5b. The launcher uses the code in this checkout. It builds the UI into a temporary directory inside artifacts and keeps frontend/dist unchanged. The model settings apply to this process only.

```powershell
.\.venv\Scripts\python.exe -B -m scripts.classroom --ollama --check
.\.venv\Scripts\python.exe -B -m scripts.classroom --ollama
```

The first command requires three source-matched formulas and the W02 statistic. The second opens http://127.0.0.1:8765/ by default. Stop with Ctrl+C. If a slow first request times out, open Ollama, verify the model with ollama list and repeat the check. A retrieval fallback is useful for the demo but does not pass this strict check. If the index is absent, rebuild it with `.\.venv\Scripts\python.exe -B -m scripts.check_retrieval --build`. The older ZIP uses a different port and its own copy of the code.

## Preview before changing the checkout

**Earlier PR 15 package.** The CricketIQ_Chat.zip instructions below reproduce Step 18 only. For Step 19 use the [current package or source instructions](PSL.md).

From the prepared CricketIQ folder use the existing Windows Python environment. Keep the ZIP in Downloads. The launcher checks the bundled files, reads the existing v1 tables and forecast, builds a fresh search index in a temporary directory and serves the demo on loopback. No installation or Git change occurs in preview mode. The data, forest, Ollama program and weights are excluded from this ZIP.

```powershell
# Start PowerShell in the CricketIQ repository root.
$py = '.\.venv\Scripts\python.exe'
$zip = "$HOME\Downloads\CricketIQ_Chat.zip"
& $py -B $zip --check
& $py -B $zip
```

Use http://127.0.0.1:8766/ and select Assistant. Stop with Ctrl+C. This is a local demo. Keep the original prediction demo on port 8765 separate.

## A two-minute demonstration

1. Type “Babar ne kitne runs banaye?” and check the B02 entry with 3,504 runs. Follow with “What about his strike rate?” and check 127.42.
2. Ask “Compare him with Fakhar Zaman”. Read the resolved name and compare 3,504 with 2,525. The difference of 979 runs spans different reporting periods. Copy the result. Start a new chat and verify “What about his strike rate?” no longer selects Babar.
3. Ask “Top 5 wicket takers” and read the W02 qualification rule and row numbers. Ask “Mohammad Irfan wickets” and check that it offers a choice.
4. Click **Head to head**. Lahore and Karachi have 13 provisional meetings in the selected score lists. Ask “Who will win?” The separate Cricsheet forecast uses 24 previous meetings. These counts cover different records. Try “swap”. The estimates follow the team names.
5. Ask “What is batting strike rate?” and open its citation. In the current source, ask “PSL 8 standings on equal points” followed by “And PSL 10?” to show a rule and a coverage limit.

The estimate is hypothetical as of 4 May 2026. The forest scored 38/76 versus 44/76 for the majority baseline. Do not present an estimate as a guaranteed win. No model retraining happens during chat.

## Optional local extraction

Offline statistics, rankings, comparisons, forecasts and passage retrieval work without Ollama. If desired, install [Ollama for Windows](https://docs.ollama.com/windows), open a fresh PowerShell session and use the [small local model](https://ollama.com/library/qwen2.5:0.5b). The first pull requires internet. No cloud key is needed. Keep Ollama on loopback.

```powershell
ollama --version
ollama pull qwen2.5:0.5b
ollama list
.\.venv\Scripts\python.exe -B "$HOME\Downloads\CricketIQ_Chat.zip" --ollama --check
.\.venv\Scripts\python.exe -B "$HOME\Downloads\CricketIQ_Chat.zip" --ollama
```

The optional check requires a verified excerpt for batting strike rate. The app labels a successful selection “Local model · excerpt”. If the service is slow, missing or returns invalid evidence, the normal chat can still show the retrieved passage. Ollama only selects evidence. The analytics API computes numbers. To enable the same behavior in the source checkout, set LLM_PROVIDER to ollama and LLM_MODEL to qwen2.5:0.5b in the API process before launching it.

## Apply after preview

Use the feature/advanced-assistant branch starting at PR 14 (556afb7). Inspect git status first. Stop if you have local changes. The updater checks its target branch and each affected base file, tolerates Windows line endings and skips files already updated. It leaves staging and all remote actions to the team. The original ZIP preview remains separate from later source edits.

```powershell
git status -sb
.\.venv\Scripts\python.exe -B "$HOME\Downloads\CricketIQ_Chat.zip" --apply
.\.venv\Scripts\python.exe -B -m scripts.check_overview_contract --check
.\.venv\Scripts\python.exe -B -m pytest -q -rs -p no:cacheprovider
npm.cmd --prefix frontend run typecheck
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe -B -m scripts.check_release
git diff --check
git status -sb -uall
```

Use the [normal frontend and backend](../README.md#run-the-react-overview) to test changes after restarting both processes. Rebuild the classroom bundle separately if using port 8765. For Docker Desktop in Linux mode, repeat the updated probe from the repo root.

```powershell
.\.venv\Scripts\python.exe -B -m scripts.check_container --docker
```

The container probe covers rankings, comparisons and forecast parity when the local forecast is present. Ollama is optional on the host. The API container has a separate loopback interface.
