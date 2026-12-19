# Changelog

## 2026-12-19 — New-bill forecasts and weekly committee alerts

- Added an [opt-in, append-only research ledger](docs/operations/runs/2026-12-19-committee-recall/freeze.md) for both chambers with full census scans, retries, frozen probabilities, local verification and an optional macOS login worker.
- Added [weekly recall comparisons](docs/operations/runs/2026-12-19-committee-recall.md) to Stage backtest. The pooled candidate recovered two events and lost one in the primary 20-review queue. Higher recall at the 50% threshold required substantially more alerts. The baseline remains in place.

## 2026-12-19 — Committee calendars and longer training history

- Added a [read-only stage comparison](docs/operations/runs/2026-12-19-expanded-agenda.md) with 11 targets, seven overlapping evaluation groups, calendar and family uncertainty, 57 parent bodies, and a separate [next-week committee test](docs/operations/runs/2026-12-19-expanded-agenda/weekly.md).
- Published the registrations, fitted research coefficients, exposure and selection audits, case ledgers, [all reviewed stage mistakes](docs/operations/runs/2026-12-19-expanded-agenda/errors.md) and [offline replay instructions](docs/operations/runs/2026-12-19-expanded-agenda/replay.md). First-time 119th stage tests did not clear the practical improvement screen. Live forecasts and audit gates are unchanged.

## 2026-12-19 — Committee agendas and weekly forecasts

- Added [committee agendas, party margins and election timing](docs/operations/runs/2026-12-19-stage-agenda.md) to the read-only Stage backtest view. Compare ten models, date and family intervals, and case-level evidence for 33 stage and time combinations.
- [Named meeting notices](docs/operations/runs/2026-12-19-stage-agenda/weekly.md) helped forecast next-week committee work, with sparse coverage. No stage met the registered improvement rule. No live model changed.

## 2026-12-19 — Priority, scheduling and coalition results

- Added a read-only [stage comparison](docs/operations/runs/2026-12-19-stage-priority.md) for ten model variants across nine 90-day and two 14-day questions. It includes dated hearings, House floor postings, sponsor and backer history, election timing and reciprocal support.
- Published [all paired results](docs/operations/runs/2026-12-19-stage-priority/comparisons.md) and the [research register](docs/research/STAGE_STUDIES.md). Neither expanded model qualified on new families. The audit retained two spurious notice flags and the UI identifies the lack of variation. No live model changed.

## 2026-12-19 — Stage-specific hierarchical forecasts and bill text search

- Added a read-only [four-model comparison](docs/operations/runs/2026-12-19-stage-hierarchy.md) with 20,615 new-family evaluations and a separate replay of 76,379 earlier test observations. No candidate cleared the practical benchmark. Live forecasts are unchanged.
- Added [searchable policy, mechanism, geographic and action groups](docs/operations/runs/2026-12-19-stage-hierarchy/topics.md) and a separate text lookup across 91,262 XML documents with version, session, introduced-only filters and Congress.gov links.

## 2026-12-19 — Legislative category comparisons

- Added a searchable historical comparison to the Stage backtest view with eight grouping options, four outcomes, uncertainty, ranking filters and timing-adjusted comparisons.
- Published the [policy analysis and reproducible case tables](docs/operations/runs/2026-12-18-policy-atlas.md), including dated adverse actions, evidence gaps, independent label review and a separate check of whether policy improved the frozen predictions.

## 2026-12-18 — Stage prediction backtest

- Added **More tools → Stage backtest** with per-Congress probability scores, threshold errors, feature comparisons, sample warnings and a JSON download.
- Completed [108 Docker fits and reviewed 76,379 test observations](docs/operations/runs/2026-12-18-stage-backtest.md). Five early targets improved. All four later targets lost to the reference. No live model or certification change.

## 2026-12-18 — Bill advancement and congressional member histories

