# Local evidence search

**Current index.** See [Step 19](PSL.md) for the 59 passages, 447 dimensions, edition-aware search and 28 questions plus 11 boundaries. Rebuild before use. The rest of this page records the original Step 12 development run, including its former refusals.

**Step 12 · Partial coverage.** This is a retrieval check for R6. No chat endpoint, model answer, or statistical calculation is produced. The only permitted dataset is Muhammad Khalid's Pakistan Super League Datasets, as recorded in [the project source record](DATA_SOURCE.md). The approved source is identified by the SHA-256 in [the archive manifest](dataset_manifest.json). The source record documents CC BY 4.0 and credits ESPNcricinfo. CricketIQ wrote the summaries and adapted the field descriptions. Original CSVs, third-party documents and links listed as future leads are excluded from the index.

## Evidence inventory

The [reviewed notes](../knowledge/psl_v1.json) use project paths, unique text anchors, exact section names and stable topic keys. Review date is 2026-12-28, not a publication date or season. Every passage has `season = null`. The loader checks each local reference and records a line number and line digest. Review changes to the notes and their anchors before rebuilding.

| Local reference | Supported context |
| --- | --- |
| [Data dictionary](DATA_DICTIONARY.md), sections 1–3 | Dash markers, overs notation, wickets, score markers and aliases |
| [Metrics](METRICS.md), Definitions | Strike rate, batting average, economy, run rate and decided win percentage |
| [Relationships](../reports/relationships.md), sections 2, 3 and 5 | Mohammad Irfan labels, provisional keys and conflicting Quetta totals |
| [Data audit](../reports/data_audit.md), opening coverage table | Calendar range of selected lists |
| [Feature gap](FEATURES.md), audit table | Score selection and unresolved ties |
| [EDA](../reports/eda.md), sections 2, 7 and 9 | Selected Multan and Islamabad, Babar Azam and TH David, Rashid Khan and Wahab Riaz comparisons |

No edition-specific playing conditions, official points rules, complete tournament summaries or biographies are available in this archive. The profiles describe reported spans only. Do not retrieve another edition or infer a rule from tied scores. Earlier links in the source record remain outside the permitted corpus.

## Rebuild from the repository root

Use the existing project environment. The optional dependencies are pinned separately. Package installation needs internet access. Building and querying use local CPU and memory, with no model download, API key, generation cost or remote text submission.

```powershell
.\.venv\Scripts\python.exe -B -m pip install --only-binary=:all: -c requirements.txt -r requirements-rag.txt
.\.venv\Scripts\python.exe -B -m pip check
.\.venv\Scripts\python.exe -B -m scripts.setup_dataset
.\.venv\Scripts\python.exe -B -m scripts.check_retrieval --build
.\.venv\Scripts\python.exe -B -m scripts.check_retrieval --check
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider tests/test_retrieval.py
.\.venv\Scripts\python.exe -B -m scripts.check_retrieval --query "What is batting strike rate?"
.\.venv\Scripts\python.exe -B -m scripts.check_retrieval --query "What is batting strike rate?" --season 8
```

An evidence result contains passages and citation metadata. The second command with a season must return `no_edition` and no evidence. A calendar year in free text also abstains conservatively. Use the validated analytics API for exact statistics and supported calendar filters. The lexical screen for numeric requests is preliminary and cannot replace the later assistant router.

## Implementation and trust boundary

LangChain BaseLoader reads the small reviewed inventory. RecursiveCharacterTextSplitter preserves each coherent note where it fits within 320 characters, without overlapping text. All 19 notes currently fit individually. IDs use the note key and a content digest. The vectorizer, `cricketiq/local-tfidf-v1`, implements LangChain Embeddings. It uses lower-case word tokens, stop words, a small alias map, log term frequency, smoothed inverse document frequency and unit normalization. The current vocabulary has 300 dimensions. Rebuilding with a changed corpus may change this number. FAISS IndexFlatIP scores normalized vectors by inner product. This is lexical matching and unfamiliar paraphrases can be missed.

The default output is at most three passages. A score below 0.16, query term coverage below 55% or too little distinct overlap suppresses weak results. These development thresholds are heuristics. The Quetta passage presents both sources with a conflict flag. Any later assistant must treat text as evidence, retain uncertainty and separately verify identity, scope and numeric requests.

The ignored `knowledge/index/` directory holds `notes.faiss` and `manifest.json`. The manifest records archive and index digests, version numbers, model, dimensions, passage IDs, citations and conflicts. Since this corpus is tiny, the checker reconstructs the index in memory and verifies the cached bytes against it before search. It never deserializes a user-supplied binary or pickle. Missing or altered files require review and a rebuild with the same command.

## Checks and limitations

On Linux with Python 3.12.16, NumPy 2.3.5, FAISS CPU 1.16.1, LangChain Core 1.9.7 and Text Splitters 1.2.0 the [review set](../scripts/check_retrieval.py) placed the expected passage first for 18/18 prompts and in the first three for 18/18. There were zero final top-three misses. All nine boundary cases behaved as expected. The initial plural “fixture keys” query missed before adding singular normalization. These are development cases used for tuning, not an independent accuracy estimate.

| Query | Returned topics in order or disposition |
| --- | --- |
| What is batting strike rate? | strike, batters |
| How is bowling economy calculated? | economy, bowlers |
| How are candidate fixture keys formed? | fixture |
| Quetta Gladiators wins | conflict, both figures retained |
| PSL 8 standings on equal points | no_edition |
| How many runs did Babar Azam score? | needs_statistics |
| Quantum mechanics | weak |

The [focused tests](../tests/test_retrieval.py) cover citation metadata, identity stability, evidence anchors, unsupported sources, missing and damaged artifacts, edition refusal, conflicts and search limits. The optional tests skip when retrieval dependencies are absent. Run the explicit retrieval check as well. Generated answer quality, conversation handling and live generation remain untested.
