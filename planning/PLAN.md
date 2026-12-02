**Owner-authorized execution amendment — 2026-12-01 (controlling):** The owner confirms G1–G7 personal approval gates were internal planning choices and revokes their use as execution prerequisites, including mandatory signatures, independent human hand calculations, and approval questionnaires. Historical gate wording and records below are retained for traceability and are superseded to that extent. G1–G7 now name technical validation milestones only: their substantive deterministic, provenance, reproducibility and statistically justified checks remain required, with documented triage of stochastic anomalies. Agents may conduct and record technical reviews without claiming human approval. Tutored IPW/DR calculations retain their truthful attribution and automated fixture evidence. TEST-015 actual output-row exclusion remains due at T15; TEST-022 actual run-context failure logging remains due before the T17 saved smoke; both require independent technical verification at T18. No unexecuted check is passed. Optional T29–T35 remain out of scope absent explicit authorization. Preserve genuinely applicable course requirements, truthful AI attribution, and student authorship and interpretation of the final report. This amendment changes no scientific design or final scientific acceptance criterion. See `evidence/owner-execution-amendment-2026-12-01.md`.

# AdaptiveHealth — Phase 4 Implementation Plan (`PLAN.md`)

## 1. Document status and source references

| Field | Value |
|---|---|
| Phase | 4 — dependency-aware implementation planning only |
| Prepared | **November 21, 2026** (America/Detroit / Eastern Time) |
| Plan status | **Planning complete; implementation not started or independently tested** |
| Contract | `SPEC.md` **v1.0.0** (`design_v1`); mandatory Level 1, conditional Levels 2/3 |
| Approved scientific decisions | `INTERVIEW_DECISIONS.md` DEC-001–DEC-031; frozen |
| Primary research question | **RQ2 only** — how accurately IPW and DR estimate simulated randomized policy values |
| Immediate next authorized phase | Phase 5 only on separate user authorization; this document contains **no implementation code or Claude Code prompts** |

**Sources read in full before planning:** `FEEDBACK_INTEGRATION.md` (Phase 0; instructor response IDs FB-001–005), `PROJECT_DESCRIPTION.md` (Phase 1, superseded where provisional), `INTERVIEW_DECISIONS.md` (Phase 2, final student-approved design), and `SPEC.md` (Phase 3, authoritative technical contract). Authority: verified course/instructor requirements > student-frozen Phase 2 decisions/approved-spec implementation > provisional earlier descriptions > implementation conveniences. The available course syllabus file is a **derived guide**, not verified current Canvas instructions. The original approved proposal is historical broader RQ1/RQ2 scope; it does not override DEC-001. No source justifies a new learned-policy feature. All numerical choices were student-selected, **not individually instructor-approved**.

**Source audit:** all four files are accessible; no blocking scientific contradiction was identified. Section 19 lists administrative/feasibility items. Version changes to scientific formulas, sample design, estimands or policies require an explicit student-approved amendment, not a Claude Code inference. Verified implementation defects require logged corrections and reruns of affected outputs. This is a technical plan, not final-report prose or evidence of experimental results.

**Approved G2 sequencing amendment (2026-12-01):** The student approved `evidence/G2-sequencing-proposal.md`, subject to preserving every scientific acceptance criterion and recording unexecuted tests as deferred, not passed. The original T14 and G2 requirements below are retained as the full requirements. For G2 entry only, the output-row part of TEST-015 and the run/replication-context logging part of TEST-022 are deferred because their actual surfaces do not yet exist. All available estimator-level hard fixtures and independent signed human review remain required. Check TEST-015's actual emitted rows at T15; implement and exercise TEST-022's actual failure logging at the first run boundary before T17's saved smoke. Independently verify both and the failure artifact at T18/G4. Record outcomes and block G4 on failure; no complete_core or final scientific acceptance is possible with unresolved mandatory checks. This amendment does not approve G2 or authorize T15.

## 2. Project objective and protected MVP

**Protected minimum:** one documented, reproducible Level 1 balanced-logging study that evaluates three *fixed* deterministic policies on separately generated logged observations, using ordinary Horvitz–Thompson IPW plus DR-full and DR-reduced; computes exact population truths; and reports per-cell repeated-simulation bias, empirical variance/SD, RMSE, and MCSE of bias. RMSE is the primary point-accuracy criterion. No RQ1, policy learning, additional estimator or app is part of this design.

| Frozen object | Implementation invariant |
|---|---|
| Context | Independent `C1~Uniform(0,60)`, `C2,C3~Bernoulli(0.5)` |
| Conditional reward mean | `mu=10+0.1*C1+4*C2+2*C3+A*(-2+8*C2+2*C3)` |
| Reward | `60*Beta(20*mu/60,20*(1-mu/60))`; theoretical support `(0,60)` |
| Known logging | Mandatory `P(A=1|C)=0.5`; optional Level 3 `0.2` if C2=0, `0.8` if C2=1; stored `e_logged=e(A|C)` |
| Fixed target policies / population truths | `never=0 →16`, `always=1 →19`, `available=C2 →19.5` activity minutes |
| Train/eval | **Independent** per `(scenario,n,b)`; one shared evaluation dataset for all nine policy–estimator estimates |
| OLS nuisance fits | Full `[1,C1,C2,C3,A,A*C2,A*C3]`; reduced `[1,C1,C2,C3,A]`; unpenalized stable least squares on `train` only |
| Primary estimators | `ipw`, `dr_full`, `dr_reduced`; no clipping, normalization, propensity fitting or oracle nuisance |
| Final Level 1 grid | Balanced only; `n_train=n_eval ∈ {500,1000,2000}`, **B=1000** per n |
| Complete primary evidence | **3000** independent train/eval replication pairs; **27,000** primary estimates; **27** summary rows; **6000** OLS fit-diagnostic rows; 2 core figures |

For deterministic target actions `t_i=pi(C_i)` and the **observed-action** logged propensity `e_i=e(A_i|C_i)`, the contracted scores are:

\[\widehat V_{\mathrm{IPW}}(\pi)=\frac1n\sum_i\frac{\mathbf1(A_i=t_i)}{e_i}R_i,\quad \widehat V_{\mathrm{DR},m}(\pi)=\frac1n\sum_i\left[\widehat m(C_i,t_i)+\frac{\mathbf1(A_i=t_i)}{e_i}\{R_i-\widehat m(C_i,A_i)\}\right].\]

The target is **fixed population** `V(pi)=E_C[mu(C,pi(C))]`, not the evaluation-specific average of oracle means. IPW and either DR remain unbiased under correct known logging and independent evaluation even when the reduced outcome model is misspecified; **no lower-variance DR ranking is a required outcome**. The design changes both training and evaluation size together, so it cannot isolate either contribution.

## 3. Implementation principles

1. **Vertical slice before scale:** context → randomized known logging and beta reward → fixed policy → exact truth → independent train-only OLS fit → held-out IPW/DR → error → saved nine-row result. Only after G4 may the replication loop be expanded.
2. **Scientific gates before downstream work:** exact mathematical and provenance test failures stop related work; stochastic six-SE screens require recorded review, not arbitrary forced closeness.
3. **Frozen science / flexible engineering:** follow SPEC v1.0.0 literally; refactor only within approved interfaces; no silent change to DGP, estimand, policy, sizes, B or formulas.
4. **One bounded Claude Code change at a time:** inspect the specified files, implement only the task, run its listed SPEC tests, show real results/diff, report failures and stop for named review. No prompts in Phase 4.
5. **Stable IDs and deterministic outputs:** fixed seeds and split lineage, no Python `hash()`, no silent dropped replications, canonical output order, manifest and hashes.
6. **No result-driven redesign:** failed deterministic tests need corrections and reruns; unusual finite-sample findings need diagnostics and honest reporting, not changed seeds or preferential exclusions.
7. **Protect authorship:** Claude can implement/test technical code and help with slide support; student independently interprets results, authors report prose and verifies AI attribution.

## 4. Architecture and workstream overview

| Workstream | Scope / owned components | Earliest scientific gate |
|---|---|---|
| A — repository foundation | `pyproject.toml`, lockfile, typed config, stream map, batch schema, `tests/`, entrypoint basics | G1 prerequisites |
| B — DGP | `simulation.py` contexts, logging, beta draws and moment diagnostics | **G1** |
| C — policies/truth | `policies.py` and exact analytic truth | **G3** |
| D — IPW/DR | `estimators.py` 7/5-column OLS, counterfactuals, IPW and DR, lineage | **G2** |
| E — first complete experiment | `experiment.run_replication`, `outputs.py`, CLI one-run smoke | **G4** |
| F — independent replications | runner, `metrics.py`, 3000 core replications and 27 cells | **G5** |
| G — scientific validation | seeded diagnostics, leakage/rank tests, failures and clean replay | **G1–G6** |
| H — results/deliverables | tables, two figures, README, logs, student slide/report preparation | **G6/G7** |
| Conditional Level 2 | theory IPW SD, RMSE bootstrap, nuisance MSE, paired comparisons/contrasts | Only after G5 |
| Conditional Level 3 | full unequal-logging condition grid + conditional figure | Only after G5 |

**Minimal repository target:**

```text
adaptivehealth/
  SPEC.md  PLAN.md  README.md  AI_USE_LOG.md
  pyproject.toml  requirements.lock
  config/design_v1.json
  src/adaptivehealth/{__init__,config,simulation,policies,estimators,experiment,metrics,outputs,run}.py
  tests/{test_dgp,test_policies_logging,test_ols_estimators,test_independence,test_metrics,test_pipeline_reproducibility}.py
  results/<experiment_id>/{config_resolved.json,run_manifest.json,truths.csv,estimates.csv,summaries.csv}
  results/<experiment_id>/figures/{rmse_by_n.png,bias_with_mcse.png}
  results/<experiment_id>/diagnostics/{fit_diagnostics.csv,validation.json}
  presentation/                 # student-controlled; optional planning/evidence files
  report/                       # student-owned writing; Claude writes no report paragraphs
```

Use stdlib + NumPy/pandas/Matplotlib/pytest, `numpy.linalg.lstsq`, venv/pip and one CLI. No dashboard, database, cloud orchestration, background jobs, learned policy, hyperparameter tuner, or additional scientific method. Specific paths follow SPEC §15; `AI_USE_LOG.md`, report/presentation checklist files are light project-management records, **not scientific modules**. Original SPEC `results/` subpaths remain authoritative for numerical artifacts.

## 5. Ordered task list

**Effort labels:** S = roughly one focused implementation session; M = one to two focused sessions; L = a potentially longer execution or student-authorship block. These are *task-size* estimates, not assumptions about available weekly hours. Human-owned tasks are explicitly marked. A conditional task is not mandatory unless the corresponding Level 2/3 feature is enabled and claimed complete.

| Order | Task | Workstream | Priority | Prerequisites (task IDs) | Target validation gate |
|---:|---|---|---|---|---|
| 1 | **T01** — Initialize minimal repository and pinned test environment | A | M | None (entry task) | — |
| 2 | **T02** — Frozen configuration and smoke/final modes | A | M | T01 | — |
| 3 | **T03** — Deterministic independent RNG stream mapping | A/G | M | T02 | — |
| 4 | **T04** — Typed observation batches and provenance checks | A/G | M | T02, T03 | — |
| 5 | **T05** — Pure context, reward-mean and moment calculations | B | M | T03, T04 | — |
| 6 | **T06** — Known logging assignments and propensities | B | M | T05 | — |
| 7 | **T07** — Scaled-beta rewards and complete independent batches | B/G | M | T04, T05, T06 | G1 |
| 8 | **T08** — Three immutable deterministic target policies | C | M | T04 | — |
| 9 | **T09** — Exact analytical population truth registry | C/G | M | T05, T08 | G3 |
| 10 | **T10** — Explicit full/reduced OLS designs and stable solver | D | M | T04, T07 | — |
| 11 | **T11** — Counterfactual predictions and nonleakage controls | D/G | M | T10, T04 | — |
| 12 | **T12** — Ordinary Horvitz–Thompson IPW | D | M | T06, T08, T04 | — |
| 13 | **T13** — DR score and two approved nuisance variants | D | M | T11, T12 | — |
| 14 | **T14** — Independent formula, input and leakage audit | G | M | T09, T11, T12, T13 | G2 |
| 15 | **T15** — One-replication scientific execution path | E | M | T07, T09, T14 | — |
| 16 | **T16** — Primary output schemas and collision-safe persistence | E/H | M | T02, T15 | — |
| 17 | **T17** — Minimal CLI and saved one-run smoke experiment | E | M | T15, T16 | — |
| 18 | **T18** — Single-run integration and failure-injection gate | E/G | M | T17, T14 | G4 |
| 19 | **T19** — Repeated-replication runner with fail-closed accounting | F | M | T18, T03 | — |
| 20 | **T20** — Repeated-simulation summary metrics and analytic joins | F | M | T19, T09 | — |
| 21 | **T21** — Scientific screening and machine-readable triage system | G | M | T20, T07 | — |
| 22 | **T22** — Execute and validate complete balanced Level 1 | F/G | M | T19, T20, T21, T16 | — |
| 23 | **T23** — Clean-run reproducibility and G5 audit | G | M | T22 | G5 |
| 24 | **T24** — Auditable core scientific table and two figures | H | M | T23 | — |
| 25 | **T25** — Reproducibility README, scope limits and AI-use provenance | H | M | T17, T23 | G6 |
| 26 | **T26** — Presentation-support materials and scientific rehearsal | H/human | M | T24, T25 | — |
| 27 | **T27** — Student-authored report preparation and claim verification | H/human | M | T24, T25 | — |
| 28 | **T28** — Final package, integrity, course-submission verification | H/human | M | T23, T24, T25, T26, T27 | G7 |
| 29 | **T29** — Optional exact theoretical IPW SD diagnostic | G/F | C-L2 | T23 | — |
| 30 | **T30** — Optional paired whole-replication RMSE bootstrap | F/G | C-L2 | T23 | — |
| 31 | **T31** — Optional observed/target-action nuisance mean MSE | D/G | C-L2 | T23, T11 | — |
| 32 | **T32** — Optional paired estimator-error comparisons | F/G | C-L2 | T23, T20 | — |
| 33 | **T33** — Optional three paired policy contrasts | F/G | C-L2 | T23, T20, T09 | — |
| 34 | **T34** — Optional complete unequal-logging replication extension | F/G | C-L3 | T23, T19, T21, T06 | G5 extension |
| 35 | **T35** — Optional logging-comparison figure from complete extension | H | C-L3 | T34, T24 | — |

