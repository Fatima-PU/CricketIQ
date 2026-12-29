# CricketIQ assistant evaluation

**Step 19.** [Season-aware retrieval](../docs/PSL.md) adds 40 original notes about finals, awards and selected rules. The first result matched 28/28 development prompts and 11/11 coverage checks passed. The earlier evaluations below describe previous versions. The assistant displays full season notes without asking Qwen to shorten them. See the [two-source recap](../docs/screenshots/editions.png).

**Step 13 · Partial.** The local API and React view can present citations and verified statistics for the assigned v1 archive. The default document response is an excerpt. No live language model was available for this evaluation. The archive has no official edition rules or complete season histories. The later live extraction results appear at the end of this report.

## How one question is handled

The client sends one question and, for a clarification, an optional source row. The [router](../backend/assistant_route.py) uses named metrics, known team labels, exact player display names and supported filters. Each request stands alone. Unknown names, ambiguous choices, unsupported dates and incompatible combinations stop before a statistic is requested.

The typed tool uses an in-process HTTP request to `GET /api/v1/stats` on the same FastAPI application. It validates the returned Stats model, dataset, source, metric, filters and row. The response includes the original value, scope, unit, coverage, numerator, denominator, missing reason and identity where applicable. The browser rounds rates to two places and shows the original value under **Calculation and scope**.

Document questions use [the local index](../docs/RAG.md). The first eligible passage supplies the citation, project path, exact heading, review date and dataset. A missing season remains null. A mixed request runs both paths. A stale or missing index produces a notice and a verified numeric result can still appear. Conflicting Quetta counts stay together. The optional local model receives only question and passage. It cannot call tools or change statistics. Only consecutive verbatim evidence sentences are accepted. Free-form model output is discarded.

## Observed results in the isolated Linux copy

| Request or check | Observed behavior |
| --- | --- |
| What is batting strike rate? | Document. The Definitions section in [METRICS.md](../docs/METRICS.md) defines runs per 100 balls faced. The answer matched its displayed passage. |
| Multan Sultans run rate in Rawalpindi 2023 T01 | Statistic. The assistant and stats endpoint agreed on the entire response. Overview agreed on the measure. Three rows, 711 runs, 355 legal balls, 12.016901408450705 runs per over, displayed as 12.02. |
| Same selection in 2024 and 2018 | 10.70 in 2024. No listed rows in 2018 and the measure stayed null. |
| Explain strike rate and show Babar Azam's strike rate | Mixed. The cited definition appeared with B02 row 1. The calculated value was 127.41818181818182 per 100 balls, displayed as 127.42. |
| Explain bowling economy and show Rashid Khan’s economy | Mixed. The formula appeared with W02 row 18 and 6.14 runs charged per over. |
| Mohammad Irfan wickets | Clarification. W02 rows 17 and 48 remained separate. An unrelated row could not select a different person. |
| PSL 8 standings on equal points, Lahore weather | Unsupported. No invented rule, weather or source. |
| Invalid request fields or zero row | HTTP 422. No arbitrary metric or URL accepted. |
| Missing snapshot | HTTP 503 in an injected startup failure test. |
| Invalid citation or damaged index | Simulated failures returned an unavailable-evidence notice. Verified statistics survived a failed retrieval. |
| Provider absent, offline or unsupported text | Default mode showed retrieval only. Mocked HTTP tests covered connection failure, discarded text and a valid verbatim selection. No live generation claim. |

The full Python run passed 204 tests and nine subtests with one pytest plugin warning. TypeScript, OpenAPI contract checks, the API check, 21 Node tests and the production build passed. The build still reported two third-party directive warnings. The local retrieval review set remained at 18/18 top-one hits and 9/9 boundary cases. This is a development check set.

Chromium used a production build and local v1 API at 1340, 390 and 320 CSS pixels. The browser exercised the cited economy result, the reference rate, the ambiguous choice, an edition refusal, clear, typed entry, simulated network failure and retry. This does not establish support on every device.

## Reproduce and interpret

