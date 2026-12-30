# CricketIQ decisions

## 2026-12-27 · Step 01 · Python environment and repository

The foundation supports the analytical, testing, version control and documentation requirements in [R2 and R7–R9](REQUIREMENTS.md). Their later deliverables remain open.

| Decision | Rationale | Evidence and consequence |
| --- | --- | --- |
| Use a project-local `.venv` created with the existing 64-bit Python 3.14.11 interpreter from Conda. | This isolates the coursework from packages in the base environment. Calling the executable directly avoids activation scripts. | The Windows environment test verified the interpreter prefix, local backend and package locations. Keep the reference commands in the [README](../README.md). |
| Pin the three direct dependencies in [requirements.txt](../requirements.txt). | These packages are sufficient for the current tests. A complete lock file would also constrain indirect dependencies. | All three pins matched the working installation. Windows wheels installed successfully and `pip check` passed. Review any version changes with the same smoke tests. A clean reinstall remains untested. |
| Track directory placeholders and a blank settings template. | A fresh checkout retains the expected layout without local data, generated artifacts or credentials. | All four placeholders and `.env.example` were visible. All 12 exclusion probes passed. Check both inclusion and exclusion when changing `.gitignore`. |
| Keep repository trust settings local to the machine. | A difference in Windows account ownership blocked the original Git checks. | The student used a repository-specific trust exception. The project requires no global trust exception or shared machine-specific path. |

## Step 02.2 · File integrity and CSV types

These choices support R1, R7, R8 and R9. See the [schema report](../reports/dataset_schema.md).

| Decision | Reason |
| --- | --- |
| Keep extraction and inspection in separate project modules. | A new checkout can verify or restore the assigned raw CSVs without depending on a particular Git branch or a previous setup helper. |
| Maintain a small file manifest. | Each expected path has a reviewed row description and a SHA-256 hash. A new data release needs a separate review. |
| Read source literals and infer types in separate passes. | A parser can interpret overs as a float or give the first timeline field a temporary name. Keep the original value and header for future decisions. |
| Use integer, float and text as broad type families. | The pandas label for text can differ by version. Literal examples and inferred types serve separate purposes. |

## Step 02.3 · Missing markers and repeated records

These decisions support R1, R7 and R9. The [quality report](../reports/data_quality.md) provides the evidence.

| Decision | Reason |
| --- | --- |
| Count blank cells, standalone dashes and other possible missing markers separately. | The exact raw text remains available. Some columns represent measurements and others represent counts. Their conventions require individual review. |
| Calculate each rate from its own denominator. | A column rate uses the number of records. A table or archive cell rate uses the number of data cells. A row containing multiple dashes contributes once to the affected-row count. |
| Compare complete records inside each table and separately across pairs with identical headers. | Exact copies within a table use all original strings. Overlap between rankings can be legitimate. The report does not merge or delete records. |
| Use stripped text only for diagnostics. | Whitespace detection must preserve original values, including distinctions between raw strings during duplicate checks. |

## Step 02.4 · Relationship checks

The [relationship report](../reports/relationships.md) supports R1, R7 and R9. The checks do not merge tables, correct records or produce a training set.

| Decision | Reason |
| --- | --- |
| Compare calendar dates, ground and an unordered team pair as a diagnostic key. | A match can contribute two opposite team perspectives. The files lack an authoritative fixture ID. |
| Preserve original player labels and career spans. | The same short name can occur with different franchise histories. A shared label suggests a possible link. |
| Check the batting side and innings when linking bowling records. | The team label on a bowling record describes the bowler's side. The relevant batting total belongs to the opposition. |
| Preserve star and tie-break evidence. | Seventeen possible batting pairs differ in the star marker. The team summary and the timeline differ by one Quetta win. Neither discrepancy justifies rewriting the source. |
| Verify the printed strike rates, economy and run rates to an absolute tolerance of 0.01. | Source rates have limited decimal precision. Legal balls come from the overs and remaining balls, with explicit validation of the ball digit. |

## Step 02.5 · Dashboard and model feasibility

The [feasibility review](../reports/feasibility.md) and [tests](../tests/test_dataset_feasibility.py) cover R1–R6 and R9 at the audit stage. The user interface, model and assistant remain future work.