**Critical path:** T01 → T02 → T03/T04 → T05 → T06 → T07 (**G1**); T08 → T09 (**G3**); T10 → T11 → T12/T13 → T14 (**G2**); T15 → T16 → T17 → T18 (**G4**) → T19/T20/T21 → T22 → T23 (**G5**) → T24/T25 (**G6**) → student T26/T27 → T28 (**G7**). The listed sequence is illustrative: T08 can start after T04 and T12 can progress independently of T10; the exact prerequisites in this table control. All optional T29–T35 wait for validated G5 and never block required Level 1.

## 6. Detailed task specifications

### T01 — Initialize minimal repository and pinned test environment 

- **Objective:** Create importable src-layout Python project, small pytest suite, venv/pip instructions and dependency locking workflow.
- **Rationale:** The scientific executable must be independently installable; no app, services or CI platform are needed.
- **SPEC requirements:** REQ-022, REQ-024, REQ-035. **Priority:** M.
- **Dependencies:** None; repository entry task. **Files/modules:** `pyproject.toml`, `requirements.lock`, `src/adaptivehealth/__init__.py`, `tests/`, `.gitignore`, initial `README.md`.
- **Inputs:** SPEC §§15,18.3 and empty/new repository. **Outputs:** Pinned, clean-installable package and a passing import/pytest smoke check.
- **Implementation boundaries:** No statistical functions, dashboard, cloud runner or report prose; proposed exact package versions must be verified on the actual platform.
- **Automated tests:** TEST-037, TEST-045, TEST-047. Run installation in a fresh venv, `python -m pytest`, package import; document actual package and BLAS versions.
- **Statistical validation:** None beyond verifying no conflicting dependency behavior; scientific results not claimed.
- **Definition of done:** Environment resolves, import/tests succeed and pinned transitive dependencies can be reproduced.
- **Expected effort:** S (~1 focused session). **Primary risk:** Package incompatibility or unpinned solver; stop before dependent code.
- **Human review:** Student approves environment record and independently runs setup once.

### T02 — Frozen configuration and smoke/final modes 

- **Objective:** Implement typed `ExperimentConfig`, strict JSON loader, immutable design identity and separate smoke/final mode validation.
- **Rationale:** Prevent accidental estimator, policy, DGP or replication-grid changes; allow tiny runs only if clearly labelled smoke.
- **SPEC requirements:** REQ-001, REQ-008, REQ-013, REQ-026, REQ-029, REQ-035. **Priority:** M.
- **Dependencies:** T01. **Files/modules:** `config/design_v1.json`, `src/adaptivehealth/config.py`, `tests/test_pipeline_reproducibility.py`.
- **Inputs:** SPEC §§3,18.1 and proposed engineering defaults. **Outputs:** Canonical resolved config with `design_v1`, B=1000 and sizes 500/1000/2000 in final mode; smoke marker.
- **Implementation boundaries:** No CLI override for scientific constants or unapproved policy/estimator; optional levels are switches, not new parameter grids.
- **Automated tests:** TEST-001, TEST-015, TEST-023, TEST-045, TEST-046. Mutate each frozen coefficient/field, unknown keys, estimator/policy name, forbidden unequal-only final request; assert typed `ConfigError`.
- **Statistical validation:** Check frozen scientific constants against SPEC and that smoke cannot masquerade as final.
- **Definition of done:** All valid/invalid config fixtures pass; accepted configuration has deterministic fingerprint.
- **Expected effort:** M (~1–2 focused sessions). **Primary risk:** Drifting config or unrecognized options.
- **Human review:** Student checks constant-by-constant comparison before G1.

### T03 — Deterministic independent RNG stream mapping 

- **Objective:** Implement exact `streams_v1` `SeedSequence` spawn-key derivation for context/action/reward, roles, conditions and replication IDs.
- **Rationale:** Reproducible independence requires immutable, order-invariant keys rather than global RNG or Python hash.
- **SPEC requirements:** REQ-015, REQ-028. **Priority:** M.
- **Dependencies:** T02. **Files/modules:** `src/adaptivehealth/config.py` (stream helper), `tests/test_pipeline_reproducibility.py`.
- **Inputs:** Validated config, base seed 8302026; literal namespace/scenario/n/b/role/stage codes from SPEC §18.2. **Outputs:** Stable generator and persisted spawn-key descriptors; independent purpose-specific streams.
- **Implementation boundaries:** No shared train/eval or cross-condition streams, implicit `.spawn()` sequence, or use of system time as seed.
- **Automated tests:** TEST-025, TEST-026. TEST-025 full key enumeration and reordering; TEST-026 same-key replay and different-key fixtures.
- **Statistical validation:** Validate unique keys, rather than claiming theoretical independence from different draws alone.
- **Definition of done:** Stream keys collision-free for full planned grid and replay unchanged by loop order.
- **Expected effort:** S (~1 focused session). **Primary risk:** Subtle seed collision/change of draw order.
- **Human review:** Student reviews exact code/codes in SPEC §18.2.

### T04 — Typed observation batches and provenance checks 

- **Objective:** Create immutable train/eval batch containers, shape/value validation and stable split/row lineage IDs.
- **Rationale:** Type and lineage barriers prevent accidental evaluation-outcome use during fitting and wrong propensity row alignment.
- **SPEC requirements:** REQ-007, REQ-011, REQ-027. **Priority:** M.
- **Dependencies:** T02, T03. **Files/modules:** `src/adaptivehealth/simulation.py` (batch types and validators), `tests/test_independence.py`.
- **Inputs:** SPEC §16.1 batch fields and §17 exception types. **Outputs:** Validated `TrainingBatch`/`EvaluationBatch` metadata and typed failures.
- **Implementation boundaries:** No fake participant identifiers or requirement to persist raw records; batch constructors may be internal.
- **Automated tests:** TEST-013, TEST-020, TEST-022. Invalid shape, type, range, row IDs, mismatched role and run/split identity fixtures produce specified typed errors.
- **Statistical validation:** Check `e_logged` is the observed-action probability, 0<e≤1, finite; not just a generic float.
- **Definition of done:** Every accepted batch has aligned length-n arrays and distinct train/eval split IDs.
- **Expected effort:** S (~1 focused session). **Primary risk:** Row misalignment and spoofed split roles.
- **Human review:** Student examines two sample batch descriptors and a negative lineage fixture.

### T05 — Pure context, reward-mean and moment calculations 

- **Objective:** Implement independent `C1~U(0,60)`, `C2,C3~Bernoulli(.5)` sampling plus pure `mu` and beta-moment/shape functions.
- **Rationale:** All later simulation and truth checks depend on one frozen, independently testable numerical DGP.
- **SPEC requirements:** REQ-002, REQ-028. **Priority:** M.
- **Dependencies:** T03, T04. **Files/modules:** `src/adaptivehealth/simulation.py`, `tests/test_dgp.py`.
- **Inputs:** SPEC §§5,18.4; context-stage RNG; explicit actions. **Outputs:** Validated context matrix, exact conditional mean/variance/second-moment arrays.
- **Implementation boundaries:** No reward draws or action assignment yet; no Gaussian noise, truncation, rounding, empirical coefficient tuning.
- **Automated tests:** TEST-002, TEST-003, TEST-004. TEST-002/004 hand tables and boundaries; TEST-003 prespecified N=100000 independent validation-only context screening.
- **Statistical validation:** Confirm `mu` range 8–30, effect table −2/0/6/8 and positive beta shapes; investigate stochastic flags.
- **Definition of done:** Exact identities pass and all context screening outcomes are recorded.
- **Expected effort:** M (~1–2 focused sessions). **Primary risk:** Coefficient sign/binary coding error.
- **Human review:** Student verifies conditional-effect table by hand before G1.

### T06 — Known logging assignments and propensities 

- **Objective:** Implement balanced logging and the SPEC-specified unequal probability function, draw actions and store `e1` and `e_logged` from the same probabilities.
- **Rationale:** Correct inverse weighting depends on denominator for realized action, especially action 0 in unequal case.
- **SPEC requirements:** REQ-003, REQ-011, REQ-028. **Priority:** M.
- **Dependencies:** T05. **Files/modules:** `src/adaptivehealth/simulation.py`, `tests/test_policies_logging.py`.
- **Inputs:** Context arrays, action-stage streams, approved scenario IDs. **Outputs:** Binary action vector, paired probability columns and observed-action denominator.
- **Implementation boundaries:** Implement unequal probability *formula/testing* now; do NOT schedule/run optional unequal experiment.
- **Automated tests:** TEST-006, TEST-007, TEST-020. Enumerate four unequal `(C2,A)` cells and balanced cases; TEST-007 grouped N=100000 Bernoulli Z screens.
- **Statistical validation:** Check positivity and `e_logged` vs realized action per row; exact 0.8/.2/.2/.8 lookup.
- **Definition of done:** Assignment/probability identity and seeded randomization checks pass or are transparently triaged.
- **Expected effort:** M (~1–2 focused sessions). **Primary risk:** Using `e1` when A=0 or confusing C2 coding.
- **Human review:** Student signs off four-cell propensity truth table.

### T07 — Scaled-beta rewards and complete independent batches 

- **Objective:** Generate scaled-beta activity rewards and assemble one complete train or eval batch using its independent stage streams.
- **Rationale:** One correct fully typed synthetic observation is the foundation of every estimator experiment.
- **SPEC requirements:** REQ-002, REQ-007, REQ-015, REQ-027, REQ-028. **Priority:** M.
- **Dependencies:** T04, T05, T06. **Files/modules:** `src/adaptivehealth/simulation.py`, `tests/test_dgp.py`, `tests/test_independence.py`.
- **Inputs:** Validated config, `make_stream`, context/logging/moment functions and split role. **Outputs:** Independent `TrainingBatch` and `EvaluationBatch` with valid support and replayable split metadata.
- **Implementation boundaries:** No policy fitting, raw-data archive or action-dependent distribution changes; never redraw silently on failure.
- **Automated tests:** TEST-005, TEST-013, TEST-022. Validate beta support/shape, malformed inputs, role separation, N=100000 reward Z and second-moment tests.
- **Statistical validation:** Compare empirical conditional reward moments with known `mu` and variance using SPEC §18.4 screens.
- **Definition of done:** G1 evidence: TEST-002…007 hard tests pass, all seeded stochastic screens pass or have documented resolution.
- **Expected effort:** M (~1–2 focused sessions). **Primary risk:** Numerical beta edge cases, shared streams or reward scaling errors.
- **Human review:** MANDATORY G1 review: student verifies sample schema, action and conditional reward moments.

### T08 — Three immutable deterministic target policies 

- **Objective:** Implement `never`, `always`, `available=C2`, and one-hot action probabilities ordered [0,1].
- **Rationale:** Fixed targets eliminate policy-training uncertainty while still testing heterogeneous exposure under logging.
- **SPEC requirements:** REQ-001, REQ-004, REQ-035. **Priority:** M.
- **Dependencies:** T04. **Files/modules:** `src/adaptivehealth/policies.py`, `tests/test_policies_logging.py`.
- **Inputs:** Validated contexts and frozen policy registry. **Outputs:** Aligned target actions and optional one-hot `[n,2]` probabilities.
- **Implementation boundaries:** No learned, stochastic, tuned or additional policies; no evaluation-reward access.
- **Automated tests:** TEST-001, TEST-008, TEST-045. Check mixed/edge/permuted contexts, unknown IDs, exact one-hot sums and fixed order.
- **Statistical validation:** Check output depends on C2 alone for available and no other covariate for never/always.
- **Definition of done:** All three policies return precisely specified binary actions and reject others.
- **Expected effort:** S (~1 focused session). **Primary risk:** Action inversion or indexing.
- **Human review:** Student hand-checks representative contexts.

### T09 — Exact analytical population truth registry 

- **Objective:** Implement immutable `analytic_policy_value` and three-row truth table using the exact population expectation.
- **Rationale:** Bias/RMSE are meaningful only with correct population—not evaluation-sample—references.
- **SPEC requirements:** REQ-005, REQ-017. **Priority:** M.
- **Dependencies:** T05, T08. **Files/modules:** `src/adaptivehealth/simulation.py` (truth function), `tests/test_dgp.py`.
- **Inputs:** DGP coefficients/context law and policy definitions; zero simulated rewards. **Outputs:** Truths `never=16`, `always=19`, `available=19.5` and 3/3.5/.5 contrasts.
- **Implementation boundaries:** No Monte Carlo truth, evaluation-sample average, or learned-policy-specific truth.
- **Automated tests:** TEST-009, TEST-030. Independent four `(C2,C3)` cell and `C1` endpoint integration test, plus scrambled joins/conflicting truth rejection fixture.
- **Statistical validation:** Exact truth independent of sample size, scenario, split and replication; `reference_mcse=0` is reference, not estimator SE.
- **Definition of done:** G3 evidence: exact algebra and SPEC TEST-009/030 pass; student certifies policy/truth mapping.
- **Expected effort:** S (~1 focused session). **Primary risk:** Incorrect conditioning or sample-truth substitution.
- **Human review:** MANDATORY G3 review by student with independent algebra.