- Added [30 examples, stage cohorts and a passage performance audit](docs/operations/runs/2026-12-18-stage-trends.md). The historical comparison covers 53,182 eligible introductions and separates passage, additional chamber action and enactment.
- Added reproducible case tables and spreadsheet builders, committee and topic breakdowns, a review of 696 second-chamber stalls and a local lookup for bill sponsors, cosponsors and individual House and Senate roll calls.
- Compared previous-Congress sponsor and voting histories among similar bills. Prior sponsor passage showed a more consistent association than party agreement. No passage model was fitted or validated, and prospective gates remain unchanged.

## 2026-11-12 — Forecasting-first passage study and independently checked source ledger

- Added a comprehensive execution plan and separate day-30 / next-90-day passage protocol, with a strong stage/chamber/time-remaining reference and matched probability, calibration and prioritization diagnostics.
- Added exact source capture, immutable local paired-forecast receipts and independent replay. The 20-bill live source pilot completed 22 requests; all cases and hashes replayed independently. Missing passage evidence remains unresolved. No passage model was fitted or forecast accuracy established.
- Independent agents found and repaired timestamp-equivalent duplicate issuance, ambiguous XML identities and evidence-mode/chronology gaps. Added adverse-input, concurrency, interruption, CLI and deliberately disabled-guard checks. Made the legacy inventory transport test self-contained with a synthetic ZIP and valid control.
- Final suite: 978 tests run, no failures, one existing retained-data integration skip; 88 focused tests also pass under optimized Python. Prospective launch remains blocked on reviewed evidence, model artifacts and independent timestamps.

## 2026-11-12 — Failure-path audit hardening

- Passage identity and frozen-output checks remain active under optimized Python.
- Evaluation rejects duplicate or malformed outcomes/predictions and compares normalized timestamps.
- Prospective capture rejects clock rollback during issuance; independent attestation remains unavailable.

## 2026-11-11 — Context comparison completed after source-contract corrections

- Removed the publication-completeness exclusion from the separate action-based design and corrected exact signing-annotation handling while requiring independent law-number/date evidence. Preserved previous failures and every label change.
- Two fixed retrospective fits completed: context reduced Brier loss 3.04% against the simple baseline and 8.56% against historical rate. The 0.83% advantage over the stronger action-milestone reference remains uncertain; no model promotion or 60% claim.
- Independent full replay passed, with 908 software tests passing. Detailed receipts include every evaluation case, audited label and exclusion.

## 2026-11-09 — Larger official-source diagnostic and honest stop

- Collected and independently replayed 12,000 official bill records. A separately versioned offline correction recovered dated procedural context without replacing sources or altering baseline data.
- The registered comparison stopped before model fitting because no positive training labels survived its population rules. Preserved the failure; independent diagnosis found that publication-completeness requirements excluded all 333 records with public-law assertions. A separate action-based design is being implemented; no predictive improvement or promotion claimed.

## 2026-11-09 — Official metadata feasibility established

- All 100 fixed official bill-status files downloaded and passed identity/date checks; independent replay matched every case.
- Recorded calendar/context/text-version coverage and all missing fields; 721 tests passed. No predictive improvement or historical availability certification claimed.

## 2026-11-09 — Official population coverage audit

- Enumerated 75,605 current official bill-status identities and independently compared them with the historical corpus.
- Preserved 116 further corpus issues, thirteen official-only and thirty candidate-only identities; moved the next source-readiness study to a separately registered official-directory sample.

## 2026-11-09 — Official-record metadata reconciliation

- Found official dated introduction evidence for five target-period bills with missing corpus metadata, preserving original values and failed source routes.
- Distinguished range-based evidence and corrected renditions; no sample release, historical timing certification or model fit.

## 2026-11-08 — Bounded historical corpus audit

- Verified two historical corpus members through six bounded requests; independently reproduced source-format failures and 43 missing identity/date records.
- Preserved separate registered versions and reversible offset evidence; no sample, predictive fit or model promotion.
- Defined dated context acceptance rules and official-record reconciliation as the next source-readiness step.

## 2026-11-08 — Real-data retrospective text comparison

