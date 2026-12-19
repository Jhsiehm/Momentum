# Momentum

A local-first workspace for researching U.S. federal legislation, monitoring bills, and testing legislative forecasts against dated evidence.

Momentum brings official-source imports, bill collections, research conversations, and reproducible experiments into one browser interface. It is an experimental research prototype: predictive accuracy has not been independently validated.

## Current research priority

Open **More tools → Stage backtest → Weekly committee alerts** to compare recall, precision and workload for the [current model and a partially pooled alternative](docs/operations/runs/2026-12-19-committee-recall.md). In the primary historical comparison, the alternative found one additional event in 2,000 reviews. The gain was inconclusive.

**New bill estimates** shows a separate [opt-in research ledger](docs/operations/runs/2026-12-19-committee-recall/freeze.md) for newly published House and Senate bills. It records first-observation probabilities, errors and shortened follow-up windows. It has no prospective accuracy result or certified release approval.

Open **More tools → Stage backtest → Expanded committee coverage and longer training history** to explore [12 Congresses and 57 committee bodies](docs/operations/runs/2026-12-19-expanded-agenda.md). Expanded schedules helped predict next-week committee work. Two 90-day passage comparisons met the improvement rule in the combined 119th sample. [First-time test bills had no observed passages in those windows](docs/operations/runs/2026-12-19-expanded-agenda/populations.md), so the study does not establish better passage forecasts on new bills. Live models are unchanged.

Open **More tools → Stage backtest → Committee agendas, party margins and elections** for the [date-held Docker comparison](docs/operations/runs/2026-12-19-stage-agenda.md). No stage met the 2% improvement rule. In the [weekly test](docs/operations/runs/2026-12-19-stage-agenda/weekly.md), notices naming bills reduced error in forecasting next-week committee activity. They covered just 511 of 1,240,690 test weeks. Live forecasts remain unchanged.

Open **More tools → Stage backtest → Priority, scheduling and coalition results** for the [priority comparison](docs/operations/runs/2026-12-19-stage-priority.md). Neither expanded model cleared the improvement threshold on new bill families. Most of the early scheduling gain came from a handful of bills handled together. The [study register](docs/research/STAGE_STUDIES.md) links the methods, paired results, error reviews, numerical exceptions and next hypotheses. Live forecasts are unchanged.

Open **More tools → Stage backtest** to [compare four models on 6,402 new-family bills](docs/operations/runs/2026-12-19-stage-hierarchy.md). Neither hierarchy met the improvement benchmark. Search scores by stage, policy, bill type, geography or action. The [bill text search](docs/operations/runs/2026-12-19-stage-hierarchy/topics.md) finds country and action mentions in the same legislative version, with an introduced-text filter and links to Congress.gov. These mentions do not establish the bill’s position or target.

Explore **Policy and topic comparisons** in the Stage backtest view. The [policy analysis](docs/operations/runs/2026-12-18-policy-atlas.md) covers 56,606 introductions and separates initial movement, first passage, both chambers and enactment. Search and filter by policy, type, industry or public domain, sector, topic and committee. The [review](docs/operations/runs/2026-12-18-policy-atlas/label-review.md) documents classification mistakes and incomplete subject indexing.

Open **More tools → Stage backtest** for the [Docker study of 90-day advancement](docs/operations/runs/2026-12-18-stage-backtest.md). It compares nine targets on 23,312 later-Congress bills held out of fitting. The full model improved probability error on five early targets and lost on four later targets. The app shows error, uncertainty, missed events and which inputs helped at each stage. These reconstructed historical outcomes were already studied during development. The experimental models do not issue live forecasts.

The [December 2026 bill advancement study](docs/operations/runs/2026-12-18-stage-trends.md) follows bills through six legislative stages and compares 53,182 historical introductions by committee, policy, timing, party control and sponsor history. The [case tables](docs/operations/runs/2026-12-18-stage-cases/README.md) include bill-level outcomes and exclusions. The [performance audit](docs/operations/runs/2026-12-18-passage-performance-audit.md) found no eligible paired passage forecasts to score. Historical differences are exploratory.