### T10 — Explicit full/reduced OLS designs and stable solver 

- **Objective:** Create ordered 7/5-column matrices and independent train-only unpenalized least-squares fitting with rank/condition diagnostics.
- **Rationale:** Correct model and deliberate interaction omission identify the two approved nuisance variants.
- **SPEC requirements:** REQ-006, REQ-027. **Priority:** M.
- **Dependencies:** T04, T07. **Files/modules:** `src/adaptivehealth/estimators.py`, `tests/test_ols_estimators.py`.
- **Inputs:** `TrainingBatch` from G1 and model type full/reduced. **Outputs:** Immutable coefficients, column names, rank, singular values, condition number, fit split lineage.
- **Implementation boundaries:** No explicit `(XᵀX)^{-1}`, regularization, automatic ridge fallback, standardization or evaluation fitting.
- **Automated tests:** TEST-010, TEST-011, TEST-022. TEST-010 exact designs; TEST-011 noiseless recovery and rank-deficient failure; TEST-022 malformed designs.
- **Statistical validation:** Check `rank=p`, coefficients finite, conditioning warning threshold ε^-1/2; keep warnings distinct from fatal rank failure.
- **Definition of done:** Stable solver matches fixtures and records exactly two fit types.
- **Expected effort:** M (~1–2 focused sessions). **Primary risk:** Silent rank fallback or omitted action interactions.
- **Human review:** Student reviews explicit feature-order table and rank policy.

### T11 — Counterfactual predictions and nonleakage controls 

- **Objective:** Predict `m_hat_by_action[n,2]` by rebuilding designs for A=0 and A=1; index observed and policy actions with strong provenance checks.
- **Rationale:** DR augmentation requires distinct counterfactual target and observed-action mean, never evaluation-outcome-derived nuisance.
- **SPEC requirements:** REQ-006, REQ-007, REQ-012. **Priority:** M.
- **Dependencies:** T10, T04. **Files/modules:** `src/adaptivehealth/estimators.py`, `tests/test_ols_estimators.py`, `tests/test_independence.py`.
- **Inputs:** Train-fitted full/reduced OLS, eval contexts, eval split ID. **Outputs:** Finite raw counterfactual/observed predictions, model fit lineage and out-of-range warning count.
- **Implementation boundaries:** No clipping, reward-aware predictor, stale A×C interactions or refitting at inference.
- **Automated tests:** TEST-012, TEST-013, TEST-014, TEST-021. Hand-specified A-substitution for all 3 policies; attempt cross-replication model; perturb eval rewards and verify fitted coefficients/predictions unchanged.
- **Statistical validation:** Inspect `A*C3=C2*C3` for available and count but retain predictions outside [0,60].
- **Definition of done:** All counterfactual fixtures and negative provenance cases pass; TEST-014 invariance verified.
- **Expected effort:** M (~1–2 focused sessions). **Primary risk:** Interaction columns stale after counterfactual substitution; eval leakage.
- **Human review:** MANDATORY statistical review of TEST-012/014 evidence.

### T12 — Ordinary Horvitz–Thompson IPW 

- **Objective:** Implement one policy-value IPW scalar as full-evaluation-sample mean of `I(A=π(C))*R/e_logged`.
- **Rationale:** The baseline is meaningful only if no normalization, wrong action denominator or clipping is introduced.
- **SPEC requirements:** REQ-009, REQ-011, REQ-012. **Priority:** M.
- **Dependencies:** T06, T08, T04. **Files/modules:** `src/adaptivehealth/estimators.py`, `tests/test_ols_estimators.py`.
- **Inputs:** Valid `EvaluationBatch`, matched policy actions. **Outputs:** Float64 value, optional unit-test score vector.
- **Implementation boundaries:** No Hájek/self-normalization, propensity learner, clipping, resampling on zero matches or IV-style weights.
- **Automated tests:** TEST-016, TEST-017, TEST-020, TEST-021. Tiny hand fixture incl action-0 unequal denominator; zero-match yields exact zero; invalid propensity/NaN rejected.
- **Statistical validation:** Weight zero on mismatch, 2 under balanced match, 1.25 or 5 under unequal match; divisor all n.
- **Definition of done:** All hand score and invalid-input cases pass with no estimator range cap.
- **Expected effort:** S (~1 focused session). **Primary risk:** Incorrect denominator or accidental sum-of-weights normalization.
- **Human review:** MANDATORY hand arithmetic check and signature review.

### T13 — DR score and two approved nuisance variants 

- **Objective:** Implement the single augmentation formula shared by `dr_full` and `dr_reduced`, using only pre-fitted OLS objects.
- **Rationale:** Correctly separated nuisance scores isolate finite-sample efficiency questions without changing known propensity.
- **SPEC requirements:** REQ-010, REQ-012, REQ-008. **Priority:** M.
- **Dependencies:** T11, T12. **Files/modules:** `src/adaptivehealth/estimators.py`, `tests/test_ols_estimators.py`.
- **Inputs:** Eval batch and policy actions, matched train OLS full/reduced fits, `[n,2]` predictions. **Outputs:** Two values per policy plus optional rowwise score audit.
- **Implementation boundaries:** No oracle mean, DM, propensity fitting, cross-fitting, policy learning or DR-specific clipping.
- **Automated tests:** TEST-015, TEST-018, TEST-019, TEST-021. TEST-018 worked score table with unequal propensities; TEST-019 end-to-end fitted path; rejected model IDs.
- **Statistical validation:** Check residual uses actual logged A, direct term uses target A, all scores averaged over n.
- **Definition of done:** Both approved DR paths reproduce hand scores and preserve finite values even outside [0,60].
- **Expected effort:** M (~1–2 focused sessions). **Primary risk:** Using target-action prediction inside observed residual; leaking oracle truth.
- **Human review:** MANDATORY student reproduces one DR score on paper.

### T14 — Independent formula, input and leakage audit 

- **Objective:** Execute an adversarial cross-module audit of formulas, bad-input failures, rejected APIs and provenance; archive validation evidence.
- **Rationale:** Tests inside a module can share a bug; an explicitly checked fixture prevents the first integration from laundering an error.
- **SPEC requirements:** REQ-007, REQ-008, REQ-021, REQ-027, REQ-035. **Priority:** M.
- **Dependencies:** T09, T11, T12, T13. **Files/modules:** `tests/test_ols_estimators.py`, `tests/test_independence.py`, validation fixture notes.
- **Inputs:** Completed DGP, truth, policy, OLS, IPW and DR modules. **Outputs:** Reviewed formula worksheet and passing focused test log, with unresolved failures listed.
- **Implementation boundaries:** No extra estimator, tuning or scientific redesign; only defects get corrected, with a log.
- **Automated tests:** TEST-011, TEST-014, TEST-015, TEST-019, TEST-020, TEST-022, TEST-035, TEST-045. Run TEST-010…022, especially eval-reward perturbation; test malformed policy/propensity/fit combinations.
- **Statistical validation:** Check conditional unbiasedness proof assumptions and absence of any asserted universal DR advantage.
- **Definition of done:** G2 only after all estimator hard tests pass and human calculation is signed off.
- **Expected effort:** M (~1–2 focused sessions). **Primary risk:** Two code paths sharing a conceptual error.
- **Human review:** MANDATORY G2 independent human verification of two toy IPW/DR calculations.

### T15 — One-replication scientific execution path 

- **Objective:** Build `run_replication` for exactly one `(balanced,n,b)` with one independent train/eval pair, two fits, three policies and nine estimates.
- **Rationale:** This is the vertical slice: scientifically complete before broad experimentation.
- **SPEC requirements:** REQ-014, REQ-017, REQ-019. **Priority:** M.
- **Dependencies:** T07, T09, T14. **Files/modules:** `src/adaptivehealth/experiment.py`, `tests/test_pipeline_reproducibility.py`.
- **Inputs:** Validated DGP, truth mapping, OLS and estimator functions; smoke-configured n. **Outputs:** Nine schema-ready records sharing a single evaluation split ID, with exact truth and error per record; two fit audits.
- **Implementation boundaries:** No outer B loop, plots, optional diagnostics or new estimator; reuse fit/prediction once per model.
- **Automated tests:** TEST-024, TEST-030, TEST-032. TEST-024 same eval ID, TEST-030 truth joins, TEST-032 nine unique `(policy,estimator)` cells.
- **Statistical validation:** No per-eval empirical truth or model refit on evaluation, all finite values and correct row pairing.
- **Definition of done:** Exact nine rows, one eval split, two train-only fits and valid estimate–truth alignment.
- **Expected effort:** M (~1–2 focused sessions). **Primary risk:** Accidentally generate a fresh eval sample for each method.
- **Human review:** Student reviews the nine-row example and split lineage before first CLI.

### T16 — Primary output schemas and collision-safe persistence 

- **Objective:** Implement validated CSV/JSON schemas, deterministic sorting/roundtrip, atomic file commit and immutable run manifests.
- **Rationale:** An estimate without its config, version and seed lineage is not defensible scientific evidence.
- **SPEC requirements:** REQ-018, REQ-022. **Priority:** M.
- **Dependencies:** T02, T15. **Files/modules:** `src/adaptivehealth/outputs.py`, `tests/test_pipeline_reproducibility.py`.
- **Inputs:** One-replication rows, truth rows, full resolved config and lineage identifiers. **Outputs:** `truths.csv`, `estimates.csv`, `config_resolved.json`, `run_manifest.json`, `diagnostics/fit_diagnostics.csv`, `diagnostics/validation.json` contract.
- **Implementation boundaries:** No half-written `complete_core`, no mixing experiment IDs, no rewriting an existing complete run; do not commit raw 7M observations.
- **Automated tests:** TEST-031, TEST-033. Inject duplicates, NaNs, wrong versions/columns; test float64 CSV roundtrip, sorted keys, file hash validation and overwrite rejection.
- **Statistical validation:** Confirm `true_value` fixed and no `smoke_only` run is certified `complete_core`.
- **Definition of done:** Atomic output files re-read to identical numeric values; metadata and failure statuses accurate.
- **Expected effort:** M (~1–2 focused sessions). **Primary risk:** Manifest collisions or lossy numeric serialization.
- **Human review:** Student checks sample files and manifests before any full run.

### T17 — Minimal CLI and saved one-run smoke experiment 

- **Objective:** Wire `python -m adaptivehealth.run --config ... --output-dir ... --seed ... --smoke` to execute and save one full scientific path.
- **Rationale:** Runnable one-call end-to-end proof is prerequisite to scaling.
- **SPEC requirements:** REQ-022, REQ-029. **Priority:** M.
- **Dependencies:** T15, T16. **Files/modules:** `src/adaptivehealth/run.py`, `tests/test_pipeline_reproducibility.py`, `README.md` command stub.
- **Inputs:** Valid smoke config, full vertical-slice modules and output writer. **Outputs:** Replayable smoke-only result directory with one balanced one-replication evaluation, nine rows, two fit records and manifest.
- **Implementation boundaries:** No n-grid/B=1000 designation, theoretical plots, optional scenarios, UI or claims about empirical bias from one run.
- **Automated tests:** TEST-033, TEST-047. Integration test invokes CLI in clean workdir and validates artifacts/status/counts.
- **Statistical validation:** Inspect single-run values only for finiteness, formula/truth accuracy and lineage—not required proximity of noisy estimate to truth.
- **Definition of done:** All files exist, roundtrip, status `smoke_only`, and complete pipeline can be rerun.
- **Expected effort:** M (~1–2 focused sessions). **Primary risk:** Entrypoint argument/relative path inconsistencies.
- **Human review:** Student runs actual CLI and inspects nine-row result; not a scientific conclusion.

### T18 — Single-run integration and failure-injection gate 

- **Objective:** Add a focused full-path test harness that records mandatory exact checks and fails closed on injected estimator, batch or fit errors.
- **Rationale:** Expanding an invalid single run merely multiplies the error by 1000.
- **SPEC requirements:** REQ-021, REQ-025, REQ-028. **Priority:** M.
- **Dependencies:** T17, T14. **Files/modules:** `tests/test_pipeline_reproducibility.py`, `diagnostics/validation.json` writer, defect-log template.
- **Inputs:** Saved smoke run, mandatory unit results, perturbation fixtures. **Outputs:** Integration-gate evidence: successful one-run reproduction, negative-test failure artifact and triage record.
- **Implementation boundaries:** No repetition grid or preference-based reruns; no success state with missing tests/failed replication.
- **Automated tests:** TEST-024, TEST-031, TEST-033, TEST-035, TEST-036, TEST-047. Inject zero e and rank deficiency after earlier valid steps; assert `failed` status, captured `(s,n,b)`, no complete label.
- **Statistical validation:** Validate all nine estimates use correct population truth and independent nuisance fit; no need for close-to-truth on one draw.
- **Definition of done:** G4 passes only with reproducible saved single-run, all prior hard gates and fail-closed behavior.
- **Expected effort:** M (~1–2 focused sessions). **Primary risk:** Partial file labelled complete, hidden failures.
- **Human review:** MANDATORY G4 human review; approval before implementing/running repeated simulation.

