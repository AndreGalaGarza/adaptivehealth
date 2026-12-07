# AdaptiveHealth project status — December 7, 2026

## Executive assessment

The mandatory RQ2-only Level 1 experiment is **complete and scientifically validated within its synthetic design**. The core run records all 3,000 independent replication pairs and required outputs. Independent recomputation and clean-environment replay passed. The final presentation and private preparation guide are available; the presenter still needs to review, rehearse and submit them. There is no evidence that any external submission, sharing, email, or presentation has occurred. The separate final report is student-authored and outside this session's scope.

**Urgent deadline discrepancy:** the current owner instruction says slides are due **December 8, 2026, 11:59 PM Eastern**, while `planning/ASSIGNMENT_INSTRUCTIONS.md` says **December 6, 11:59 PM**. The current official course site/instructor must resolve this conflict immediately; the latter date has already passed. No deadline exceptions are stated. Instructor feedback recorded in `planning/FEEDBACK_INTEGRATION.md` says the presentation *should* be December 9, but the actual date, time, and randomly generated order require confirmation from current course information.

## Technical implementation: T01–T28

Labels reflect underlying evidence, not an administrative assertion. G1–G7 are technical milestones under `evidence/owner-execution-amendment-2026-12-01.md`; old personal-signature gates are superseded, while substantive checks remain. See `planning/PLAN.md` for task definitions.

| Task | Status | Evidence |
|---|---|---|
| T01 repository/environment | COMPLETE | `pyproject.toml`, `requirements.lock`, tests and Git history |
| T02 configuration | COMPLETE | `config/design_v1.json`, `src/adaptivehealth/config.py`, tests |
| T03 independent RNG streams | COMPLETE | `src/adaptivehealth/simulation.py`, manifest seed lineage, `tests/test_pipeline_reproducibility.py` |
| T04 typed batches/provenance | COMPLETE | `src/adaptivehealth/simulation.py`, `tests/test_independence.py` |
| T05 reward/context moments | COMPLETE | `src/adaptivehealth/simulation.py`, `tests/test_dgp.py`, validation TEST-003/005 |
| T06 randomization/propensities | COMPLETE | `src/adaptivehealth/simulation.py`, `tests/test_policies_logging.py`, TEST-007 |
| T07 bounded rewards/batches | COMPLETE | `src/adaptivehealth/simulation.py`, `tests/test_dgp.py`, core validation |
| T08 fixed policies | COMPLETE | `src/adaptivehealth/policies.py`, `tests/test_policies_logging.py` |
| T09 analytical truth | COMPLETE | `src/adaptivehealth/policies.py`, `truths.csv`, `tests/test_dgp.py` |
| T10 OLS models | COMPLETE | `src/adaptivehealth/estimators.py`, `tests/test_ols_estimators.py`, fit diagnostics |
| T11 counterfactuals/nonleakage | COMPLETE | `evidence/T11-codex.md`, `tests/test_independence.py`, validation TEST-013/014 |
| T12 ordinary IPW | COMPLETE | `evidence/T12-codex.md`, hand-formula tests, TEST-016/017 |
| T13 DR estimators | COMPLETE | `evidence/T13-codex.md`, hand-score and fitted-policy tests, TEST-018/019 |
| T14 independent formula audit | COMPLETE | `evidence/T14-G2-codex.md`, core `validation.json`, independent recomputation |
| T15 single replication | COMPLETE | `src/adaptivehealth/experiment.py`, integration tests and saved smoke |
| T16 output persistence | COMPLETE | `src/adaptivehealth/outputs.py`, saved outputs and integration tests; reconstructed tests documented in `evidence/T15-T16-source-recovery.md` |
| T17 smoke CLI | COMPLETE | `evidence/t17-smoke-20261202/`, `src/adaptivehealth/run.py` |
| T18 integration/failure injection | COMPLETE | `tests/test_t18.py`, `tests/test_failure_integration.py`, `evidence/full-regression-20261202.log` |
| T19 replication runner | COMPLETE | `src/adaptivehealth/core_run.py`, `tests/test_t19.py`, full manifest |
| T20 summary metrics | COMPLETE | `src/adaptivehealth/metrics.py`, `tests/test_metrics.py`, 27 summary rows |
| T21 screening/triage | COMPLETE | `tests/test_t21_screens.py`, core `validation.json` has pass and no warnings |
| T22 execute Level 1 | COMPLETE | `results/core-design-v1-20261202/run_manifest.json`, saved tables and hashes |
| T23 replay and audit | COMPLETE | `artifacts/core-design-v1-20261202/independent-check-v1.json`; full recomputation and clean replay |
| T24 table and figures | COMPLETE | `artifacts/core-design-v1-20261202/summary_table.md`, `figures/` |
| T25 reproducibility and attribution | COMPLETE | `README.md`, `AI_USE_LOG.md`, lockfile and recorded replay |
| T26 presentation and rehearsal | PARTIALLY COMPLETE | Deck and guide created; presenter review and actual rehearsal not evidenced |
| T27 student-authored report | UNVERIFIED | Human-owned and outside this session; no report work undertaken or completion asserted |
| T28 final submission/package | PARTIALLY COMPLETE | Technical presentation files exist; course sharing, email, and human-owned deliverables are unverified |