- Completed four fixed fits on historical source-conditioned subsets: text reduced Brier loss 0.24% versus the structured anchor, but remained worse than the stage reference; uncertainty includes no incremental gain. No model promotion or validated forecast claim.
- Added primary scholarly methods review and verified a new public corpus’s archive structure through bounded downloads.
- Preserved nine preprocessing exclusions and every case result; independent numerical replay passed, with 641 full-suite tests passing.

## 2026-11-08 — Archive-source follow-up and prospective feasibility

- Checked current and inferred legacy archive addresses for eight historical cases; sixteen successful metadata requests returned no capture leads, leaving eligibility unresolved.
- Added independent gate review and a concrete prospective capture draft, including training-data and outcome-maturation constraints. No forecasts or predictive fits ran.

## 2026-11-08 — Synthetic text-pipeline validation

- Added versioned context-preserving text preparation, training-only TF-IDF and a gradient-checked sparse solver.
- Passed a registered synthetic preflight and independent numerical replay; preserved the initial serialization failure in its original version.
- No real forecasting comparison or improvement claim; historical-source and predictive-execution gates remain unresolved.

## 2026-11-08 — Historical-source feasibility and conditional text comparison

- Completed a registered sixteen-request study of eight unresolved sources; current PREMIS/ZIPs did not recover missing historical XML checksums. Eligibility remains unresolved, with all failures and evidence preserved.
- Froze a two-arm, three-fold introduced-text comparison specification and candidate identities; fitting remains blocked by explicit evidence and implementation gates.
- Prepared an exact historical-object evidence request and checked alternate PDF/HTML lineage without sending messages or claiming predictive improvement.

## 2026-11-08 — Structural extractor diagnostic and model-experiment priorities

- Added a separately registered cell-boundary screen retaining every raw locator and full bill/fraction context.
- Fixed forty-design run produced no boundary changes: 2,722 hits, 2,403 context-retained hits and 449/501 quotation intersections remain unchanged. Review found the retained month-name “May” ambiguity; no predictive gain claimed.
- Added a bounded critical-path plan to move effort from locator tuning toward source eligibility and one matched predictive feature comparison.

## 2026-11-08 — Separate structural bill input

- Added authenticated structural sidecars preserving table rows/cells, fraction context, qualified attributes and exact Unicode reading-view mappings.
- Reconciled all forty design bills without changing reading text or reference offsets; independently checked every node and actual table/fraction case.
- Structural consistency does not establish legal interpretation, historical availability or predictive accuracy.

## 2026-11-08 — Source structure and temporal readiness audit

- Added reproducible XML/text accounting and synthetic bill-version, cutoff and calendar-vintage checks.
- Preserved an initial DTD compatibility failure and completed a separately registered correction; identified actual table concatenation and fraction-structure risks while retaining all source text.
- No document-completeness, historical-eligibility or predictive-accuracy certification.

## 2026-11-08 — Known locator regressions recovered

- Added separate bounded subject and amendment-context rules, recovering five useful locators and two missed struck-text flags on the fixed design set.
- Restored reference quotation coverage to 449/501 with no v4 hit losses; preserved all prior results and semantic abstentions. This remains design evidence, not forecasting accuracy.

## 2026-11-08 — Experiment validity audit and recovery plan

- Added versioned source-bound expansion rules, affirmative amendment-context checks and strict source/reference validation.
- Quarantined unvalidated semantic suggestions and documented tested edge cases, historical protocol deviations and the remaining gates before quality or predictive testing.
- Preserved previous experiments and references; fixes do not establish semantic accuracy or a forecasting gain.

## 2026-11-08 — Context-triage design experiment

- Added a separate source-linked warning layer for headings, purpose statements, findings and explicitly struck language.
- Flagged 322 hits without losing reference-quotation coverage; all raw hits remain available and no semantic or predictive accuracy is claimed.

## 2026-11-08 — Expanded bill-mechanism candidate rules tested

- Tested 33 additional locator rule families against fixed corrected design references:48 more effect quotations located, with no lost matches.
- Preserved baseline behavior and abstentions; added review workload is explicit. This is locator coverage, not semantic or predictive accuracy.