### T19 — Repeated-replication runner with fail-closed accounting 

- **Objective:** Generalize verified `run_replication` to three balanced `(n,n)` conditions and B=1000 each, streaming/releasing in-memory batches.
- **Rationale:** Exact independent replication accounting is essential to empirical sampling-distribution claims.
- **SPEC requirements:** REQ-013, REQ-015, REQ-019, REQ-025. **Priority:** M.
- **Dependencies:** T18, T03. **Files/modules:** `src/adaptivehealth/experiment.py`, `tests/test_pipeline_reproducibility.py`.
- **Inputs:** G4-approved one-run function, validated config, stable streams. **Outputs:** Complete ordered primary row collection, 2×B OLS-fit diagnostics per condition, explicit failure keys and statuses.
- **Implementation boundaries:** No new statistics or plotting; no silent skip/reseed/retry on failure; unequal run not enabled by default.
- **Automated tests:** TEST-023, TEST-025, TEST-032, TEST-036. Plan-only dry count, small smoke B fixture, injected b-specific failure, all unique IDs; anticipate 9000 rows/condition.
- **Statistical validation:** Ensure methods/policies share eval **within** replication and conditions are unpaired.
- **Definition of done:** All loop indices 1..B, cardinality and error propagation tested; no partial condition treated as complete.
- **Expected effort:** M (~1–2 focused sessions). **Primary risk:** Off-by-one B or accidental cross-size pooling.
- **Human review:** Student checks replication accounting and failure behavior.

### T20 — Repeated-simulation summary metrics and analytic joins 

- **Objective:** Implement per-condition/policy/estimator bias, `ddof=1` variance/SD, `ddof=0` RMSE and MCSE_bias; require complete unique joins.
- **Rationale:** Correct finite-sample denominators and population truths determine RQ2 scientific validity.
- **SPEC requirements:** REQ-016, REQ-017. **Priority:** M.
- **Dependencies:** T19, T09. **Files/modules:** `src/adaptivehealth/metrics.py`, `tests/test_metrics.py`.
- **Inputs:** Complete estimates table and analytically fixed three-row truth table. **Outputs:** Primary `summaries.csv`-ready rows and accurate error/rmse definitions with B count.
- **Implementation boundaries:** No extra estimator, participant SE, confidence intervals, optional bootstrap or figures yet.
- **Automated tests:** TEST-027, TEST-028, TEST-029, TEST-030. TEST-027 hand 3-row errors; TEST-028 RMSE decomposition; TEST-029 MCSE_bias=SD/sqrt(B); TEST-030 conflicting joins.
- **Statistical validation:** Check `RMSE²=bias²+(B-1)/B*variance`, exact units, required B=1000 in final mode.
- **Definition of done:** Every valid complete cell produces one finite row; incomplete cell rejected.
- **Expected effort:** M (~1–2 focused sessions). **Primary risk:** Wrong B divisor or sample-specific truth substitution.
- **Human review:** Student hand-calculates metric fixture before full core execution.

### T21 — Scientific screening and machine-readable triage system 

- **Objective:** Implement reusable seeded N=100000 DGP screens and B=1000 bias/sqrt(n) IPW SD screens; track flags, rationale and resolution.
- **Rationale:** Stochastic deviations demand MCSE-aware review, not arbitrary closeness thresholds or silent adjustments.
- **SPEC requirements:** REQ-021, REQ-028, REQ-025. **Priority:** M.
- **Dependencies:** T20, T07. **Files/modules:** `src/adaptivehealth/metrics.py`, `src/adaptivehealth/outputs.py`, `tests/test_dgp.py`, `tests/test_metrics.py`.
- **Inputs:** Frozen threshold formulas in SPEC §18.4 and validated summary records. **Outputs:** `diagnostics/validation.json` with test IDs, seeds, statuses `pass/fail/review/resolved`, and triage notes.
- **Implementation boundaries:** No data-driven threshold tuning, deleting difficult replications or declaring DR uniformly better.
- **Automated tests:** TEST-003, TEST-005, TEST-007, TEST-035, TEST-036, TEST-048. Inject known wrong mean/propensity and synthetic out-of-band summary; assert correct flag/review behavior.
- **Statistical validation:** Bias six-MCSE screen and independent-size IPW sqrt(n) SD screen are probabilistic, not hard equality tests.
- **Definition of done:** Hard errors abort; every stochastic flag either resolved with evidence or blocks `complete_core`/scientific claims.
- **Expected effort:** M (~1–2 focused sessions). **Primary risk:** False-confidence from ad hoc thresholds; anomaly suppression.
- **Human review:** Student reviews all prespecified thresholds and flags before interpreting results.

### T22 — Execute and validate complete balanced Level 1 

- **Objective:** Run **actual** 1000 replications for each balanced n=500,1000,2000; persist estimates, summaries, truths, fits and validation evidence.
- **Rationale:** Only the specified full experiment can answer RQ2; smoke results are not substitutes.
- **SPEC requirements:** REQ-013, REQ-018, REQ-019, REQ-022, REQ-025, REQ-028. **Priority:** M.
- **Dependencies:** T19, T20, T21, T16. **Files/modules:** `results/<experiment_id>/estimates.csv`, `summaries.csv`, `truths.csv`, `diagnostics/fit_diagnostics.csv`, manifests and validation.
- **Inputs:** G4-approved pipeline, full frozen final config, tested environment; measured smoke runtime and storage. **Outputs:** Exactly 3000 complete replications, 27000 estimates, 27 summary rows, 6000 full/reduced fit rows, full provenance.
- **Implementation boundaries:** No output editing, reselecting seeds, partial conditions, optional Level3 before core validation, or made-up results.
- **Automated tests:** TEST-023, TEST-031, TEST-032, TEST-033, TEST-035, TEST-036, TEST-047, TEST-048. Run full suite, verify unique keys/finite data/file hashes; compare summaries against independent recomputation of a few cells.
- **Statistical validation:** Inspect all TEST-048 flags without assuming DR wins; verify n jointly varies training/evaluation size.
- **Definition of done:** Actual outputs complete and all hard checks passed, with anomalies resolved; else mark failed and correct/rerun affected runs.
- **Expected effort:** L (execution + one focused review session; runtime measured, not promised). **Primary risk:** Full-run computational/numerical failure or delayed results.
- **Human review:** MANDATORY student audits counts, selected raw replication recomputations and anomaly log.

### T23 — Clean-run reproducibility and G5 audit 

- **Objective:** Replay selected splits and primary/summary results under documented environment; repeat clean run if practical, compare canonical numeric content.
- **Rationale:** Reproducibility is a scientific claim about re-executability, not just a seed recorded in README.
- **SPEC requirements:** REQ-015, REQ-018, REQ-022. **Priority:** M.
- **Dependencies:** T22. **Files/modules:** `tests/test_pipeline_reproducibility.py`, `results/<experiment_id>/diagnostics/validation.json`, review ledger.
- **Inputs:** T22 completed core artifact set, git/dependency/BLAS metadata. **Outputs:** Independent rebuild/replay evidence and signed G5 validation checklist.
- **Implementation boundaries:** Run-specific timestamps/experiment IDs may differ; no unsupported cross-hardware bitwise promise.
- **Automated tests:** TEST-026, TEST-031, TEST-033, TEST-047, TEST-048. Controlled replay TEST-026, primary CSV/JSON roundtrip TEST-031/033 and clean CLI TEST-047.
- **Statistical validation:** Compare canonical values with §18 tolerances, full B and MCSE screens; all material anomalies resolved.
- **Definition of done:** G5 passes only after independently replayed core and complete statistical/result accounting.
- **Expected effort:** M (~1–2 focused sessions; full clean rerun optional only if feasible). **Primary risk:** Hidden global RNG, unrecorded dependency drift.
- **Human review:** MANDATORY G5: student runs command, inspects checksum/numeric-diff report and signs off.

### T24 — Auditable core scientific table and two figures 

- **Objective:** Create core summary presentation table and exactly `rmse_by_n.png`, `bias_with_mcse.png` from validated `summaries.csv`.
- **Rationale:** Graphics must reflect approved values/units/MCSE rather than substitute visual impression for a numerical audit.
- **SPEC requirements:** REQ-020, REQ-029. **Priority:** M.
- **Dependencies:** T23. **Files/modules:** `src/adaptivehealth/outputs.py` (plot helper), `results/<id>/figures/*.png`, `summaries.csv`.
- **Inputs:** G5-approved 27-row balanced summary and true-value labels. **Outputs:** Human-readable 27-cell summary and two source-linked figures with matching raw table values.
- **Implementation boundaries:** No logging comparison when Level3 absent; no fabricated trends, clinical efficacy figure or confidence-interval labels.
- **Automated tests:** TEST-034. TEST-034 fixture verifies displayed group mapping, axes, zero line, bias ±MCSE and core-only absence of third figure.
- **Statistical validation:** All plotted points agree numerically with summary; RMSE metric primary and bias units minutes.
- **Definition of done:** Figure/table regeneration yields stable auditable labeling and G6 evidence.
- **Expected effort:** M (~1–2 focused sessions). **Primary risk:** Swapped series, mislabeled bias MCSE as participant CI.
- **Human review:** Student inspects plots against at least three table cells and reviews all caption wording.

### T25 — Reproducibility README, scope limits and AI-use provenance 

- **Objective:** Document full install/run/replay steps, synthetic assumptions, exact outputs, result interpretation boundaries, bug handling and AI-assistance log.
- **Rationale:** Working code repository must let a reviewer reproduce and correctly delimit its conclusions.
- **SPEC requirements:** REQ-023, REQ-024, REQ-035. **Priority:** M.
- **Dependencies:** T17, T23. **Files/modules:** `README.md`, `AI_USE_LOG.md` (internal contribution ledger), `requirements.lock`, source revision record.
- **Inputs:** Validated core outputs, tested commands and actual package versions; course guide and instructor feedback. **Outputs:** Accurate user-facing technical README, citation inventory and student verification checklist.
- **Implementation boundaries:** No student report paragraphs or ready-made conclusions; historical title not evidence of learned policy implementation.
- **Automated tests:** TEST-037, TEST-038, TEST-039, TEST-045. TEST-037 command/readme checklist, TEST-038 signed AI use and authorship checklist, TEST-039/045 scope checks.
- **Statistical validation:** Explicitly state synthetic independent decisions, no RQ1, known logging, joint n scaling, no clinical extrapolation or guaranteed DR superiority.
- **Definition of done:** Reviewed docs reproduce real setup and avoid unsupported scientific or course claims.
- **Expected effort:** M (~1–2 focused sessions). **Primary risk:** Misleading historical title, missing attribution or stale commands.
- **Human review:** MANDATORY student authors/approves disclosure and verifies READMEs claims.

### T26 — Presentation-support materials and scientific rehearsal 

- **Objective:** Prepare slide outline, verified plots/table exports, method/equation checks and rehearsal questions for likely Dec 9 presentation.
- **Rationale:** Presentation precedes final deadline and must be grounded in validated rather than hypothetical results.
- **SPEC requirements:** REQ-023, REQ-024, REQ-036. **Priority:** M.
- **Dependencies:** T24, T25. **Files/modules:** `presentation/outline.md` (bullet-point planning only), `presentation/figures/` or link manifest, student-managed slides.
- **Inputs:** G6 figures/table, validation log, current class-homepage instructions verified by student. **Outputs:** Student-built presentation with actual counts, formulas, findings, uncertainty, caveats and citation disclosure.
- **Implementation boundaries:** AI may assist slides per instructor, but not fabricate findings or write report prose; date remains provisional until verified.
- **Automated tests:** TEST-038, TEST-039, TEST-049. TEST-049 administrative check; verify every numerical slide point against CSV, labels and equations against SPEC.
- **Statistical validation:** Can explain why DR-reduced can remain unbiased, why RMSE vs n cannot isolate training effect and why data are synthetic.
- **Definition of done:** Presentation materials reviewed, rehearsed and ready for confirmed schedule.
- **Expected effort:** M (several brief student sessions; protect calendar time). **Primary risk:** Presentation time/format surprise or weak conceptual defense.
- **Human review:** HUMAN-OWNED: student verifies homepage, chooses claims, rehearses and presents.

### T27 — Student-authored report preparation and claim verification 

- **Objective:** Assemble a report evidence/outline checklist; student independently drafts all prose and verifies own interpretation against validated results.
- **Rationale:** Course term-project rules prohibit AI-written submitted sentences, while requiring genuine scientific interpretation.
- **SPEC requirements:** REQ-024, REQ-036, REQ-023. **Priority:** M.
- **Dependencies:** T24, T25. **Files/modules:** `report/outline_checklist.md` (topics, equations, source paths; **no report paragraphs**), student-authored report file outside Claude tasks.
- **Inputs:** Actual core results, SPEC, limitations and course submission instructions. **Outputs:** Student-owned original report text and references plus verified statement of AI assistance.
- **Implementation boundaries:** Claude Code must never author final-report sentences/paragraphs, substantive interpretations or conclusions for submission.
- **Automated tests:** TEST-038, TEST-039, TEST-049. TEST-038 authorship verification, TEST-039 claims checklist, TEST-049 report-format/citation/admin evidence.
- **Statistical validation:** Check all numbers against results, avoid universal efficiency/real-world or joint-n attribution overclaims.
- **Definition of done:** Student signs report authorship and factual verification; outline itself does not count as report completion.
- **Expected effort:** L (reserved student writing/revision blocks; not automated). **Primary risk:** Insufficient independent writing time or unsupported conclusions.
- **Human review:** HUMAN-OWNED: independently write, revise, cite, and approve report.