Follow the [assistant exercise](../START_HERE.md#check-the-assistant) and [API examples](../docs/API.md#ask-cricketiq). Run the [Python cases](../tests/test_assistant.py) with the processed snapshot and the Step 12 index. Run `npm.cmd --prefix frontend test` for client checks. Missing optional dependencies or data may skip integration tests. The independent retrieval check must pass before treating citation support as available.

The router supports a bounded question vocabulary and one metric per turn. Use the exact name shown in Players. The UI keeps at most 20 turns in memory. No server conversation history is written. The app uses no paid API and no hosted model. Optional local inference uses the operator's installed model, memory and compute. Keep the server on loopback, review any local provider logging and avoid sensitive prompts. No additional cricket dataset is used.

## Follow-up with a local language model · 29 December 2026

The earlier checks above used mocks or retrieval. A separate live test ran Ollama 0.40.26 with qwen2.5:0.5b on loopback in Linux, temperature zero and a context setting of 2048. The API accepted exact sentences for batting strike rate and the dash symbol. It returned the original retrieved evidence for the mixed Rashid Khan economy question, batting average and team run rate. All five responses passed the verbatim evidence check. Two used a live extract and three used fallback. This measures behavior on five development examples only. Player ambiguity and unsupported PSL 8 rules returned notices.

For an optional repeat on a prepared computer with Ollama already running and the model available, set `$env:LLM_PROVIDER = 'ollama'` and `$env:LLM_MODEL = 'qwen2.5:0.5b'` in the API terminal before launching Uvicorn. The model weights and service are not bundled. Keep the default for offline retrieval without Ollama. Only reviewed text is displayed. Statistics remain separate.

## Conversational extension · 29 December 2026

The revised selector asks the same local Qwen model for numbered sentence bounds. Batting strike rate, Rashid Khan’s economy with definition, batting average, team run rate and the dash marker each returned local_extract. Each message appeared verbatim in its citation. Ambiguous Mohammad Irfan and missing PSL 8 rules returned notices. The previous text-copy trial above is retained for comparison. Five familiar prompts provide no general accuracy or Windows latency estimate.

[Tool tests](../tests/test_conversation.py) compare seven ranking examples with the API, exercise comparison rows, check both orientations for all 28 team pairs and reject unsupported time filters and ambiguous inputs. [Browser checks](../scripts/browser_review.cjs) cover follow-ups and source changes. A separate Linux Chromium run at widths 320, 390, 768, 1120 and 1440 verified the player sequence, a reset, team history, forecasts, swap and rankings. Clipboard text was checked at 1440. [Screenshot](../docs/screenshots/chat.png).

Short follow-ups use the last response in this tab. A mistaken reference can be corrected with a full name or New chat. English and common Roman Urdu patterns have limited coverage. The local language model cannot add missing tournament rules. The app handles unsupported requests with guidance where possible. See [demo steps](../docs/CHAT.md).

## Windows demonstration

On 29 December 2026 the team ran Ollama 0.40.26 with qwen2.5:0.5b. A standalone prompt produced a false claim that batting strike rate measures the percentage of deliveries hit on the ground. In the CricketIQ preview, retrieval supplied the reviewed definition and the local model selected evidence. The UI displayed “Local model · excerpt” for each question.

| Question | Cited result | Reference |
| --- | --- | --- |
| What is batting strike rate? | Batter runs × 100 divided by balls faced | [Definitions](../docs/METRICS.md), line 45 |
| Explain bowling economy and show Rashid Khan's economy. | Runs conceded × 6 divided by legal balls. The API returned 6.135135… for W02 row 18, displayed as 6.14 for 2021–2023. | [Definitions](../docs/METRICS.md), line 49 and /api/v1/stats |
| How is batting average calculated? | Runs divided by dismissals | [Definitions](../docs/METRICS.md), line 46 |

The ZIP check reported local_extract, 18 first-place hits and nine boundary checks. These are familiar prompts. A verbatim check prevents invented text from being displayed as evidence. It cannot establish that every retrieved passage is relevant or that the source is complete.