## 2026-11-08 — Corrected references and structural bill context

- Applied eight agent-adjudicated corrections in a separate provisional reference version.
- Ran a new extractor wrapper on forty bills, attaching exact structural context while preserving original candidates and abstentions. No predictive improvement claimed.

## 2026-11-08 — Source-based extractor error review

- Reviewed every missed design quotation and all five suggestions; separated vocabulary gaps, implicit effects and missing clause context.
- Preserved reference-direction and deadline-dimension questions for adjudication. Public archival API/ZIP investigation still does not establish historical text identity.

## 2026-11-08 — Design-only bill-mechanism extractor

- Executed a context-preserving candidate extractor on forty corrected design bills; all 480 mechanism decisions remain explicit abstentions pending validation.
- Added externally adjudicated effect-matching machinery and independent review checks. Historical text identity remains unresolved; no predictive improvement claimed.

## 2026-11-08 — Larger dated-source corpus and readiness audit

- Acquired 1,000 additional bill texts in ten audited cycles; source coverage now 1,232 distinct bills.
- Calibration subsets now include positive outcomes, but remain sparse. Documented concrete historical-rendition gaps and drafted extractor evaluation rules; no predictive gain claimed.

## 2026-11-08 — Corrected bill meanings and expanded source coverage

- Applied audited corrections in a separate 40-bill version with 501 evidence-linked effects and explicit uncertainty.
- Acquired 200 additional dated-metadata bill texts for training/calibration; calibration positives and historical certification remain insufficient for predictive testing.

## 2026-11-08 — Resumed bill-meaning agent review

- Completed all 40 primary bill annotations and reciprocal source review after the earlier interruption.
- Preserved 34 peer findings separately from original annotations; predictive readiness and uncertainty remain explicit.

## 2026-11-08 — Mechanism and direction rubric

- Added explicit direction, actor, target, conditions and evidence offsets to bill-meaning annotations.
- Preserved 20 completed provisional cases; remaining annotations and peer review paused by the workspace spending cap. No predictive improvement claimed.

## 2026-11-08 — Bill-meaning design pilot

- Completed independent agent annotations, adjudication and peer challenge for ten design bills across twelve legal mechanisms.
- Added quote/disagreement integrity checks; retained uncertain categories and documented rubric gaps before predictive use. No accuracy or forecast improvement claim.

## 2026-11-08 — Exploratory calendar experiment

- Executed nine registered historical fits under a separate user-authorized exploratory protocol, preserving the frozen paper study.
- Calendar additions produced small average gains but failed the all-period rule; no qualifying lead, model promotion or independent improvement claim.

## 2026-11-08 — Reciprocal agent audit and evidence hardening

- Three agents independently reviewed sources, methods and code, then cross-audited findings and fixes.
- Closed verifier mutation/optimized-mode gaps, added boundary-aware bill text views and source-bound review-page manifests while preserving original evidence.
- Documented remaining population-comparison and review gates; agent agreement is not scientific validation.

## 2026-11-08 — Bill-context pilot and review handoff

- Collected 100 official introduced bill texts; preserved full language and sections for 50 design cases while protecting the 50-case quality partition.
- Added reproducible evidence preparation, calendar encodings, verification and readable review materials. Required human reviews block model experiments; no new predictive improvement claimed.

## 2026-11-08 — Bill-context experimental plan

- Added a complete staged plan for richer bill representations, calendar/context/text experiments and controlled learning.
- Prespecified bounded comparisons and evidence gates; preserved frozen studies and distinguished the 60% aspiration from demonstrated performance. No experiments executed by this planning milestone.

## 2026-11-05 — Live-agent source review workflow

- Added deterministic retained-evidence review packets with immutable selection, source checks and pending human approvals.
- Three live agents audited actual source provenance, training/exposure boundaries and independent replay.
- Closed an exposed-development identity/family exclusion gap in paper preparation; scientific validation and prospective scoring remain blocked.

## 2026-11-05 — Paper protocol and validation readiness