### T28 — Final package, integrity, course-submission verification 

- **Objective:** Perform final read-only integrity/clean-install/manifest/test audit and personally verify actual submission requirements and uploads.
- **Rationale:** End-to-end scientific readiness differs from administrative submission readiness.
- **SPEC requirements:** REQ-021, REQ-022, REQ-024, REQ-036. **Priority:** M.
- **Dependencies:** T23, T24, T25, T26, T27. **Files/modules:** `DELIVERY_CHECKLIST.md`, final repository version/tag, validated results manifest, student-owned course submission.
- **Inputs:** G5/G6 evidence, presentation and independently authored report, authoritative current Canvas/course homepage. **Outputs:** Signed G7 record: tested code, correct repo/results, AI attribution, presentation/report completion and submission receipt.
- **Implementation boundaries:** No silent post-freeze scientific changes or claiming submission complete before an actual receipt.
- **Automated tests:** TEST-035, TEST-037, TEST-038, TEST-039, TEST-049. Rerun checks, verify file existence/hashes/test logs, check final due Dec 15 11:59 PM ET; TEST-049 manual confirmation.
- **Statistical validation:** No unresolved mandatory gate or interpretive anomaly, optional features labelled absent if not executed.
- **Definition of done:** G7 passes only after student has checked required uploads/receipts; code alone cannot pass course-deliverable gate.
- **Expected effort:** M (at least one final student review block). **Primary risk:** Last-minute broken paths/missing report or incorrect submission method.
- **Human review:** HUMAN-OWNED: course-site verification, final upload, receipts and sign-off.

### T29 — Optional exact theoretical IPW SD diagnostic (conditional)

- **Objective:** Compute four-cell polynomial IPW second-moment variance/SD, compare with independent quadrature and empirical SD by condition.
- **Rationale:** Theory offers an independent variance cross-check without changing primary estimators.
- **SPEC requirements:** REQ-031. **Priority:** C-L2.
- **Dependencies:** T23. **Files/modules:** `src/adaptivehealth/metrics.py`, `diagnostics/theory_ipw.csv`, `tests/test_metrics.py`.
- **Inputs:** Frozen DGP, logging formula, truth and full balanced estimates. **Outputs:** Finite theoretical variance/SD and screening status for each 3 policies × 3 sizes; optional unequal rows only if executed.
- **Implementation boundaries:** No DR theory, numerical truth replacement or extra estimator.
- **Automated tests:** TEST-041. TEST-041 four-cell polynomial vs direct integration; independent fixed-fixture variance calculation.
- **Statistical validation:** Correct 1/e weighting by policy/context, 1/n factor, deviation interpreted with across-B sampling uncertainty.
- **Definition of done:** If enabled, all theory cells and diagnostics validate; otherwise no `theory_ipw.csv` claim.
- **Expected effort:** S–M (~1 focused session). **Primary risk:** Algebraic second moment or denominator error.
- **Human review:** Student reviews one analytic moment expansion and signs optional evidence.

### T30 — Optional paired whole-replication RMSE bootstrap (conditional)

- **Objective:** Compute RMSE MCSE with exactly 1000 whole-vector bootstrap resamples using reserved namespace 200.
- **Rationale:** RMSE is nonlinear; paired resampling preserves covariance across methods and policies.
- **SPEC requirements:** REQ-032. **Priority:** C-L2.
- **Dependencies:** T23. **Files/modules:** `src/adaptivehealth/metrics.py`, `tests/test_metrics.py`, optional `mcse_rmse` and bootstrap metadata.
- **Inputs:** Complete B=1000 per condition table; independent recorded bootstrap stream keys. **Outputs:** Optional `mcse_rmse` entries with method and 1000 resample provenance.
- **Implementation boundaries:** No observation-level bootstrap, independent resampling by estimator, CI coverage or p-values.
- **Automated tests:** TEST-042. TEST-042 uses complete-row vector fixture, deterministic resample index replay; delta comparison only when well behaved.
- **Statistical validation:** Ensure B replication vectors are resampling unit and draws do not alter DGP streams.
- **Definition of done:** All enabled cells have valid MCSE and correct shared bootstrap indices; otherwise omit nullable column/artifacts per schema.
- **Expected effort:** M (~1–2 focused sessions). **Primary risk:** Loss of pairing and excessive runtime.
- **Human review:** Student checks sampled-index example and output method label.

### T31 — Optional observed/target-action nuisance mean MSE (conditional)

- **Objective:** Compute held-out squared prediction error against **true conditional mu** for observed actions and each policy, for both OLS fits.
- **Rationale:** This diagnoses nuisance approximation without confusing it with observed-noise MSE or policy-value RMSE.
- **SPEC requirements:** REQ-033. **Priority:** C-L2.
- **Dependencies:** T23, T11. **Files/modules:** `src/adaptivehealth/metrics.py`, `diagnostics/nuisance_mse.csv`, `tests/test_metrics.py`.
- **Inputs:** Existing fit/prediction path and full replayable eval-context lineage. **Outputs:** Eight secondary MSE records per enabled replication (two models × four targets).
- **Implementation boundaries:** Oracle mu used only after fitting for diagnosis, never inside DR score; no new model.
- **Automated tests:** TEST-043. TEST-043 hand-scored target/observed MSE and eval-reward perturbation invariance.
- **Statistical validation:** Validate counterfactual target indexing and finite squared error in minutes².
- **Definition of done:** If enabled, complete unique diagnostic records and no primary-row modifications.
- **Expected effort:** M (~1–2 focused sessions). **Primary risk:** Accidentally evaluate against realized reward or leak true mu into fit.
- **Human review:** Student reviews comparison target and at least one manually scored row.

### T32 — Optional paired estimator-error comparisons (conditional)

- **Objective:** Summarize within-replication squared-error differences for fixed approved estimator pairs.
- **Rationale:** Paired evaluation samples induce covariance, so valid comparisons must use the joint replication vector.
- **SPEC requirements:** REQ-034. **Priority:** C-L2.
- **Dependencies:** T23, T20. **Files/modules:** `src/adaptivehealth/metrics.py`, `diagnostics/paired_estimator_comparisons.csv`, `tests/test_metrics.py`.
- **Inputs:** Complete replication-level error vectors for each `(scenario,n,policy)`. **Outputs:** Secondary paired-difference table with signed orientation, B and MCSE method.
- **Implementation boundaries:** No independent-estimator bootstrap or claim of statistically significant DR superiority by default.
- **Automated tests:** TEST-044. TEST-044 fixed vector subtraction and pairing test, sign/orientation and key uniqueness.
- **Statistical validation:** Paired—not unpaired—error contrasts within replications; no comparison of unrelated sample-size conditions.
- **Definition of done:** Paired comparison calculations and metadata pass, or file is omitted and disabled in manifest.
- **Expected effort:** S (~1 focused session). **Primary risk:** Sign reversal or treating paired samples as independent.
- **Human review:** Student signs off explicit left-minus-right convention.

### T33 — Optional three paired policy contrasts (conditional)

- **Objective:** Compute all within-replication estimated differences `(always,never)`, `(available,never)`, `(available,always)` and their error summaries.
- **Rationale:** The policy-value differences are descriptive secondary accuracy checks, not policy optimization.
- **SPEC requirements:** REQ-034. **Priority:** C-L2.
- **Dependencies:** T23, T20, T09. **Files/modules:** `src/adaptivehealth/metrics.py`, `diagnostics/policy_contrasts.csv`, `policy_contrast_summaries.csv`.
- **Inputs:** Per-replication nine primary estimates, exact truths and B=1000. **Outputs:** Three fixed contrast directions per estimator per replication and separate bias/SD/RMSE/MCSE summaries.
- **Implementation boundaries:** No policy ranking/selection criterion or new target policy.
- **Automated tests:** TEST-044. TEST-044 exact differences and 3/3.5/.5 truth orientations; full key/cardinality tests.
- **Statistical validation:** Keep each within-replication covariance and measure against exact contrast truth.
- **Definition of done:** Optional outputs complete and verified or explicitly marked not executed.
- **Expected effort:** S–M (~1 focused session). **Primary risk:** Swapped contrast orientation and correlation loss.
- **Human review:** Student checks one full replication of three contrasts.

### T34 — Optional complete unequal-logging replication extension (conditional)

- **Objective:** Execute prespecified 0.2/0.8 by availability at n=500/1000/2000, B=1000, with all Level 1 safeguards applied; retain balanced results.
- **Rationale:** Extension probes overlap-sensitive accuracy but must not delay or rewrite the validated balanced experiment.
- **SPEC requirements:** REQ-030. **Priority:** C-L3.
- **Dependencies:** T23, T19, T21, T06. **Files/modules:** `results/<new_experiment_id>/estimates.csv`, `summaries.csv`, manifests, fit/validation records.
- **Inputs:** G5-pass balanced core and already unit-verified unequal logging function. **Outputs:** Combined complete two-scenario run: 6000 replications, 54000 primary rows, 54 summary rows, 12000 fits.
- **Implementation boundaries:** Never replace balanced with unequal, reuse its eval rows across conditions, or silently modify design/B/estimators.
- **Automated tests:** TEST-040. TEST-040 alongside TEST-006/007 and all core regression/seed/summary/count/sanity checks, now for both scenarios.
- **Statistical validation:** Known e_logged by actual A, policy-specific overlap patterns; across scenarios unpaired by design.
- **Definition of done:** Optional Level3 tagged complete only if every unequal condition passes its G5-extension checks; otherwise label core-only.
- **Expected effort:** L (runtime + validation; optional only after feasibility check). **Primary risk:** Insufficient time/compute, unequal-weight error inflation, incomplete two-scenario archive.
- **Human review:** Student makes explicit pre-execution feasibility decision and reviews extension failure/precision record.

### T35 — Optional logging-comparison figure from complete extension (conditional)

- **Objective:** Render `logging_comparison.png` from the completed 54-row two-scenario summary with policy-specific logging notes.
- **Rationale:** Only a complete validated extension justifies a comparison figure.
- **SPEC requirements:** REQ-030, REQ-020. **Priority:** C-L3.
- **Dependencies:** T34, T24. **Files/modules:** `src/adaptivehealth/outputs.py`, `results/<id>/figures/logging_comparison.png`.
- **Inputs:** G5-extension approved complete 54-row summary, correct scenario labels. **Outputs:** Figure with auditably exact balanced-vs-unequal RMSE grouping by policy/estimator.
- **Implementation boundaries:** Never generate in core-only mode or compare scenarios as paired.
- **Automated tests:** TEST-034, TEST-040. TEST-034 data-point lookup/labels; TEST-040 complete extension condition count.
- **Statistical validation:** Interpret higher/lower importance-weight support by **policy**, not as a universal logging effect.
- **Definition of done:** Optional figure exists only with completed two-scenario results and labels accurately match.
- **Expected effort:** S (~1 focused session). **Primary risk:** Figure implies unavailable experiment or false pairing.
- **Human review:** Student independently checks several points and chooses whether to discuss in presentation.

## 7. Dependency graph and permitted parallel execution

Every task has an explicit task-level prerequisite in §5, with T01 as the sole entry. **Gate entry approvals are additional hard dependencies** even when task implementations can be prepared in parallel. In particular, no T15 execution without G1/G2/G3, no T19 or full-run work before G4, and no figures/interpretation from repeated results before G5.