| Choice | Evidence and effect |
| --- | --- |
| Label the population on every card. | Career Span and dated performances have different units. Disable irrelevant filters and expose source, denominator and period through the shared analytics layer. |
| Keep the two score lists visible. | Both team scores can fall between 165 and 189 and leave no team record. The selection depends on completed play. |
| Count each candidate key once. | Require agreement across perspectives. Flag single-innings evidence and exclude unresolved ties. Use alphabetical short labels to define A and B. |
| Propose 1 January 2023 as a chronological boundary. | This holds out two observed years. The 48 later labels are a small, selected sample. Keep dates together and separate preprocessing from evaluation. |
| Keep R4 and R5 open. | With instructor agreement, compare a baseline and Random Forest for teaching only. Team names are the core candidate inputs. Ground requires a pre-toss availability check. No full-history form or source-list flags. |
| Separate statistical and documentary evidence. | Exact totals need a supported query with a period. Retrieved text cannot fill a missing season or reconcile conflicting counts. |

## Step 02.6 · Consolidated dataset audit

The [combined audit](../reports/data_audit.md) maps R1–R9 to available evidence and future work. The [audit tests](../tests/test_dataset_audit.py) check report consistency with small isolated cases.

| Choice | Reason and consequence |
| --- | --- |
| Reuse the existing four profilers and compare all eight supporting reports. | A mismatch stops the check before the combined report can be certified. The schema inventory remains the source for exact headers. |
| Report calendar coverage at three levels. | The five dated lists, team records and groups with an inferable winner answer different questions. A player-only record cannot add a match result. |
| Preserve exclusions and show evidence quality in each time window. | Both innings appear for 48 of 167 earlier labels and 29 of 48 later labels. The selected cases can change in composition over time. |
| Keep coverage and implementation decisions separate. | A passing audit confirms reproducibility. The Quetta discrepancy and general forecasting limits remain open. |

## Step 02.7 · Audit review

The audit review supports R8 and R9. Keep the audit source, five test modules, the dataset manifest, four report pairs and the consolidated report together on `feature/data-audit`. Reproduce them with the [documented commands](../README.md). Include only the reviewed project paths in the commit.

The task board records local checks. The GitHub pull request and branch history provide independent evidence of publication and merge. A passing audit leaves the prediction scope and Quetta discrepancy open.

## 2026-12-28 · Step 02.7D · Dataset attribution

Credit Muhammad Khalid and link the Kaggle listing and CC BY 4.0 terms in the README. The reports contain source examples as well as derived statistics. Record both uses in the [source record](DATA_SOURCE.md) and keep the full input files local. The archive hash verifies the input, while the Kaggle listing supplies the license information. This decision supports R1, R8 and R9.

## Step 03.2 · Field mapping and dash interpretation

This plan supports R1 and the verification and documentation work in R7–R9. See the [dictionary](DATA_DICTIONARY.md) and [rule tests](../tests/test_cleaning_rules.py).

| Decision | Evidence and effect |
| --- | --- |
| Preserve the original marker and classify each dash using its field and row. | A global zero fill would give 123 missing durations a false value. Deleting all affected rows would remove 552 records across the source lists. |
| Keep evidence for a possible zero separate from a recorded zero. | Same-span high scores, best figures and balanced keeper totals identify 437 candidates. No inferred values enter the source. The other 306 non-duration markers remain unresolved under these rules. |
| Map fields by table and header. | Balls faced and balls bowled have different meanings. The literal header `0` and the unnamed timeline header require explicit entries. |
| Keep player labels and source rows intact. | Shortened names risk merging distinct careers. Candidate links require evidence and cardinality checks before any aggregation. Preserve both sources of the Quetta discrepancy. |

## Step 03.3 · Reproducible local tables

The [cleaning report](../reports/cleaning.md) and [tests](../tests/test_cleaning.py) provide evidence for R1, R7, R8 and R9.

- Keep 12 separate tables keyed by their source ID and row number within the assigned archive. Preserve all 1,378 source records. A single pooled table would mix incompatible units.
- Keep source dashes nullable. The companion evidence file preserves the distinction between an unreported measurement, a possible zero and an unresolved count. Never expand a source row once per marker when calculating statistics.
- Require exact aliases and explicit join cardinality. Leave ambiguous player identities separate. Team innings keep provisional keys and cannot establish complete match coverage.
- Rebuild version 1 deterministically. Reject changed inputs, malformed values and conflicting outputs. Review the cause before creating a later version. Commit code, tests and documentation. Keep the output directory local.