Momentum now follows a [forecasting-first execution plan](docs/research/FORECASTING_FIRST_PLAN_V1.md). A separate [day-30 / next-90-day originating-chamber passage study](docs/research/PASSAGE90_PROTOCOL_V1.md) adds explicit target and population contracts, a strong stage/chamber/time-remaining reference, paired metrics, and an immutable source/forecast ledger. The [first source pilot](docs/operations/runs/20261112-passage90-foundation.md) collected 20 bills and was independently replayed; it produced no certified labels, fitted passage model or validated forecasts. Prospective launch remains blocked on reviewed evidence, model artifacts and independent timestamps.

The existing enactment programme evaluates own-bill forecasts at day 180. The [paper protocol](docs/research/PAPER_PROTOCOL_V1.md), [validation-readiness audit](docs/research/VALIDATION_READINESS.md) and [working paper draft](docs/research/PAPER_DRAFT_V1.md) distinguish exposed historical development from proposed prospective evaluation. No independent historical validation cohort is currently established; real scoring remains blocked pending evidence review and prospective controls. The [cross-Congress campaign receipt](docs/operations/runs/20261105-cross-congress-campaign.md) records the data, methods, limitations, and results. The separate [day-30 originating-chamber passage benchmark](docs/SEQUENTIAL_BENCHMARK.md) still requires additional evidence. Reliable forecasting improvement remains unestablished; research results do not automatically promote models.

The [experiment validity recovery plan](docs/research/EXPERIMENT_VALIDITY_RECOVERY_PLAN.md) separates source-integrity fixes, provisional bill annotation, protected quality evaluation and predictive testing. Candidate quotation coverage is not semantic accuracy.

## What you can do

- Import bill records from GovInfo and Congress.gov, inspect source evidence, and follow legislative changes.
- Organize bills around issue priorities, collections, and organization workspaces.
- Run historical research with information cutoffs, immutable forecast records, and explicit evidence eligibility checks.
- Compare fixed and adaptive statistical models, inspect saved results, and export reproducible research bundles.
- Use optional OpenRouter-powered research chat and evidence extraction.
- Schedule local monitoring and bounded background research while the server is running.

Official records and fictional demonstration data are kept separate. Missing evidence and unavailable forecasts are shown explicitly.

## Quick start

Requires Python 3.9 or later. The application uses the Python standard library and browser-native JavaScript; no package installation or frontend build is required.

```sh
git clone https://github.com/Jhsiehm/Momentum.git
cd Momentum
python3 -m engine serve --port 8765
```