```mermaid
flowchart LR
  T01["T01 Initialize minimal repository and…"]
  T02["T02 Frozen configuration and smoke/fi…"]
  T03["T03 Deterministic independent RNG str…"]
  T04["T04 Typed observation batches and pro…"]
  T05["T05 Pure context, reward-mean and mom…"]
  T06["T06 Known logging assignments and pro…"]
  T07["T07 Scaled-beta rewards and complete …"]
  T08["T08 Three immutable deterministic tar…"]
  T09["T09 Exact analytical population truth…"]
  T10["T10 Explicit full/reduced OLS designs…"]
  T11["T11 Counterfactual predictions and no…"]
  T12["T12 Ordinary Horvitz–Thompson IPW"]
  T13["T13 DR score and two approved nuisanc…"]
  T14["T14 Independent formula, input and le…"]
  T15["T15 One-replication scientific execut…"]
  T16["T16 Primary output schemas and collis…"]
  T17["T17 Minimal CLI and saved one-run smo…"]
  T18["T18 Single-run integration and failur…"]
  T19["T19 Repeated-replication runner with …"]
  T20["T20 Repeated-simulation summary metri…"]
  T21["T21 Scientific screening and machine-…"]
  T22["T22 Execute and validate complete bal…"]
  T23["T23 Clean-run reproducibility and G5 …"]
  T24["T24 Auditable core scientific table a…"]
  T25["T25 Reproducibility README, scope lim…"]
  T26["T26 Presentation-support materials an…"]
  T27["T27 Student-authored report preparati…"]
  T28["T28 Final package, integrity, course-…"]
  T29["T29 Optional exact theoretical IPW SD…"]
  T30["T30 Optional paired whole-replication…"]
  T31["T31 Optional observed/target-action n…"]
  T32["T32 Optional paired estimator-error c…"]
  T33["T33 Optional three paired policy cont…"]
  T34["T34 Optional complete unequal-logging…"]
  T35["T35 Optional logging-comparison figur…"]
  T01 --> T02
  T02 --> T03
  T02 --> T04
  T03 --> T04
  T03 --> T05
  T04 --> T05
  T05 --> T06
  T04 --> T07
  T05 --> T07
  T06 --> T07
  T04 --> T08
  T05 --> T09
  T08 --> T09
  T04 --> T10
  T07 --> T10
  T10 --> T11
  T04 --> T11
  T06 --> T12
  T08 --> T12
  T04 --> T12
  T11 --> T13
  T12 --> T13
  T09 --> T14
  T11 --> T14
  T12 --> T14
  T13 --> T14
  T07 --> T15
  T09 --> T15
  T14 --> T15
  T02 --> T16
  T15 --> T16
  T15 --> T17
  T16 --> T17
  T17 --> T18
  T14 --> T18
  T18 --> T19
  T03 --> T19
  T19 --> T20
  T09 --> T20
  T20 --> T21
  T07 --> T21
  T19 --> T22
  T20 --> T22
  T21 --> T22
  T16 --> T22
  T22 --> T23
  T23 --> T24
  T17 --> T25
  T23 --> T25
  T24 --> T26
  T25 --> T26
  T24 --> T27
  T25 --> T27
  T23 --> T28
  T24 --> T28
  T25 --> T28
  T26 --> T28
  T27 --> T28
  T23 --> T29
  T23 --> T30
  T23 --> T31
  T11 --> T31
  T23 --> T32
  T20 --> T32
  T23 --> T33
  T20 --> T33
  T09 --> T33
  T23 --> T34
  T19 --> T34
  T21 --> T34
  T06 --> T34
  T34 --> T35
  T24 --> T35
  G1{{"G1 DGP"}}
  G3{{"G3 truth"}}
  G2{{"G2 estimators"}}
  G4{{"G4 one run"}}
  G5{{"G5 repeated core"}}
  G6{{"G6 results"}}
  G7{{"G7 delivery"}}
  T07 --> G1 --> T15
  T09 --> G3 --> T15
  T14 --> G2 --> T15
  T18 --> G4 --> T19
  T23 --> G5 --> T24
  T25 --> G6 --> T26
  T24 --> G6 --> T26
  T28 --> G7
```

**Parallelism that preserves independence:** T08 policy code can proceed in parallel with T05–T07 once T04 exists; T09 exact truth can proceed alongside T10 OLS once its prerequisites hold; T12 IPW can proceed alongside T10–T11 OLS after T06/T08; independent regression/IPW reviewers can prepare worked examples while tests are built. Once G4 passes, T20 summary-metric fixtures may be developed alongside T19’s loop work only after its *API is stable*; T21 screening can then be prepared. After G5, T24 figures and T25 documentation can be done in parallel; T29–T33 Level 2 choices and T34 Level 3 are optional independently scheduled. T35 depends on a fully validated T34. **Do not parallelize:** DGP acceptance before its downstream use; true-value and estimator correctness before integration; multiple writers into one experiment output directory; Level 3 launch before G5; any presentation claim before its underlying validated numeric table.

**Task transaction rule for Phase 5:** for each TID, inspect only relevant SPEC sections and repository files; make a minimal diff; run focused indicated TEST IDs and regression suite where impacted; attach commands, observed pass/fail, files and IDs to a task ledger; request indicated human sign-off; then advance. Failures are blocking unless SPEC explicitly defines a stochastic-review resolution. Tasks T26–T28 are human-owned and are not requests for Claude Code to write student submissions.

## 8. Scientific validation gates

### Gate G1 — DGP validity

- **Entry conditions:** After T03–T07; frozen config and seed lineage available.
- **Required tests:** TEST-002/003/004/005/006/007, TEST-013/022 for batch roles and shapes.
- **Evidence to inspect:** Exact coefficients/effect/shape identities; 0<R<60; propensity cell table; N=100000 seeded context/reward/assignment Z screens; split IDs and RNG key log.
- **Pass/fail criteria:** All deterministic checks pass; stochastic six-SE screens pass **or** receive signed documented resolution; no missing/nonfinite rewards, invalid e or cross-role collision.
- **Work blocked on failure:** Stop OLS data trust, T10, T15 and any full simulation.
- **Recovery:** Fix context/action/moment/beta/stream bug, add regression test, rerun G1 from original seeds; unresolved stochastic anomaly gets review, not seed shopping.

### Gate G3 — Ground-truth correctness

- **Entry conditions:** T05 and T08 complete, T09 implemented; no evaluation records needed.
- **Required tests:** TEST-008/009, and analytical-truth join portion of TEST-030.
- **Evidence to inspect:** Independent four-cell × affine C1 integration worksheet; truths.csv prototype 16/19/19.5; contrast 3/3.5/.5; invariant across scenario,n,b.
- **Pass/fail criteria:** Exact formulas agree to SPEC floating tolerance; source is population law, not sampled contexts.
- **Work blocked on failure:** Stop any estimator **error/bias/RMSE** computation, T15 integration and truth-linked result output.
- **Recovery:** Correct policy action or analytical algebra; rerun every affected truth join and downstream estimate/summaries if previously generated.

### Gate G2 — Estimator correctness and leakage

- **Entry conditions:** G1/G3 evidence accessible; T10–T14 complete.
- **Required tests:** TEST-010–022, including TEST-014 eval-reward perturbation and TEST-015 exclusions.
- **Evidence to inspect:** Hand-scored IPW/DR toys with unequal e; 7/5-column X fixtures; rank/condition diagnostics; train/eval provenance; no-clipping case.
- **Pass/fail criteria:** All deterministic and typed-error fixtures pass; two signed hand calculations; no eval-outcome influence on fit, no forbidden estimator/model.
- **Work blocked on failure:** Stop T15–T22 and all scientific estimator interpretations.
- **Recovery:** Correct formula/index/provenance; rerun G2 and any affected experiment records; do not add an oracle/DM estimator to compensate.

### Gate G4 — Single-run integration

- **Entry conditions:** G1/G2/G3 pass, T15–T18 complete.
- **Required tests:** TEST-024/030/031/033/035/036/047 plus G1–G3 regression suites.
- **Evidence to inspect:** One actual balanced saved smoke with nine unique estimates, two train fits, one eval split, config/seed/manifests, and injected-failure artifact.
- **Pass/fail criteria:** CLI executes cleanly, outputs replay and roundtrip, no lineage/schema/finite failures; `smoke_only` never tagged complete.
- **Work blocked on failure:** Stop T19–T23 and any B=1000 runs.
- **Recovery:** Correct minimum path, rerun one-slice/negative test, reconfirm G4 with student before scale.

### Gate G5 — Repeated-simulation validity

- **Entry conditions:** G4 passed; T19–T23 and actual full balanced Level 1 run completed.
- **Required tests:** TEST-023/025–033/035/036/047/048 and full hard-test suite.
- **Evidence to inspect:** 27,000 estimates/27 summaries/6000 fit rows; 3000 replicate keys; B=1000 per cell; MCSE-aware bias and sqrt(n) IPW SD screening; replay diff/manifest hashes.
- **Pass/fail criteria:** All hard/count/roundtrip checks pass; every material stochastic flag resolved with record; repeated values reproduced within controlled numerical tolerance.
- **Work blocked on failure:** Stop T24 core figures, scientific interpretation/presentation claims and G6.
- **Recovery:** Fail run, preserve diagnostics, fix verified defect, version/re-execute affected conditions, regenerate aggregate statistics; do not omit outliers.

### Gate G6 — Scientific results readiness

- **Entry conditions:** G5 passed; T24 core numeric products and T25 documented limitation/attribution checks complete.
- **Required tests:** TEST-034/037/039/045; reconciled G5 validation.json; optional TEST-040–044 for any feature claimed.
- **Evidence to inspect:** Exactly 27 core summary cells and two figures with data/units/MCSE labels checked against CSV; README notes joint n scaling, simulation limits and no guaranteed DR dominance.
- **Pass/fail criteria:** No figure/table mismatch or unsupported claim; conditional Level 3 plot only if full 54-row extension passed; all reported conditional outputs tested.
- **Work blocked on failure:** Stop final presentation claims and report interpretation about affected findings.
- **Recovery:** Regenerate chart/table from validated data, correct labels, remove unsupported optional feature/claim; re-review after any numeric rerun.

### Gate G7 — Deliverable readiness

- **Entry conditions:** G5/G6 passed; T26–T28 complete and student has verified course instructions.
- **Required tests:** TEST-037/038/039/049 and final read-only environment/file hashes and submission checklist.
- **Evidence to inspect:** Working code repo and reproducible run, course-homepage verification for Dec 9 (or corrected date), student-authored presentation/report, citations, actual upload/receipt.
- **Pass/fail criteria:** Student verifies every required deliverable, authorship and source of figures/claims; authoritative submission confirmation recorded before Dec 15 11:59 PM ET.
- **Work blocked on failure:** Stop assertion of project completion/submission; correct administrative deficiency before deadline.
- **Recovery:** Prioritize missing required human work or upload, avoid optional programming and re-run final checksum/receipt checks.

**Ordering note:** numerical truth G3 may finish before estimator correctness G2; the numbered labels preserve the requested categories. G1, G2 and G3 are all mandatory for G4; G5 is mandatory for reporting empirical bias/RMSE. For enabled optional Level 3, a separate G5-extension pass is required for the unequal scenario, **not** a reinterpretation of a core-only G5.

## 9. Requirements-to-tasks traceability matrix

Every `REQ-001…REQ-036` is an **actual** SPEC §3 requirement. Test IDs are actual §19 `TEST-001…TEST-049`; this table expands the actual per-test requirement mappings, rather than assigning new test identifiers. **Status** means planned rather than implemented/verified; `C` is conditional when the relevant optional level is enabled.

| SPEC requirement (priority) | Implementation task(s) | Actual SPEC tests | Validation gate | Status |
|---|---|---|---|---|
| `REQ-001` (M) — RQ2 only; no learned-policy training | T02, T08 | TEST-001 | G2/G7 | Planned—not executed |
| `REQ-002` (M) — Exact independent context and beta-reward DGP | T05, T07 | TEST-002, TEST-003, TEST-004, TEST-005 | G1 | Planned—not executed |
| `REQ-003` (M) — Balanced known 0.5/0.5 logging, recorded consistently | T06 | TEST-006, TEST-007 | G1 | Planned—not executed |
| `REQ-004` (M) — Exactly three fixed deterministic target policies | T08 | TEST-008 | G3 | Planned—not executed |
| `REQ-005` (M) — Population analytical truths 16,19,19.5 | T09 | TEST-009 | G3 | Planned—not executed |
| `REQ-006` (M) — Two separately refitted OLS nuisance models with ordered design matrices | T10, T11 | TEST-010, TEST-011, TEST-012 | G2 | Planned—not executed |
| `REQ-007` (M) — Independent nuisance training and held-out evaluation | T04, T07, T11, T14 | TEST-013, TEST-014 | G2/G4 | Planned—not executed |
| `REQ-008` (M) — Known propensities; only three primary estimators; no propensity fitting or DM | T02, T13, T14 | TEST-001, TEST-015 | G2 | Planned—not executed |
| `REQ-009` (M) — Ordinary non-normalized Horvitz–Thompson IPW | T12 | TEST-016, TEST-017 | G2 | Planned—not executed |
| `REQ-010` (M) — DR-full and DR-reduced use exact augmentation formula | T13 | TEST-018, TEST-019 | G2 | Planned—not executed |
| `REQ-011` (M) — Positivity and correct observed-action probability lookup | T04, T06, T12 | TEST-006, TEST-020 | G1/G2 | Planned—not executed |
| `REQ-012` (M) — No clipping or forced range for nuisance predictions/estimates | T11, T12, T13 | TEST-021 | G2 | Planned—not executed |
| `REQ-013` (M) — Core `n_train=n_eval` in {500,1000,2000}, B=1000 per size | T02, T19, T22 | TEST-023, TEST-032 | G5 | Planned—not executed |
| `REQ-014` (M) — Same evaluation rows shared across all methods/policies within replication | T15 | TEST-024 | G4 | Planned—not executed |
| `REQ-015` (M) — Independent seed streams across conditions/replications/splits; replayable | T03, T07, T19, T23 | TEST-025, TEST-026 | G4/G5 | Planned—not executed |
| `REQ-016` (M) — Per-cell bias, empirical SD/variance, RMSE and MCSE of bias | T20 | TEST-027, TEST-028, TEST-029 | G5 | Planned—not executed |
| `REQ-017` (M) — Every estimate joins to exact policy-specific population truth | T09, T15, T20 | TEST-030 | G3/G5 | Planned—not executed |
| `REQ-018` (M) — Typed validated results, primary summaries and experiment metadata | T16, T22, T23 | TEST-031, TEST-033 | G4/G5 | Planned—not executed |
| `REQ-019` (M) — Exactly 9 primary estimates/replication; no duplicate or omitted rows | T15, T19, T22 | TEST-032 | G5 | Planned—not executed |
| `REQ-020` (M) — Main summary table and core RMSE + bias-with-MCSE figures | T24, T35 | TEST-034 | G6 | Planned—not executed |
| `REQ-021` (M) — Deterministic and statistically justified scientific checks with triage | T14, T18, T21, T28 | TEST-035, TEST-036, TEST-048 | G1–G6 | Planned—not executed |
| `REQ-022` (M) — Working modular script/CLI, deterministic writes, output isolation | T01, T16, T17, T22, T23, T28 | TEST-033, TEST-047 | G4/G5/G7 | Planned—not executed |
| `REQ-023` (M) — No real-world/longitudinal efficacy assertions; preserve caveats | T25, T26, T27 | TEST-039 | G6 | Planned—not executed |
| `REQ-024` (M) — Reasonably documented code and AI-use attribution; student owns conclusions/report | T01, T25, T26, T27, T28 | TEST-037, TEST-038 | G7 | Planned—not executed |
| `REQ-025` (M) — Freeze design; log confirmed defects; never silently discard runs | T18, T19, T21, T22 | TEST-036 | G4/G5 | Planned—not executed |
| `REQ-026` (M) — Central typed configuration, scientific constants locked in final mode | T02 | TEST-046 | G1/G4 | Planned—not executed |
| `REQ-027` (M) — Validate all shapes, finiteness, rank and numeric failure conditions | T04, T07, T10, T14 | TEST-011, TEST-022 | G2 | Planned—not executed |
| `REQ-028` (M) — Scientific RNG/statistical sanity checks, not per-dataset closeness | T03, T05, T06, T07, T18, T21, T22 | TEST-003, TEST-005, TEST-007, TEST-048 | G1/G5 | Planned—not executed |
| `REQ-029` (M) — Separate Level 1 from deferrable Level 2 and Level 3 | T02, T17, T24 | TEST-001, TEST-034, TEST-047 | G4/G6 | Planned—not executed |
| `REQ-030` (C) — **Level 3:** unequal logging 0.2/0.8 by availability | T34, T35 | TEST-040 | G5 extension | Conditional—not enabled |
| `REQ-031` (C) — **Level 2:** theoretical IPW variance/SD check | T29 | TEST-041 | G5 extension | Conditional—not enabled |
| `REQ-032` (C) — **Level 2:** 1000 paired replication bootstrap draws for RMSE MCSE | T30 | TEST-042 | G5 extension | Conditional—not enabled |
| `REQ-033` (C) — **Level 2:** observed-action and target-policy nuisance MSE | T31 | TEST-043 | G5 extension | Conditional—not enabled |
| `REQ-034` (C) — **Level 2:** paired error comparisons and three policy contrasts | T32, T33 | TEST-044 | G5 extension | Conditional—not enabled |
| `REQ-035` (M) — Never implement excluded algorithm families or UI | T01, T02, T08, T14, T25 | TEST-045 | G2/G7 | Planned—not executed |
| `REQ-036` (M) — Presentation, implementation, student-written report and verified logistics | T26, T27, T28 | TEST-049 | G7 | Planned—not executed |