- Added a formal day-180 enactment paper protocol, substantive paper draft, exposure audit and frozen-artifact verification manifest.
- Added isolated evaluation preparation with frozen hashes, identical cases, earlier-only rate/stage baselines, strict source/label/family gates and synthetic numerical verification.
- Documented that independent historical validation is not currently defensible; prospective custody and issuance remain blockers. No new final scores, searches or model promotion.

## 2026-11-05 — Sequential passage development benchmark

- Added a separate day-30 originating-chamber passage benchmark with forward Congress folds, frozen/retrained/adaptive/rate comparisons, provenance manifests, and immutable report files.
- Explicitly block sparse folds and report missing passage labels; preserve the existing enactment engine.
- Narrowed the active milestone to sequential learning evaluation. Official-data learning gains remain unestablished.

## 2026-11-05 — Initial repository baseline

- Versioned the existing local Momentum application, regression tests, design notes, research protocols, and operational receipts.
- Added a public-facing README and preserved detailed implementation history in `WORKSPACE_GUIDE.md`.
- Added a development log and standing repository instructions to commit and push future progress.
- Kept credentials and local runtime/research data outside version control.

This baseline captures existing work; it does not mean all features were implemented on this date or that forecasting performance is validated.

## 2026-11-05 — Historical data audit

- Added per-Congress read-only import diagnostics that distinguish recorded enactments, deadline-qualified outcomes and historical metadata availability.
- Published actual cohort/positive counts, saved baseline results and provenance blockers, with a proposed multi-Congress expansion and protected future evaluation design. No new scoring or predictive-validation claim.

## 2026-11-05 — Expanded forecasting research batch

- Completed 700-bill acquisition and 10 predefined forecasting experiments with separate development and confirmation samples.
- Saved source evidence, fitted weights, independent verification, 12 platform reports and 7 bill collections.
- Recorded mixed results and negative transfer from added training; no production model promotion.

## 2026-11-05 — Execute new sequential workflow

- Recorded a blocked official passage experiment with explicit data-readiness counts, plus a separately labelled six-fold synthetic execution check.
- Saved three platform reports with reproducibility checks. Real-data accuracy improvement remains unestablished.

## 2026-11-05 — Passage evidence acquisition

- Added an official-source audit producing64 corroborated passage positives and584 day30 publication-evidence records, with explicit failures and provenance limits.
- Saved source-backed platform reports and offline verification. Complete negative labels and historical action evidence remain required before sequential scoring.

## 2026-11-05 — Negative passage review

- Added final-calendar/action-history auditing and12 source-reviewed negative outcome labels, with explicit current audit times and no human-certification claim.
- Preserved unresolved cases, source failures and earlier artifacts; saved three platform reports and verified offline reproduction.

## 2026-11-05 — Fixed-survivor follow-up

- Completed a20-bill test with the original-data survivor's weights locked; saved bill-level probabilities and reproducible evidence.
- Lower error than the rate baseline on an all-negative sample; no general improvement or model promotion claimed.

## 2026-11-05 — High-volume survivor evaluation

- Completed1,000-candidate acquisition and736-case fixed-model evaluation, including16 enactments.
- Survivor Brier improved7.50% over its rate baseline on this sample; recorded calibration weaknesses and conditional uncertainty. Saved ten collections and two audited reports; no promotion.

## 2026-11-05 — Controlled survivor/calibration/retraining experiment

- Froze original49-row survivor, monotone calibration on149 separate earlier-Congress bills, and same-feature retraining on198 rows before auditing1,000 new candidates. Added reproducible runner and separate arithmetic/source verifier; previous artifacts remain unchanged.
- Evaluated all696 eligible families,10 enactments: original Brier0.01354544; calibrated0.01365660 (+0.82% worse, interval includes zero); retrained0.01408350 (+3.97% worse, paired interval favors original). Preserve survivor; no challenger promotion or self-improvement claim.
- Validation:36 focused tests; exact offline replay;2,088 probabilities/scores and both bootstraps independently recalculated by separate verifier;3,320 source hashes/lengths checked. Five reports and ten collections saved and API-verified;1,000 current imports retain real observation timestamps.
- Remaining: rare calibration positives, repeated same-Congress exposure, incomplete historical-action/family/human gates; stronger representative training evidence and separately registered time-period validation needed. Receipt: `docs/operations/runs/20261105-three-model.md`.