| Milestone | Status | Evidence/qualification |
|---|---|---|
| G1 DGP | COMPLETE | exact and seeded screens in `artifacts/core-design-v1-20261202/validation.json` |
| G2 estimators | COMPLETE | TEST-013–019, estimator fixtures and independent recomputation; no human approval claimed |
| G3 policies/truth | COMPLETE | analytical truth, policy tests, saved truths |
| G4 integration | COMPLETE | saved smoke, independent integration/failure tests; see T18 |
| G5 completed simulation and replay | COMPLETE | full counts and independent-check pass; core and replay tables identical modulo run ID |
| G6 scientific validation and documentation | COMPLETE | validation, figures, README, manifests and replay evidence |
| G7 final package/course delivery | PARTIALLY COMPLETE | technical files created; actual human review, report and submission not established |

## Scientific evidence inventory

- Design: `config/design_v1.json` and `artifacts/core-design-v1-20261202/config_resolved.json`; independent one-step contexts; 0.5 balanced logging; fixed never, always and available rules; separate training and evaluation samples of equal size 500, 1,000, 2,000. Reward is simulated next-hour activity; no real HeartSteps participant data.
- Run `core-design-v1-20261202`: manifest reports `complete_core`, 3,000/3,000 pairs, 27,000 estimates, 27 summary rows and 6,000 OLS diagnostics; zero failed replications. The large `results/` files are Git-ignored but exist locally; their SHA-256 hashes match `artifacts/core-design-v1-20261202/LARGE_FILES.sha256`.
- Analytic ground truths: 16, 19, 19.5 minutes, respectively. These are stipulated population expectations, not empirical estimates. `truths.csv`, simulator algebra, and unit checks agree.
- Estimators: unnormalized Horvitz–Thompson IPW and two DR scores with full/reduced OLS. Hand-value tests and independent recomputation of all 27,000 estimates passed; maximum relative discrepancy 6.14e-15. The reduced model omits action interactions. Independent training/evaluation role/lineage tests and evaluation-reward perturbation checks provide evidence against leakage.
- Reproducibility: the saved independent check reports identical results for `core-replay-v1-20261202` modulo experiment ID. The run manifest records revision, seed mapping, environment, counts and checksums. `evidence/full-regression-20261202.log` records 1,266 tests for that earlier check; do not confuse this with the separate later 1,495-test figure in `evidence/post-core-checks.md`.
- Outputs: frozen summaries, true values, two original figures and `summary_table.md` under `artifacts/core-design-v1-20261202/`. The new deck uses single-panel figures derived from the same CSV; the complete table covers all policies.
- Empirical results: IPW/DR RMSE ratios 1.99–2.22 across the nine policy/size settings; reduced DR RMSE 1.1–2.7% above full DR in these settings; largest absolute bias/MCSE 2.27, all within the prespecified 6-MCSE screen. Example: always policy at n=500, RMSE 1.0096 (IPW), 0.4754 (DR-full), 0.4834 (DR-reduced) minutes. These findings do not establish universal superiority.
- Limitations: both sample sizes increase together; DR uses extra training data; no RMSE-difference confidence interval, estimated policy contrast, estimated/wrong propensity, unequal-logging experiment, patient trajectory or clinical efficacy result. Synthetic beta outcomes do not have point mass at zero. No unresolved core validation flags were recorded; the reconstructed historical test source is disclosed in its evidence file.