**Traceability audit result:** 36/36 SPEC requirements assigned to ≥1 task, including all 31 mandatory (`M`) and 5 conditional (`C`) requirements; all **49/49** actual SPEC test IDs assigned to ≥1 task, with no newly invented REQ or TEST IDs. The design-exclusion and course-deliverable checks are included; TEST-038 and TEST-049 remain **human sign-off**, not automatically passable pytest tests. This audit asserts a planning mapping only, **not execution success**.

## 10. Test and verification strategy

| Layer | Tests / required evidence | Blocking rule |
|---|---|---|
| Mathematical deterministic | TEST-002/004/006/008/009/010/012/016/017/018/020/021/027/028/029/030; exact truth, beta moments, policy actions and score toys | Exact identities and typed validation are hard gates |
| Numerical regression | TEST-011/019/022; 7/5 ordered columns, stable `lstsq`, `rank=p`, condition warnings, counterfactual recomputation | Rank/shape/nonfinite failures block; warning reviewed without automatic fallback |
| Distributional | TEST-003/005/007 with independently seeded N=100000, preset means/variances/assignment Z screens | Out-of-band stochastic screen requires documented human triage; never seed-select |
| Leakage and seeds | TEST-013/014/024/025/026, cross-replication model mismatch, eval reward perturbation, stable `streams_v1` | Any verified leakage/collision blocks all estimates |
| Repeated-simulation arithmetic | TEST-023/027–032/048; 3000 paired train/eval replications, exact 9 rows/rep, 27k/27 cells/6000 fits | Missing/duplicate/nonfinite rows or unresolved material stochastic anomaly blocks G5 |
| I/O and CLI | TEST-031/033/034/035/036/046/047; checksum, schema roundtrip, smoke/final status, atomic failures | Partial results cannot be tagged complete |
| Exclusions and documentation | TEST-001/015/037/038/039/045/049 | Forbidden features/unsupported claims or missing student signoff block G7 |
| Level 2 conditional | TEST-041–044; exact theory, paired bootstrap, nuisance MSE, paired contrasts | Required **if and only if** feature enabled and reported as complete |
| Level 3 conditional | TEST-040 + G1–G5 core equivalents under unequal; TEST-034 third figure | Requires the entire additional grid; otherwise absent/core-only |

**Numerical thresholds are fixed by SPEC §18.4, not calibrated after seeing results:** deterministic scalars `64*eps64*max(1,abs(actual),abs(expected))`; relevant hand array comparisons `rtol=atol=1e-12`; well-conditioned noiseless OLS prediction recovery `1e-10 * max(1,max_abs(true prediction))`; conditioning warning at `eps64**(-1/2)` and fatal rank deficiency. Stochastic screening uses 6-SE rules for validation-only context/assignment/reward samples, `|bias| ≤ 6*mcse_bias` as a review screen and IPW `sqrt(n)*SD` consistency across **unpaired** sizes. A single noisy replication **does not** need to agree closely with analytic truth.

**Execution evidence requirements:** record command, git revision/dirty state, exact environment/BLAS, `config_sha256`, base seed, all `spawn_key` values or reconstructible mapping, actual test summary and status, file SHA256 values, warning/bug classification, and student review. In a fresh identical environment, replay an individual split and compare canonical numerical result content; ignore run timestamp/experiment_id metadata when comparing distinct run IDs. Results from different run IDs must not be concatenated casually. Never claim a test or scientific result passed before an actual run.

## 11. Schedule and milestones (provisional, not a full-time assumption)

**Calendar reality:** starting **Saturday, November 21, 2026**, there are **18 calendar days** until the instructor-indicated but **unconfirmed** Wednesday, December 9 presentation and **24 calendar days** until the **Tuesday, December 15, 11:59 PM Eastern** final deadline. Actual weekly availability is unknown; dates below are *provisional checkpoints*, not promised throughput or instructor mandates. No requirement that the student work full-time, and no invented number of hours/week is assumed. Human revision/presentation preparation begins before the code is “finished.”

| Window / checkpoint | Critical implementation and validation | Protected non-coding work | Go/no-go or contingency |
|---|---|---|---|
| **Nov 21–23** | T01–T07 foundation/DGP; T08 and T09 can overlap. Prioritize **G1/G3**. | Student verifies 16/19/19.5 analytically, reviews research scope; check current presentation slot/format on class homepage. | Any DGP/truth failure stops estimator integration; do not trade correctness for Nov 29 target. |
| **Nov 24–28** | T10–T18: OLS/counterfactual, IPW, DR, independent toy tests, CLI one-run smoke and **G2/G4**. | Set aside explicit code review/debug blocks; begin outline of scientific concepts for presentation, not findings. | Nov 29 is **adjustable internal** single-run target; if G4 not complete, deprioritize all optional work. |
| **Nov 29–Dec 1** | T19–T21 repeated runner, arithmetic fixtures, seeded validation; pilot runtime/memory, dry-run complete count. | Document assumptions/validation decisions, protect short report-outline and presentation practice slots. | Do not run full B grid without G4 and tested metrics; adapt internal milestones if pilot exposes runtime risk. |
| **Dec 2–3** | T22 actual **3000 balanced replications**, 27k estimates/27 summaries and 6000 fits; T23 replay and **G5**. | Interpret **only actual** results independently; investigate MCSE/statistical anomalies; start framing limitations in own notes. | Prefer valid core over meeting the older Dec 3 ambition; any failed run needs correction and affected rerun. |
| **Dec 4–5** | T24 primary figures and T25 README/AI log, **G6**; freeze validated scientific outputs by **Dec 5 if feasible**. | Audit figure labels and hand calculations; set slide structure/rehearse; initiate substantive student report drafting. | Experiment freeze is an adjustable internal goal, not permission to ignore a bug; optional tasks only if core/gates truly complete. |
| **Dec 6–8** | No new method by default; optional T29–T35 only if already validated, small and not on deliverable critical path. | **Protected presentation preparation:** slides, numeric/caveat checks and rehearsal; protected independently written report blocks. | If Dec 9 presentation confirmed, prioritize validated core figures and scientific explanation over all extensions. |
| **Dec 9 (provisional)** | Code/result freeze except verified defect remediation. | Student delivers presentation per **confirmed** course schedule; retain questions and corrective follow-up notes. | If homepage gives a different date/requirements, adjust this row and move preparation earlier. |
| **Dec 10–12** | Any necessary versioned corrections/recomputed figures, final clean-environment verification. | **Protected student report writing and revision**, citations, interpretation of uncertainty and limitations. | Optional work remains off by default; no fabricated results to fill gaps. |
| **Dec 13–14** | T28 preflight: README, tests, manifests, artifact integrity, source revision, upload formats. | Student reviews final report and presentation materials independently; verify AI-use disclosure. | Hold at least one buffer/check session for last-minute fixes and platform upload trouble. |
| **Dec 15, before 11:59 PM ET** | Final read-only integrity and receipt audit, no untested feature change. | Student completes actual uploads and retains submission confirmation. | **Hard course deadline**; G7 only on verified final delivery. |

**Schedule decision rule:** if fewer work sessions are available than expected, move internal dates rather than downgrade required scientific verification. Aim for G4 by Nov 29 and validated G5/G6 before the *actual* presentation. If G5 cannot be attained, be transparent about incompleteness rather than relabeling smoke or reduced-B data as the frozen B=1000 result. The detailed day-by-day allocation must be updated once the student assesses their own availability; this plan intentionally does not assume a weekly-hours budget.

## 12. Risks and mitigations

Likelihood labels are **planning judgments** (L/M/H), not measured probabilities; impact refers to scientific or deadline damage.

| Risk | Likelihood / impact | Early warning signs | Mitigation | Contingency action |
|---|---|---|---|---|
| Incorrect IPW/DR formula | M / **Critical** | Toy fixture differs; unexpected denominators; DR score uses target mean in residual | G2 hand-scored TEST-016–019, no fourth estimator | Block T15+, fix/version implementation and rerun affected results |
| Propensity mismatch, especially A=0 | M / **Critical** | Unequal cell table differs, action fractions inconsistent, invalid e | TEST-006/007/017/020; same generating/stored probability | Stop run, correct logging and recompute from original streams |
| Train/eval leakage or mispaired eval rows | M / **Critical** | Fit coefficients move when eval reward perturbed; multiple eval IDs per b | Immutable split types, independent stages, TEST-013/014/024–026 | Invalidate all affected DR estimates, re-execute correct separation |
| Wrong analytic truth/estimand | M / **Critical** | 16/19/19.5 algebra fails; truth varies by b; eval-specific mean used | Independent four-cell truth check, immutable truth table | Stop bias/RMSE; correct truth join; redo all summaries |
| Misaligned learned-policy truth | L / High if scope drifts | Someone adds policy fitting/replication-specific target | **No learned policy in approved scope**, TEST-001/045 | Reject feature; any reintroduction needs separate student-approved amendment |
| Too few or omitted replications | M / **High** | B<1000, missing rows, partial conditions marked complete | Count gates 9/9000/27000, no silent drop, full key checks | Fix code/rerun incomplete condition; do not claim Level 1 complete |
| OLS rank/conditioning or numerical instability | M / High | `rank<p`, nonfinite coefficients, κ threshold warning, out-of-range predictions | TEST-011/021/022; SVD stable solver, separate warnings | Stop on rank/nan; triage warnings; never auto ridge/clip |
| Stochastic screen false alarm or genuine anomaly | M / High | Bias >6 MCSE or sqrt(n) SD unstable | Predeclared probabilistic thresholds; preserve all runs, inspect moments | Document resolved finite-sample behavior or withhold invalid conclusions |
| Reproducibility/seed collision | M / High | Rerun differs, IDs collide, loop reordering changes draws | Exact `streams_v1`, independent stages and canonical manifest | Stop interpretation; repair stream mapping, regenerate affected experiment |
| Too much infrastructure / feature creep | M / High | Work on UI, policy fitter, dashboard, hyperparameter grids | Minimal modules, TASK boundary audits, scope cut ladder | Remove unapproved additions, return to vertical-slice G4 critical path |
| Runtime/memory overload | M / High | Pilot exceeds practical resources, long pending full runs | Stream one replicate; pilot size; measure actual runtime | Drop Levels 2/3; reserve enough time for full Level 1 or disclose incomplete result |
| Delayed valid results | M / **Critical** | G4 slips past Nov 29, G5 slips toward presentation | Validate one run before B, early triage and internal freeze | Shift all optional tasks out, use verified core only when ready; do not prewrite results |
| Presentation scheduling/format surprise | M / High | Homepage differs from provisional Dec 9 | Student verifies schedule early and again before rehearsal | Reallocate prep earlier, update internal plan; never invent course requirement |
| Insufficient student-authored report time | M / **Critical** | Coding consumes Dec 6–14; outline/report not started | Pre-reserved student-only blocks, T27 separate from Claude tasks | Stop enhancements and move to own writing/review; do not ask AI to supply report prose |
| Attribution or submission failure | M / High | AI log absent, broken upload files/no receipt | TEST-038/049; preflight Dec 13–14 | Fix disclosure/submission evidence before deadline |