## 2026-11-05 — Cross-Congress acquisition campaign started

- Completed500-case feasibility and offline replay across113–117:426 eligible checkpoints,411 within-period families,7 positives; discovered75,605 bill identities across113–118. Diagnosed weakened stage separation in the prior retrained model.
- Audited all five final public-law calendars; preserved and explicitly corrected NARA117-354 bill-identity disagreement using calendar and individual law evidence. No prior immutable run changed.
- Registered15,000 development candidates,10,000 count-triggered reserves and5,000 separate confirmation identities. Added resumable acquisition/coordinator, chronological folds, family/label-time gates and one-challenger lock. Large acquisition is running; no completed accuracy or promotion claim.
- Validation:27 focused tests and exact500-case offline replay. Full receipt: `docs/operations/runs/20261105-cross-congress-campaign.md`.

## 2026-11-05 — Legacy source compatibility during scale acquisition

- Large-batch auditing found115-hr3354 uses legacy GovInfo billType/billNumber fields. Added explicit unambiguous identifier normalization with original/parsed hashes; retained original source bytes. Current-time imports now accept the same aliases while retaining the original raw hash. Conflicting aliases are rejected.
- Same-ID retry resolves the parser failure; the bill remains excluded for its missing introduced publication under unchanged evidence rules. An earlier network timeout also recovered without replacement.
- Validation:56 focused temporal/model/import/schema tests passed;500-case feasibility replay rerun after the adapter. Changes amend source compatibility only, before model fitting; frozen statistical rules and previous artifacts remain unchanged.

## 2026-11-05 — Explicit introduction-date conflict disposition

- Official records disagree on116-s4935 introduction (2020-11-30 vs2020-12-01). Both yield day180 after the116th Congress ends. Added explicit source-backed exclusion under every official candidate date; do not choose a date or use the outcome. Retained the disagreement and failed initial attempt.
- A conflict that could change eligibility still blocks.58 focused tests passed, including both-date exclusion and potentially-eligible rejection.

## 2026-11-05 — Additional data triggered and missing-proof quarantine

- The15,000-candidate batch completed with clean recovered acquisition,51,138 source documents and5.795GB retained evidence. Temporal/family checks yielded156 usable training positives and46 development positives, triggering the registered10,000-candidate reserve before any model fitting.
- Reserve113-hr2793 lacks mandatory explicit introduction-date evidence in its official introduced package; retained an explicit provenance quarantine with no features/outcome assigned and no replacement. The pre-fitting disposition amendment does not relax requirements for included rows; unavailable network sources and identity conflicts still block.60 focused tests passed.

## 2026-11-05 — Explicit legislative-day reconciliation

- Reserve114-s895 official introduced header says March27 (legislative day, March26),2015. BILLSTATUS uses March26 and MODS action uses March27. Added a narrowly scoped validator requiring exact package/bill identity and explicit corroboration of both dates in the official introduced header; original BILLSTATUS checkpoint convention stays unchanged.
- Default publication validation remains unchanged; only named adjudicated records use the supplementary validator. Original raw sources and initial failed attempt retained.68 focused tests passed, including missing/wrong-header rejection and publication regressions.

## 2026-11-05 — Cross-Congress campaign completed; no demonstrated gain