## Step 04.2 · Shared cricket metrics

The [definitions](METRICS.md) and [reference check](../analysis/check_metrics.py) support R2, R3, R6, R7 and R9. They establish the calculation rules before any charts or endpoints consume the results.

- Use a Python layer with explicit source IDs, filters and units. A batting contribution belongs to one team. A fixture search includes either perspective and counts the provisional key once. Tests cover single perspectives and collisions.
- Use the sum of each component for pooled rates. Keep calculated and published averages separate. Suppress incomplete totals and report the usable count. This prevents silent undercounting when 72 scores omit wickets.
- For comparisons, use minimum exposures of 100 balls faced, 10 dismissals or 120 legal balls bowled for the respective rate rankings. These are transparent project choices. They reduce the influence of small samples while retaining individual profiles. Show distribution summaries from three observations within a single selected batting list.
- Check the same filtered T01 example against the original CSV and v1. Retain it for later integration checks. Quetta's two win figures still refer to separate sources.

## Step 05.2 · Reproducible plotting

This step supports R2, R7 and R9. See the [plotting tests](../tests/test_eda_plotting.py) and [reference query](METRICS.md#reproduce-one-result).

- Render with the Matplotlib Agg canvas and Seaborn styling so the chart can run without a desktop display. Record the two direct package versions in `requirements.txt` after the rendering and regression checks succeed.
- Compare plotted values and the reference marker with the underlying counts. Pixel hashes can change with the operating system and fonts. The local preview is ignored by Git and does not count toward the analytical figures.
- Keep the selection explicit. The reference chart illustrates the scoring rate of Multan Sultans in three listed high totals. There is no season-wide inference.

## Step 05.3 · Interpreting selected records

The [EDA report](../reports/eda.md) addresses R2 and supports R1, R7 and R9. The [checks](../tests/test_eda.py) test sample sizes, rates, chart inputs, exclusions and preservation of conflicting files.

- Count provisional team pairings by calendar year. The archive lacks season identifiers and complete fixture coverage. Use decided games within each reported T03 span for team percentages. Keep the Quetta discrepancy visible.
- Replace the toss question with a rank correlation analysis. No toss decisions are recorded. The same 135 qualified B02 rows support each cell. Some measures share formula inputs.
- Compare high and low lists separately for rates and spread. Wicket means include explicit counts only. Show how many scores provide that information. Retain extreme scores and report the separate IQR checks.
- Apply the Step 04 thresholds to ranking and spread. Preserve the two W02 identities under review. Never pool B01 with the overlapping B04 list. These descriptive findings do not select predictors or tune a model.
- Keep the English report, ten analytical PNGs and verification record together. Changes in renderer may alter pixels. Hash the analytical inputs separately and require identical PNGs for the same renderer.

## Step 06.2 · Local API and data boundaries

This increment supports R3, R7 and R9. See the [contract](API.md), [route tests](../tests/test_api.py) and [HTTP check](../scripts/check_api.py).

- Load the two team lists once per process and report readiness separately from empty results. Check the build against the assigned archive and processed hashes. Restart after rebuilding v1.
- Use the same `Filters`, `select_rows` and `calculate` functions as the reference query. The overview uses one selection across all three measures. Count only provisional keys represented in that selection.
- Reject unknown and repeated inputs. Distinguish a valid but empty selection (200), invalid dimensions (422) and unavailable data (503). Preserve the reason for missing measures.
- Limit browser access to configured local origins. Keep the interactive schema and read-only summaries available without a frontend. Future list routes need bounded pagination and stable ordering.

## Step 06.4 · Analytics routes and record identity

These decisions support R3, R7 and R9. The [statistics contract](API.md#supported-statistics) also provides a bounded interface for future R6 work.

- Load nine verified inputs together. If one is unavailable, fail readiness for the snapshot. This prevents the client from mixing builds or silently showing partial rankings.
- Keep T03 summaries and L01 final counts separate. Head-to-head results use the two batting lists. Search both sides of a fixture, group its observations and paginate the resulting keys. Each side's score still uses its own batting rows.
- Identify a span by data version, source and source row. Retain the original label, ambiguity flag and reported years. A profile can show a rate that fails the ranking threshold. Never combine overlapping player lists.
- Apply competition ranks before search and paging. A page can split a tie, so retain the rank on every item and use deterministic secondary keys. Search is a literal substring.
- Restrict statistics to existing metric definitions, compatible inputs and at most one named grouping. Group rates use pooled counts. Suppress incomplete totals and show missing reasons. Unsupported combinations return 422.

See the [explorer tests](../tests/test_api_explorer.py) and [loopback checks](../scripts/check_api.py) for examples and regression coverage.

## Step 07.2 · React overview and filter scope

- R3, R7 and R9 use one typed client for `filters`, `overview` and `stats`. The [contract check](../scripts/check_overview_contract.py) derives query and success types from FastAPI. API validation remains authoritative for ranges and allowed combinations.
- Cards and team rankings use the full selection. The annual trend omits just the year filter so adjacent years remain comparable. Runs and legal balls come from the run-rate numerator and denominator. Empty years inside a series stay gaps. Year selection highlights the matching point or row.
- Count batting sides from grouped rows. Use the API's provisional fixture count. Show the coverage of explicit wicket counts and preserve a missing aggregate as a dash. No verified season identifiers or toss choices exist.
- The client cancels obsolete requests, rejects inconsistent versions and offers a retry. Node tests use small synthetic fixtures. The running dashboard reads the API only.

## Step 08 · Explorer evidence and identity

- R3, R7 and R9 use the existing read-only service. Extend two responses and generate TypeScript from all analytics routes. The three extra performance lists bring startup validation to twelve tables.
- Team pair results use recorded markers, one vote outcome per provisional key. A conflict stays unresolved. The pair chart uses calendar years because the source lacks verified season IDs.
- Keep rankings, samples and distributions within a single reported list. Directory searches change visible choices only. A different list clears any comparison. The source and row identify a record even when two labels match.
- Highlight a profile within fixed count bands. Keep selected performance examples separate from those bands. The source lacks deliveries and cannot support direct batter-versus-bowler results or common-year splits for player spans.
- Browser checks use the [explorer exercise](../START_HERE.md#check-the-explorer-screens). Keep the existing client dependencies.

## Step 09 · Require independent fixture coverage

Keep the candidate keys for the match explorer. Final scores determine which innings entered T01 and T02, even if a model would use only team names. Hold R4 and R5 pending instructor review of the [minimum fixture evidence](FEATURES.md). Never assign aggregate wins to specific matches. The selected-list classroom proposal remains unapproved.

## Step 12 · Local search restricted to the assigned archive

For R6 and R9, use reviewed project summaries of the assigned archive only. Keep the raw tables and local index outside Git. Use a small local TF-IDF encoder with LangChain and FAISS so the search needs no remote provider. See [the retrieval checks](RAG.md) for its lexical limitations. Abstain on edition questions and keep conflicting evidence visible. Route exact figures to analytics in the later assistant step.

## Step 13 · Cited assistant

R6, R7 and R9 use a constrained question router. Statistics travel through the validated local stats endpoint, independently of retrieved passages. The browser shows coverage and the full value. Only a verbatim local evidence excerpt may replace the full passage. No remote text submission is needed. Official rules and season histories remain unavailable under the assigned-source restriction. See [tests and limitations](../reports/assistant.md).

## 2026-12-28 · Step 14 · Integration and API packaging

For R3 and R6–R9, run the real browser against FastAPI and compare v1 values before rounding. The [test report](../reports/testing.md) distinguishes a fresh host setup from Docker execution. Use one API image with a hashed Linux amd64 runtime lock. Keep React on the host for this review. The API reads a read-only processed snapshot and builds its small FAISS index from allowlisted notes during the image build. This avoids sending raw data and local credentials to the builder. The lock requires review for other CPU architectures. The assigned records still preclude prediction-order checks.

## 2026-12-28 · Step 15 · Local release rehearsal

For R7–R9, retain the single repository and separate a Git merge from a live deployment. The [hosting review](DEPLOYMENT.md) compares a static React build and a container API. A hosted origin fails the current validator and the image requires an external v1 snapshot. Keep the existing restrictions, retrieval-only mode and an offline demo. Revisit after origin tests, approved artifact delivery, attribution, account costs and a separate live check. The review adds no service, prediction model, alternate dataset or provider credential.

## Proposed design choices

These proposals remain subject to evidence from later steps.

| Area | Proposed approach | Revisit when |
| --- | --- | --- |
| Structure | One repository with Python in `backend/`, the React client in `frontend/`, scripts in `analysis/` and reviewed outputs in `reports/`. | The layout creates duplicated logic or a deployment constraint. |
| Dashboard | React, TypeScript, Vite and Recharts with a shared API contract. | The frontend compatibility check identifies a conflict. |
| Data | Preserve raw files and produce versioned derived tables separately. | Source format, size, licensing and join keys are known. |
| Prediction | Keep a limited pre-toss demonstration under review. Exclude historical form derived from incomplete lists. | The instructor reviews the selected-record scope. |
| Assistant | Start with simple routing between retrieval and analytics. Consider LangGraph for more complex branching. | Tests show that routing or evidence checks require additional orchestration. |

Full coverage, labels, hosting limits and model costs remain open. Record future decisions with the date, evidence, alternatives, consequences and affected tests. Retain superseded decisions in the history.

## 29 December 2026 · Separate pre-toss study

The instructor forwarded a TA clarification permitting other sports data. This supersedes the assigned-only restriction for R4 and R5. We retained the original archive for analytics, EDA and the assistant. We use a separate Cricsheet snapshot for modeling and explain its selection and limitations in the [model card](MODEL_CARD.md). The forest stays an educational comparison after trailing the baseline. We have not tuned against the test results or published a service.

## 29 December 2026 · Follow-up questions and local model selection

The browser expands supported follow-ups from one prior answer and shows the resolved wording. New chat clears that context. Keep the API stateless. Use fixed, typed application endpoints for numbers. Keep Kaggle statistics and Cricsheet forecasts separately identified. The optional local model selects a sentence range in the retrieved note. Validate bounds and display only verbatim evidence. Retain full retrieval on failure. This limits wording flexibility while keeping the evidence auditable.

## 29 December 2026 · Local demonstration

Use an explicit --ollama switch for a one-process classroom demo. Build current source in a temporary directory and restrict the app to loopback. A strict check requires the expected cited formulas and a separately validated numeric result. The normal app still permits retrieval fallback. Model settings remain local to the launched process.

## 29 December 2026 · Edition-specific evidence

Use project-authored factual summaries linked to PCB and HBL PSL for the R6 document requirement. Kaggle remains the analytics source and Cricsheet remains the forecast input. No new records enter either pipeline. Require exact edition and topic metadata after search. Show the complete note for rules and separate citations for the final and tournament award. Withhold missing or conflicting details. Review external publication separately. See [scope and tests](PSL.md).

## Overview · Wickets and coverage

The strict team metric remains unavailable when any selected count is missing. The overview also returns a subtotal for explicitly reported wickets. Display that number with a partial label and the reporting sample size. A zero requires a reported count. All-missing selections show a dash. Keep the attribution, version and interpretation in Data guide.

## 30 December 2026 · Public delivery for R7

Use one optional web image for React and FastAPI. A single origin avoids an additional CORS allowlist and a second service. The owner supplies a checked runtime file and its digest outside Git. Keep the existing local API and Ollama demonstration. The hosted assistant uses retrieval and the same structured tools. The [deployment instructions](PUBLIC.md) explain limits, licensing checks and rollback. A local pass does not establish public availability.

## Presentation entry for R3 and R7

Show the course cover at the site root and mount the existing app at `#dashboard`. A fragment keeps both routes on the same static HTML file. Returning via the brand leaves the app and clears transient state, including the chat. Only the two named artwork files are added to the Docker build context. The [University of the Punjab crest](https://pu.edu.pk/puac/img/logo.png) comes from the university's Affiliation Committee site. The stadium backdrop is generated artwork. The names and roll numbers on the cover are public when deployed.

## 30 December 2026 · Final submission evidence

Use [Open CricketIQ](https://cricketiq-production-435498a7.up.railway.app/?v=19#welcome) for the demonstration. Preserve direct dashboard links and the logo return. Separate the [Railway observations](PUBLIC.md) from the reproducible [local tests](../reports/testing.md#final-review). The reviewed application at [af70339](https://github.com/Fatima-PU/CricketIQ/commit/af703397f4dca053f92018ba9cdb7b21690fdf50) remains unchanged. A desktop and mobile entry check does not establish a cause for browser caching behavior. Keep the earlier architecture decisions as dated history.