## 13. Scope-cut and contingency strategy

**Hierarchy (decide before seeing whether results are favorable):**

| Cut order if time limited | Work that can be deferred | Why safe / condition |
|---:|---|---|
| 1 | Cosmetic polish, alternate figure styles, supplementary slide detail | Does not affect scientific estimand or validated two-figure minimum |
| 2 | **Level 3** full unequal-logging experiment and third figure (T34/T35) | Spec explicitly conditional; retain core-only label, no fake unequal rows |
| 3 | **Level 2** theory SD, bootstrap RMSE MCSE, observed/policy MSE, paired estimator comparisons and policy contrasts (T29–T33) | All explicitly supporting/deferrable; none may masquerade as primary inference |
| 4 | Additional descriptive material beyond the validated 27-cell table and two required figures | Keep only essential interpretation, limitations and traceability |
| 5 | Nonessential repository extras beyond pinned install, documented CLI, test evidence and reproducibility metadata | No UI, extra framework, extra reports, or benchmark campaign |
| **Never cut without explicit scientific amendment** | Exact DGP, 3 policies/analytic truths, known e, independently fitted full/reduced OLS, IPW/DR formulas, leakage protections, G1–G5 hard checks, B=1000 three n sizes, exact 27k evidence, bias/SD/RMSE/MCSE_bias, two core figures and core documentation | These are mandatory SPEC v1.0.0 Level 1; incomplete work must be labelled incomplete |
| **Protected human deliverables** | Presentation (actual verified date), student-written report, AI-use attribution, code verification and submission receipt | Cannot substitute additional Claude Code features for these obligations |

**Failure playbook:** classify as (a) confirmed math/software defect → stop, record TID/test/run/version, fix, rerun all affected seeds and derived outputs; (b) probabilistic anomaly without confirmed bug → preserve data, investigate against MCSE/theory, document reasoning, avoid selective deletion; (c) unresolved material anomaly → G5/G6 fail and no unsupported scientific claims; (d) resource/deadline pressure → disable optional levels **before interpretation**, preserve core scientific design, label incomplete if mandatory run cannot finish. Any actual **scientific scope amendment** must be recorded and student-approved before code changes and assigned a new design version.

## 14. Human review checkpoints

| Checkpoint | Student actions / evidence required | Permission granted only after sign-off |
|---|---|---|
| Start of Phase 5 | Confirm design_v1 and SPEC priorities, repository location/environment and selected optional levels; verify class-homepage presentation logistics | Begin T01; **not** scientific amendment |
| G1, after T07 | Hand-check effect table, beta moments/support, propensity cell table, RNG lineage and seeded screens | Treat DGP output as valid |
| G3, after T09 | Independently derive 16/19/19.5 and three contrast truths | Use fixed truth in estimation errors |
| G2, after T14 | Independently calculate IPW/DR toy rows; inspect OLS column order, counterfactual rebuilding and leakage perturbation | Integrate estimators in one run |
| G4, after T18 | Run CLI personally, inspect nine rows/split IDs, manifest, and injected-failure behavior | Permit repetition-loop implementation/launch |
| G5, after T23 | Verify actual 27000/27/6000 counts, selected reproduction, all bias/variance/MCSE screens and anomaly dispositions | Permit plotting/research-result interpretation |
| Optional-level decision, after G5 | Decide on Level2/3 based on available time/compute **not preferred results**; sign extent and omitted files | Run only approved conditional tasks, if any |
| G6, after T24/T25 | Match table against images, assess scientific/clinical caveats and limitations, approve AI attribution | Use figures in presentation and student report |
| G7, by Dec 15 | Personally verify presentation, own report, citations, course-site instructions and submission receipt | Mark project completed |

## 15. Expected repository artifacts

| Artifact | Status / content contract | Owner / check |
|---|---|---|
| `pyproject.toml`, `requirements.lock`, `config/design_v1.json` | Mandatory; tested pinned environment and frozen scientific config | T01/T02, TEST-046 |
| `src/adaptivehealth/{config,simulation,policies,estimators,experiment,metrics,outputs,run}.py` | Mandatory, modular science and CLI | T02–T24; tests by module |
| `tests/*.py` | Mandatory TEST-001…049 mapping; manual tests tracked as checklist | Throughout, especially T14/T18/T21/T23 |
| `results/<id>/config_resolved.json`, `run_manifest.json` | Mandatory immutable run identity, versions/seed lineage, status and hashes | T16/T22/T23 |
| `results/<id>/truths.csv` | Exactly 3 analytic truths, stable policy keys | T09/T16 |
| `results/<id>/estimates.csv` | Exactly 27,000 valid Level 1 primary records; if Level3 enabled, 54,000 combined | T22; TEST-032 |
| `results/<id>/summaries.csv` | Exactly 27 core cells with bias, variance, SD, RMSE, MCSE_bias and B=1000 | T20/T22; TEST-027–030 |
| `results/<id>/diagnostics/fit_diagnostics.csv` | Exactly 6000 Level 1 fit records, rank/condition and provenance | T10/T22 |
| `results/<id>/diagnostics/validation.json` | Mandatory exact/stochastic validation, anomaly resolution, code/seed metadata | T18/T21/T22/T23 |
| `results/<id>/figures/rmse_by_n.png`, `bias_with_mcse.png` | Mandatory; plotted numerical data identical to summary | T24; TEST-034 |
| `diagnostics/{theory_ipw,nuisance_mse,paired_estimator_comparisons,policy_contrasts,...}.csv` | **Conditional Level 2 only** if fully computed/tested | T29–T33; TEST-041–044 |
| `figures/logging_comparison.png` | **Conditional Level 3 only** after complete unequal grid | T35; TEST-034/040 |
| `README.md`, AI contribution ledger, defect/review notes | Mandatory, verified, accurate; no submission-report prose | T25; TEST-037–039 |
| Student-owned slide assets and independent final report | Required course deliverables, not generated report paragraphs | T26/T27/T28; TEST-038/049 |

## 16. Presentation/report preparation boundaries

**Presentation support (AI permitted by instructor FB-003, under student oversight):** provide a bullet/slide structure, exported validated numeric figures and explanation/rehearsal questions. A defensible scientific flow is: RQ2 motivation → synthetic one-step design → estimand and exact policies/truths → logging and fitted nuisance → IPW/DR formulas → train/eval separation → simulation grid → validated RMSE, bias, SD and MCSE → limitations/reproducibility. Use **only actually produced** numbers; student verifies date, duration, slide count and submission details on current course homepage. Rehearse why a correctly logged DR-reduced estimator can still be unbiased, why DR need not always have lower RMSE, and why no real-world efficacy follows.

**Final report (student only):** student prepares an outline and evidence checklist, writes **every submitted sentence and paragraph independently**, interprets findings and validates claims against actual CSV/figures, adds accurate citations and a required AI-use disclosure. Claude Code may assist with *code*, technical outputs, reference checking and non-submission planning/checklists, but must **not** generate report prose, results narrative or a conclusion to paste into the report. Student also checks any group-work permission requirement if relevant. Technical README documentation is allowed and distinct from submission-report narrative.

## 17. Academic-integrity requirements

- Maintain the AI contribution record with tool name/version if available, dates, task IDs, role (planning, coding, debugging, slide aid), files touched, actual human verification and attribution required by the course. Do not fabricate a Claude Code run, test, citation, paper or experimental finding.
- Every numeric claim must be traceable to a result record, fixed truth and run manifest; the student independently verifies statistical interpretation, limitations and unexpected outcomes.
- Do not misattribute DEC-001–031 numerical design choices to direct instructor approval; instructor clarified repo/AI use and **recommended** RQ2.
- Do not submit an AI-authored final report sentence, paragraph or section. The author retains responsibility for code and slides as well as the report.
- No medical/clinical efficacy, long-term impact, real-HeartSteps data, participant fairness or externally validated causal claim is supported by the synthetic one-step design.

## 18. Definition of overall project completion

**Scientific Level 1 completion requires all of:** (i) G1/G2/G3/G4/G5 validated and student-reviewed; (ii) unmodified frozen `design_v1` DGP/policies/estimators and independent train/eval; (iii) B=1000 at each of 3 sizes under balanced logging, exactly 27,000 primary rows, 27 summary cells and 6000 fit records; (iv) analytic truths 16/19/19.5 and correct per-row errors; (v) bias, variance, SD, RMSE, MCSE_bias correctly reproduced; (vi) all hard tests passed and stochastic anomalies resolved; (vii) two core figures numerically traceable, matching actual run; (viii) pinned, functioning, documented and reproducible repository with adequate seed/manifest/test evidence. Level 2 and Level 3 are **not** required if labeled absent.

**Course-project completion additionally requires:** G6/G7; student-authored report, properly credited AI contributions, presentation as required by the course, verified administrative instructions, code/repository and required file submission confirmed by receipt **no later than December 15, 2026 at 11:59 PM ET**. These are human obligations separate from executable code tests. A smoke run, partially validated run, README without scientific evidence, or drafted outline without the student report is **not complete**.

## 19. Open issues and assumptions

| Issue | Status / impact | Owner and next action | Blocks executable plan? |
|---|---|---|---|
| Current Dec 9 presentation slot, duration and format (`OPEN-01`, `OPEN-10`) | **Unverified**; instructor said it *should* be Dec 9; current homepage supersedes | Student checks Canvas/class homepage early and records date/source | **No** for core code; **yes** for G7 and affects prep schedule |
| Exact report format, slides/submission logistics (`OPEN-10`) | Not in supplied technical sources | Student checks assignments/Canvas and updates delivery checklist | No for code; yes for final submission |
| Target-platform package versions/BLAS (`OPEN-02`) | Proposed, not yet installed/tested | T01 verifies/pins actual environment; no DGP changes | No until installation; hard for running code |
| Base seed 8302026 and mapping `streams_v1` (`OPEN-03`) | SPEC §18.2 fixes default engineering convention | T02/T03 implement and replay exactly | No methodological blocker |
| Tolerances and probabilistic screening (`OPEN-04`) | SPEC §18.4 provides defaults; real execution unseen | Student approves before full run, investigates flags without retuning | No unless test fails |
| Optional outputs/theory integration (`OPEN-05`, `OPEN-08`) | Contract documented; only when enabled | T29–T35 after G5 | No |
| Runtime and available student time (`OPEN-06`, scheduling) | No benchmark and **no weekly-hours assumption** | Measure smoke runtime/memory at T17/T18; student adjusts internal milestones | No design blocker, material feasibility risk |
| Whether to execute Level 2/3 (`OPEN-07`) | Conditionally approved, not required; default false | After valid G5, student makes documented feasibility choice | No |
| Historical project title says “Policy Learning” (`OPEN-09`) | No learned policy in design | State RQ2-only scope in README/slides; cosmetic title possible | No |
| Prior Nov 29/Dec 3/Dec 5 targets (`OPEN-11`) | **Adjustable internal** dates only | Revise when actual progress known; protect student writing | No |

**Technical assumptions, not open research decisions:** IID independent decision points; true known randomized action assignment and positivity; scaled beta reward model; frozen fixed population truths; two separately fit train-only OLS nuisance models; no missingness, longitudinal dependence, people-level clusters or learned policies. No request for additional scientific choices is warranted by current sources. A verified contradictory new course instruction would be escalated for student decision, not silently implemented.

## 20. Phase 4 completion checklist and final quality audit

- [x] All four required source files accessible, read and reconciled with `SPEC.md` as contract.
- [x] RQ2-only scope preserves DEC-001–031, FB-001–005 and original-proposal history without unauthorized learned policy.
- [x] Exact DGP, beta reward, logged propensities, policies/truths, OLS and IPW/DR formulas preserved.
- [x] One complete persisted experiment, with independent nuisance training, precedes outer B loop.
- [x] All 35 tasks have stable IDs, objectives, rationale, related actual SPEC IDs, prerequisites, files, inputs/outputs, boundaries, automated and statistical tests, done criteria, effort, risks and human review.
- [x] Explicit task-level DAG, safe parallel cases and blocking scientific gates provided.
- [x] All **36** actual SPEC requirements (31 mandatory, 5 conditional) map to tasks/gates; all **49** actual SPEC tests map to tasks; no invented IDs.
- [x] Mandatory tests/ground truth/lineage/replication accounting precede bias/variance claims and figures.
- [x] Frozen Level 1 counts and two figures retained; optional Level 2/3 deferred without falsifying scope.
- [x] Provisional schedule starts Nov 21 and protects debug, numerical validation, full runs, interpretation, slides, **student report writing**, final checks and deadline.
- [x] Risk/contingency and scope-cut ladder never sacrifice scientific truth or estimator validation for optional additions.
- [x] Academic-integrity guardrails prohibit Claude-written final-report prose; AI attribution and course-site confirmation have separate human gates.
- [x] Feasibility concerns flagged: unmeasured runtime, unknown student availability, provisional presentation logistics; no invented run success or scientific results.
- [ ] **Phase 5 only:** Install and run code, execute gates, produce/verify scientific outputs.
- [ ] **Human only:** Confirm presentation/submission instructions, write final report, verify AI-use statement and submit.

**Final assessment: CONDITIONALLY READY for Phase 5.** The task plan is executable without any unresolved methodological question; the conditions are ordinary implementation and human governance checks: verify the proposed environment, measure actual runtime and availability against the provisional schedule, confirm course-site logistics, and obtain required gate sign-offs during execution. No task, test, full simulation or student deliverable is asserted completed here. **Do not start Phase 5 automatically.**