## Presentation verification and readiness

`presentation/AdaptiveHealth_Final_Presentation.pptx` contains 12 total slides: title, 10 content, thank-you/Q&A. The conservative visual inventory is five: a policy truth table (slide 4), training/evaluation diagram (slide 6), single-panel RMSE plot (slide 7), single-panel bias/MCSE plot (slide 8), and results table (slide 9). The planned talk is 11:40 plus 3 minutes for questions. Methods, data, question, results, interpretation, and delivery are addressed across the deck and guide. The PowerPoint is editable; charts are embedded graphics, while text and tables are editable. Its references and AI-use disclosure are on the final slide. The author name was carried from the existing deck; team membership still needs personal confirmation.

The PPTX was opened programmatically and its slides and embedded data inspected. The PDF was assembled from the prior PowerPoint-exported PDF with the two revised chart images replaced in their corresponding positions. All 12 PDF pages were rendered and visually inspected. This environment cannot launch PowerPoint/LibreOffice, so a fresh direct rendering of the revised PPTX was unavailable; the user should open it in PowerPoint and check the two replacement plots, equations and alignment against the PDF before sharing. The PDF and PPTX use the same source slide content and chart images, but renderer-level equivalence is not independently established. The presentation is self-contained and usable offline.

## Remaining responsibilities and deadlines

1. **Immediately verify the conflicting slide deadline and actual presentation date/time/order** against the current course site or instructor. The user states December 8, 2026 at 11:59 PM Eastern; the saved instructor file says December 6. Order is randomly generated; no exceptions are stated.
2. Personally review the final deck, author names, references, conclusions, and direct PPTX rendering. Rehearse with `presentation/PRESENTATION_GUIDE.md` to 11:40; oral limit 12 minutes plus 3 minutes Q&A.
3. Upload or share the slides on the authorized platform; confirm instructor and GSI access; add the slide link to **Column Q** of the designated course spreadsheet; send **one email per team** to the instructor, CC the GSI. Complete before the confirmed deadline and, per the current user instruction, no later than December 8 at 11:59 PM Eastern. None of these external actions has been performed.
4. Separate student-authored report reminder only: deadline **December 15, 2026, 11:59 PM Eastern**; no deadline exceptions. This session did not produce or prepare report content.
5. Instructor/teammate dependencies: confirm deadline/schedule and team identity/contributions as applicable; no claims of teammate participation are inferred. Optional Level 2/3 extensions are unnecessary and not authorized.

Codex can perform further technical fixes to the authorized presentation if a defect is found. Presenter-owned review, genuine understanding, rehearsal and submission remain personal responsibilities.

## Readiness determinations

- **Technical implementation:** READY for the frozen Level 1 scope.
- **Scientific results:** READY for a bounded simulation presentation, subject to limitations above.
- **Slides:** READY FOR PERSONAL REVIEW; fresh PPTX rendering remains unverified in this environment.
- **Oral delivery:** NOT YET VERIFIED; rehearsal and independent understanding required.
- **Actual submission:** NOT VERIFIED; no sharing or email claimed.

## Session verification notes

The three slide citations were checked against publication records: [Horvitz and Thompson (1952)](https://doi.org/10.1080/01621459.1952.10483446), [Dudík and colleagues (2014)](https://imstat.org/publications/sts/sts_29_4/STS_29_4.pdf#page=8), and [Klasnja and colleagues (2015)](https://pubmed.ncbi.nlm.nih.gov/26651463/). The existing deck's automated checks passed before adaptation (39 table/truth cells checked); the revised deck retained those tables. Its two single-panel plots are regenerated directly from the same summary CSV. The revised PPTX and PDF each contain 12 pages/slides and the prescribed five visuals. All PDF pages were rendered and inspected, including a full-size check of the revised bias plot.

A new full-suite test run was started in this environment but stopped early while still progressing; it is **not** a new passing full-suite claim. The historical test logs and saved independent checks remain the evidence for the experiment; no simulation code was changed in this session.