Open [localhost:8765](http://127.0.0.1:8765). On macOS, you can also double-click `Start Workspace.command`.

The server binds to loopback. First launch seeds fictional demonstration bills. A fresh clone does not include downloaded government records, saved local research databases, or credentials. Local state is stored in the ignored `data/` directory. Keep the server running for scheduled work.

## Optional connections

Copy the example configuration and edit it locally:

```sh
cp .env.example .env
```

Set `OPENROUTER_API_KEY` for research chat and AI extraction; optionally set `OPENROUTER_MODEL`. Congress.gov incremental discovery requires a separate `CONGRESS_API_KEY`. Targeted GovInfo XML imports do not require an API key. Restart the server after changing configuration. Provider calls may incur charges.

Never commit `.env` or API keys. You can use direct research and organization screens without a paid model connection.

## Development

The application itself needs no third-party packages. The complete research test suite also needs the pinned numerical packages in an isolated environment:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-research-text-v1.txt
.venv/bin/python -m unittest discover -s tests -v
node --check web/app.js
```

Node.js is needed only for JavaScript syntax checks, not to run the application.

| Directory | Purpose |
| --- | --- |
| `engine/` | Python service, ingestion, evidence store, models, and research workflows |
| `web/` | Browser interface and locally served fonts |
| `tests/` | Automated regression tests |
| `docs/` | Architecture, research protocols, plans, and operational receipts |
| `scripts/` | Local launch utilities |

See [repository instructions](AGENTS.md) for the commit and progress-log workflow.

## Documentation and progress

- [Historical corpus inventory audit](docs/operations/runs/20261108-bicam-inventory-audit.md): verified bounded acquisition; preserved parser failures and 43 missing identity/date records. Sampling and predictive use remain blocked pending source reconciliation.
- [Retrospective text diagnostic](docs/operations/runs/20261108-retrospective-text-diagnostic.md): four real-data fits on selected historical subsets; small, inconclusive text gain over the structured anchor, worse Brier loss than the stage reference. No validated forecasting or promotion claim.

- [Bill-context experimental plan](docs/research/BILL_CONTEXT_EXPERIMENT_PLAN_V1.md): staged research into bill meaning, text, political context, timing and controlled updates; proposed experiments, not measured gains.
- [Bill-context pilot execution](docs/operations/runs/20261108-bill-context-execution.md): 100 official texts acquired, design review prepared; the original forecasting programme remains gated on evidence reviews.
- [Reciprocal agent audit](docs/operations/runs/20261108-context-peer-audit.md): source, methods and software reviews, peer challenges, verified repairs and unresolved scientific gates.
- [Exploratory calendar results](docs/operations/runs/20261108-exploratory-calendar.md): nine real fits; small mixed gains, no qualifying lead or model promotion.
- [Context-triage experiment](docs/operations/runs/20261108-context-filter-experiment.md): flagged 322 of 2,727 hits while preserving 449/501 reference-quotation coverage; flags are review aids, not legal labels.
- [Expanded candidate-rule experiment](docs/operations/runs/20261108-expanded-candidate-rules.md): fixed-reference locator intersections increased 401→449/501, with 73 added hits; semantic accuracy remains unestablished.
- [Reference v3 and context extractor v2](docs/operations/runs/20261108-reference-v3-context-v2.md): eight separately adjudicated corrections and a forty-bill structural-context run, with unchanged lexical output.
- [Candidate error review](docs/operations/runs/20261108-candidate-error-review.md): source-based review of all 102 locator misses and five suggestions, with separate reference questions and archival follow-up.
- [Design-only mechanism extractor](docs/operations/runs/20261108-design-extractor.md): forty-bill candidate run, explicit abstention and tested effect-matching machinery; no predictive accuracy claim.
- [Larger corpus and readiness](docs/operations/runs/20261108-large-training-corpus.md): 1,000 additional sources, postselection class coverage, historical-rendition audit and extractor evaluation draft.
- [Corrected meanings and source expansion](docs/operations/runs/20261108-mechanism-corrections-and-coverage.md): separate corrected dataset and 200 new bill texts; readiness limits remain explicit.
- [Mechanism and direction review](docs/operations/runs/20261108-mechanism-rubric-v2-resume.md): all 40 design bills annotated and cross-reviewed; corrections and uncertainty preserved before predictive use.
- [Bill-meaning design pilot](docs/operations/runs/20261108-mechanism-design.md): independent agent annotations and reciprocal challenges; uncertain labels retained before predictive use.

- [Workspace guide](WORKSPACE_GUIDE.md): detailed workflows, command examples, and implementation notes. Saved-workspace observations describe development history, not data bundled with a clone.
- [Architecture](docs/ARCHITECTURE.md) and [research protocol](docs/PROTOCOL.md).
- [Roadmap](docs/ROADMAP.md) and [intelligence roadmap](docs/INTELLIGENCE_ROADMAP.md).
- [Changelog](CHANGELOG.md): repository milestones.
- [Development log](docs/DEVELOPMENT_LOG.md): changes, verification, and follow-up work.
- [Research operations status](docs/operations/status.md): research findings and audit receipts. Referenced local data artifacts are not bundled.

## Research limitations

Momentum is not a production forecasting service. Historical availability, outcome coverage, family relationships, and human audit gates constrain which records can be used. Synthetic results demonstrate software behavior, not real-world forecasting skill. Development comparisons do not establish independent validation or justify promoting experimental models into live forecasts.

The application has no authenticated multi-user hosting. Organization profiles are local organizational labels, not access-controlled accounts. Current background work requires a running local server.

## Font licenses

Bundled Source Sans and Source Serif fonts include their licenses in [`web/fonts/`](web/fonts/).
