# PSL archive in Ask CricketIQ

**29 December 2026 · Step 19 · R6, R7 and R9**

Open Assistant and choose an edition under **PSL archive**. Season recap returns the final and tournament award with separate sources. For example, in PSL 8 Shaheen Shah Afridi was Player of the Match in the final and Ihsanullah received the tournament award. Each card links to the source for that particular fact. The summaries work offline. Opening the publisher's page requires internet access.

![PSL 8 recap in the local dashboard](screenshots/editions.png)

## Rehearse on an existing Windows checkout

Use PowerShell from the prepared CricketIQ root. The optional update ZIP is for the clean PR 15 checkout at b9ca78a on feature/psl-knowledge. Keep it in Downloads. Do not extract it into the repository. If the source changes are already present, skip the ZIP commands and rebuild the index. The project environment, original v1 tables and PR 14 local forest must already exist.

```powershell
$py = '.\.venv\Scripts\python.exe'
$zip = "$HOME\Downloads\CricketIQ_PSL.zip"
& $py -B $zip --check
& $py -B $zip --ollama
```

The ZIP serves a temporary preview at http://127.0.0.1:8766/. Omit --ollama to preview without local Qwen. Stop with Ctrl+C. Check the branch and review the update before applying. The update checks each affected path against its previous or updated contents, accepts CRLF text and leaves the Git index alone.

```powershell
git status -sb
& $py -B $zip --apply
```

### Check the installed source

The old 19-passage index is stale. After updating, use the following commands, stopping on errors. The last two classroom commands require local Ollama and qwen2.5:0.5b. See the [standard frontend and API setup](../README.md#run-the-react-overview) for separate processes without Ollama.

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py -B -m scripts.check_retrieval --build
& $py -B -m scripts.check_retrieval --check
& $py -B -m scripts.check_overview_contract --check
& $py -B -m pytest -q -rs -p no:cacheprovider
npm.cmd --prefix frontend run typecheck
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run build
& $py -B -m scripts.check_container --docker
& $py -B -m scripts.check_release
git --no-pager diff --check
git status -sb -uall
& $py -B -m scripts.classroom --ollama --check
& $py -B -m scripts.classroom --ollama
```

The installed launcher builds from source and opens http://127.0.0.1:8765/. Keep the generated index, data, model weights, builds and ZIP out of Git. The Docker check needs the Linux engine and verifies the edition response separately from host-only Ollama.

## What to try

| Input | What to check |
| --- | --- |
| PSL 8 ka final kis ne jeeta? | Lahore Qalandars, one run. Open the final scorecard. |
| Player of the tournament? | The browser shows its resolved question for PSL 8 and a separate award reference. |
| PSL 8 standings on equal points | Section 16.10.2 gives wins, net run rate, wickets per legal ball in result games, then a coin toss. |
| And PSL 10? | The browser keeps the topic. The app reports missing evidence for that rule. |
| PSL 11 summary | Two citations for the final and the tournament award. |
| PSL XI team sheets before the toss | A season-specific rule. Try PSL 9 for the coverage boundary. |
| Multan Sultans run rate in Rawalpindi 2023 T01 | The analytics endpoint still returns the selected-innings rate of 12.02. |

## Sources and limits

The [catalogue](../knowledge/editions.json) stores original factual notes, official URLs, publisher, section and source date or year. The scorecard entries use match dates. The earlier award winners appear in a later retrospective. Dates on those citations refer to that article. The review used official listings, including indexed excerpts for some scorecards. Some destinations could not be opened directly. Recheck external links before presentation. No third-party PDFs, full articles, images or scorecard tables are redistributed. Review permissions before any public reuse.

| Coverage | Evidence |
| --- | --- |
| PSL 1–11, 2016–2026 | 11 final notes with teams, margin, city, date and final award. Each has a PCB scorecard link. The separate local Cricsheet snapshot corroborated the finalist pairs, winners, margins and dates. |
| Tournament awards | 11 notes from PCB reports for [1–8](https://www.pcb.com.pk/press-release-detail/ihsanullah-named-player-of-hbl-psl-8-as-multan-sultans-sweep-awards.html), [9](https://www.pcb.com.pk/press-release-detail/shadab-khan-named-captain-of-team-of-hbl-psl-9.html), [10](https://www.pcb.com.pk/press-release-detail/hasan-ali-and-hasan-nawaz-feature-in-pcb-podcast.html) and [11](https://www.pcb.com.pk/press-release-detail/babar-azam-to-lead-hbl-psl-11-team-of-the-tournament.html). |
| 18 rule notes | Playing conditions for [PSL 8](https://www.pcb.com.pk/downloads/PSL-8-Playing-Conditions-2023.pdf), [PSL 9](https://psl-t20.com/wp-content/uploads/2024/03/PSL-9-Playing-Conditions-Final.pdf) and [PSL 11](https://psl-t20.com/wp-content/uploads/2026/03/Playing-Conditions-PSL-11-2026.pdf). Topics include points, tied standings, NRR, playoffs and a reserve day. Only 8 and 9 have a league Super Over limit note. Only 11 has the [team sheet update](https://www.pcb.com.pk/press-release-detail/update-on-hbl-psl-11-playing-conditions.html). |

These are short recaps. Full standings, live results, exhaustive rules, detailed DLS calculations and full season scorebooks are outside scope. Season knowledge adds no rows or features to Kaggle analytics or Cricsheet forecasts.

## How to inspect the answer

The [parser](../backend/editions.py) resolves one edition and supported topic from common English or Roman Urdu wording. Explicit conflicting years and unsupported details receive a notice. Calendar years used in analytics retain their original meaning. The browser can resolve short follow-ups from the last answer. The server receives one complete question.

The [loader](../backend/retrieval.py) verifies the digest of the reviewed file after normalizing line endings. The local index contains 19 v1 passages plus 40 season notes in 447 TF-IDF dimensions. FAISS ranks passages using a normalized topic query. The edition route requires exact season and topic metadata. A recap requests two topics. Each topic currently has one approved note per covered edition. The router and filters do much of the work. Exact v1 statistics still use the API. The optional model can select excerpts for v1 definitions. Season cards display the complete reviewed note so conditions and exceptions remain together.

For a new edition, verify each source and version, write original notes, review metadata and URLs, then update the digest and supported edition lists in the parser, client and tests. Rebuild the index and image. Test a supported rule and a deliberately missing one.

**Local evidence.** The [development set](../scripts/check_retrieval.py) returned the expected first passage and top-three inclusion for 28/28 prompts, with 11/11 expected boundaries. These are familiar checks. They do not estimate accuracy on unseen questions. See the [edition tests](../tests/test_editions.py), [client tests](../frontend/tests/assistant.test.mjs) and [test record](../reports/testing.md).