- Completed30,500 candidate audits:500 feasibility,15,000 initial development,10,000 automatically triggered reserve and5,000 reserved comparison. Latest forward fold clears training/development evidence gates with227/59 enactments; five fixed methods evaluated across four chronological folds.
- Locked calibrated-all-history challenger on11,871 families/281 enactments. Final comparison:2,315 eligible cases/29 enactments; Brier0.0121439707 vs original0.0121441147, effectively tied; paired95% interval includes zero. Secondary log loss1.98% lower. Primary2% and50-positive gates unmet; preserve survivor, no promotion.
- Explicitly quarantined final118-s4197 unresolved date conflict before scoring, with unchanged model/candidate identities and no replacement. Reported historical exposure and source-disposition amendments.
- Validation:70 focused tests, exact source/fitting/scoring replays, separate61,410-probability arithmetic and102,417 main source-file checks. Full receipt: `docs/operations/runs/20261105-cross-congress-campaign.md`.
- Platform delivery: 25,400 new bill identities, 5,100 unchanged records, four final reports verified through the API, and six 100-candidate collections. Completed campaign releases its research lease; recurring schedules remain unchanged.

## 2026-11-05 — Transfer diagnosis and constrained weight tests

- Preserved the survivor and diagnosed the canceled gains: improved negative-case error was offset by worse positive-case error; calibration partly rescued retraining.
- Tested fixed 25%/50% weight changes on explicitly exposed development evidence. Best blend improves Brier only 0.1195%, conditional interval includes zero; no independent validation or promotion.
- 22 tests, exact replay and 11,575 independently recalculated probabilities passed. Full report saved to the platform campaign chat. Receipt: `docs/operations/runs/20261105-transfer-diagnosis.md`.

## 2026-11-05 — Chronological weight-update consistency tests

- Tested 25%/50% constrained updates against period-specific anchors and full updates in three exposed chronological folds (8,568 evaluation rows, 182 enactments).
- Each update improved two periods and worsened one; no restrained rule passed the all-period criterion. Survivor unchanged; no independent validation or promotion.
- 26 tests, exact refitting replay and 34,272 probability/metric checks passed. Report saved to campaign chat; receipt: `docs/operations/runs/20261105-chronological-weight-updates.md`.

## 2026-11-05 — Granular transfer and feature audit

- Audited nine subgroup partitions, class errors, influential cases, exact feature collisions, calibration/base-model swaps and saved-fit gradients across 8,568 exposed evaluation rows.
- Repeated stage mismatch: introduced-document groups overpredicted, passage-document groups underpredicted. In 117, broad negative-case losses outweigh enactment gains; calibration partly rescues Brier. L2 gradient cancellation makes regularization a specific hypothesis, not a proven fix.
- No new fitted candidate or promotion. 29 tests, exact replay and 34,272 hybrid probability checks passed. Report saved to platform; receipt: `docs/operations/runs/20261105-granular-transfer-audit.md`.

## 2026-11-05 — Controlled regularization and stage experiments

- Fixed L2=0.05 with unchanged inputs improves Brier/log loss in all three exposed development periods; mean relative Brier gain 8.24% versus period-specific L2=0.2 controls. Categorical stage alone worsens two periods. This is not a survivor or independent-evidence win.
- Stage separation improves but residual calibration errors and larger saved-fit gradients remain. Convergence sensitivity is required before freezing a candidate. Survivor unchanged; no combined final fit or promotion.
- 32 tests, exact refitting replay, 51,408 independently recalculated probabilities and platform API delivery passed. Receipt: `docs/operations/runs/20261105-stage-regularization.md`.

## 2026-11-05 — Converged weaker-penalty candidate frozen for research

- Training-only gradient stopping confirms L2=0.05 improves all three exposed development folds, averaging 8.39% lower Brier against converged L2=0.2 controls. Both penalties reach tolerance; calibration procedure unchanged.
- Frozen separate candidate on 11,871 historical families/281 enactments, 9,496 core and 2,375 calibration rows. No fresh survivor comparison, independent validation or promotion.
- Retained initial numerical-warning artifacts; accepted explicit finite-checked einsum rerun agrees within 6.94e-16. 35 tests, exact replay and 34,272 scalar probability checks passed. Platform report saved. Receipt: `docs/operations/runs/20261105-convergence.md`.

## 2026-11-05 — Research log consolidation

- Added a consolidated development-log handoff linking all five recent research commits and detailed receipts, with frozen candidate/survivor digests and the pending independent-evaluation gate. Rechecked artifact hashes; no model or schedule changes.
