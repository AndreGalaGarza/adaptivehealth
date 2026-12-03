**Owner-authorized execution amendment — 2026-12-01 (controlling):** The owner confirms G1–G7 personal approval gates were internal planning choices and revokes their use as execution prerequisites, including mandatory signatures, independent human hand calculations, and approval questionnaires. Historical gate wording and records below are retained for traceability and are superseded to that extent. G1–G7 now name technical validation milestones only: their substantive deterministic, provenance, reproducibility and statistically justified checks remain required, with documented triage of stochastic anomalies. Agents may conduct and record technical reviews without claiming human approval. Tutored IPW/DR calculations retain their truthful attribution and automated fixture evidence. TEST-015 actual output-row exclusion remains due at T15; TEST-022 actual run-context failure logging remains due before the T17 saved smoke; both require independent technical verification at T18. No unexecuted check is passed. Optional T29–T35 remain out of scope absent explicit authorization. Preserve genuinely applicable course requirements, truthful AI attribution, and student authorship and interpretation of the final report. This amendment changes no scientific design or final scientific acceptance criterion. See `evidence/owner-execution-amendment-2026-12-01.md`.

# AdaptiveHealth — Phase 5: Claude Code Implementation Prompts

**Artifact:** `CLAUDE_PROMPTS.md` · **Contract:** `SPEC.md` v1.0.0, `design_v1` · **Plan:** `PLAN.md` (Phase 4, November 21, 2026) · **Purpose:** internal technical execution and independent review; not a term-project report.

## 1. Purpose, use and approval protocol

Use these prompts **one at a time, in a single Claude Code repository**, following the 35-task index and the gate stop points. Copy the entire text of a single fenced prompt; do **not** hand Claude Code the whole document with an instruction to execute everything. After each action, inspect the diff, actual command output, numerical/modeling assumptions, failed tests and acceptance criteria. Record **APPROVE / REVISE / BLOCKED** in a human-controlled task ledger before proceeding. Never accept Claude Code's self-assessment as independent evidence. Do not automatically commit, push, change methods or continue to another task.

**Sequence:** run the initial read-only audit, place the suggested `CLAUDE.md` in the repo after human review, then T01→…→T28 (respect the exact prerequisites and G1/G3/G2/G4/G5/G6/G7 barriers). The named gate order is **G1, G3, G2, G4, G5, G6, G7** because truth gate G3 precedes the estimator gate G2 in the approved critical path. T29–T35 are **conditional, not required**, and must only be executed after approved G5 and a student scope/feasibility choice; a conditional G5-extension review is required for T34. If any optional work changes numeric outputs after G6/G7 review, rerun the affected G6/G7 checks and T28 final-integrity verification before claiming final readiness. Tasks T26, T27 and T28 are **human-owned**: Claude Code can prepare technical checklists/evidence, not write the report, deliver the presentation or certify actual submissions. T28/G7 cannot pass without human evidence.

**Repository prerequisite:** Claude Code does **not** automatically see ChatGPT project sources. Before the initial audit, copy `SPEC.md`, `PLAN.md`, `INTERVIEW_DECISIONS.md`, `FEEDBACK_INTEGRATION.md` and `PROJECT_DESCRIPTION.md` into the same repository (preserving filenames), or explicitly provide their contents. Do not begin T01 while the critical planning sources are unavailable or contradictory. Do not assume repository files are already implemented: inspect first.

**High-risk explicit human approvals:** G1 DGP, G3 exact true policy values, G2 IPW/DR and nuisance leakage, G4 single-run integrity, G5 complete replications/replay, G6 figures/claims and G7 deliverables. T10–T14, T20–T23, T26–T28 require particularly careful review; a green `pytest` count by itself does not bypass review.

**Status legend:** `M` = Level 1 mandatory; `C-L2` = Level 2 supporting and deferrable; `C-L3` = Level 3 unequal logging and deferrable. **No learned policy** is approved. The fixed policies have values `never=16`, `always=19`, `available=19.5` minutes; the three primary estimators are `ipw`, `dr_full`, and `dr_reduced`. The core is balanced known logging with `n_train=n_eval∈{500,1000,2000}`, `B=1000` replications per size. Full core produces 27,000 estimator rows, 27 summaries, 6000 OLS-fit diagnostics and two core plots. All these are **planned outputs**, not completed results.

## 2. Source documents, precedence, conflicts and preconditions

| Source | Role / precedence |
|---|---|
| Current verified course/instructor instructions | Highest for permissions, deadlines and submission requirements; any newly verified conflict triggers student review |
| `SPEC.md` | Authoritative v1.0.0 scientific, mathematical, schema, seed and test contract, REQ-001–REQ-036 and TEST-001–TEST-049 |
| `PLAN.md` | Authoritative T01–T35 order, dependencies, scope tiers, human ownership and G1–G7 gates |
| `INTERVIEW_DECISIONS.md` | Student-confirmed DEC-001–DEC-031 scientific choices and rejected alternatives; helps interpret intent |
| `FEEDBACK_INTEGRATION.md` | FB-001–005 instructor statements; distinguishes advice from actual course requirements |
| `PROJECT_DESCRIPTION.md` | Provisional Phase 1 objectives/history, superseded by frozen decisions where different |

**Pre-generation audit:** All five required sources were accessible and read. They agree about the **frozen** RQ2-only implementation after Phase 2; Phase 1's deferred learned-policy possibility is **resolved as excluded** by DEC-001 and SPEC §7. The historical project title includes “Policy Learning” but does not authorize policy training. There is no blocking scientific contradiction in the supplied documents. **Open and nonblocking for core technical implementation:** target-platform Python/package/BLAS compatibility and runtime; optional Level 2/3 execution decision after G5. **Narrow conditional T32 specification gap:** SPEC §16.7 requires a fixed enumerated estimator-pair registry and comparison uncertainty method, but the supplied sources do not enumerate the pair orientations or fully fix the uncertainty method. Before T32, ask the student to approve/document those choices as an explicit optional-method clarification or defer T32. Do not let Claude infer them. This is not a blocker for Level 1 or T33's separately fixed policy contrasts. **Human/course conditions:** confirm the tentative December 9 presentation schedule, actual course submission/format requirements and final December 15, 2026, 11:59 p.m. Eastern deadline with authoritative course sources. These issues **do** block G7 if left unverified. If a future conflict appears, stop its affected task and use Recovery C; do not silently amend SPEC/PLAN.

**Frozen statistical contracts:** C1~U(0,60), C2/C3~Bernoulli(0.5) mutually independent; μ=10+0.1C1+4C2+2C3+A(−2+8C2+2C3); R|C,A~60Beta(20μ/60,20(1−μ/60)); action A sampled from correct known logger; full OLS columns [1,C1,C2,C3,A,A·C2,A·C3], reduced [1,C1,C2,C3,A]; separate train-only OLS fits; common eval rows for nine estimates per replication; population truth fixed across replications. No learning, cross-fitting, estimated propensity, direct method, normalized IPW, clipped predictions or results, dashboard, clinical deployment or model-driven design change.

**About executable checks:** A referenced `TEST-###` is an **actual SPEC identifier**, not a claim that the repo already exposes a same-named pytest node. Claude Code must locate or create tests implementing the SPEC definition, run the actual command and report command/output. Never claim a test ran merely because its ID appears in documentation.

## 3. Initial Claude Code repository-audit prompt (read-only; before T01)

~~~~text
# Claude Code initial setup audit — NO CODE CHANGES

You are inspecting the AdaptiveHealth BIOSTAT 830 RQ2-only simulation repository. This is a READ-ONLY audit; do not write implementation code, run destructive commands, commit, execute a full simulation, install/change dependencies, or advance to T01 until I authorize it.

1. Print the repository root and `git status --short`, then inspect tracked/untracked files without overwriting anything. Check for an existing CLAUDE.md, pyproject.toml, requirements.lock, config, src, tests, results and README.
2. Read `SPEC.md` and `PLAN.md` IN FULL. Read `INTERVIEW_DECISIONS.md` for final DEC-001–DEC-031 choices; consult `FEEDBACK_INTEGRATION.md` and `PROJECT_DESCRIPTION.md` for instructor/course precedence and historical scope.
3. If SPEC.md, PLAN.md or INTERVIEW_DECISIONS.md is absent, STOP, give me the exact missing filenames and ask me to copy/provide them. If FEEDBACK_INTEGRATION.md/PROJECT_DESCRIPTION.md is missing, report the limitation and ask for those before claiming full source reconciliation. Do not assume access to any ChatGPT project attachment.
4. Report current implementation state and git changes; distinguish existing tested code from planned files and generated outputs. Read configuration and numerical functions if present and compare actual parameters, DGP, truth, logger, estimators, sample grid and scope to SPEC v1.0.0.
5. Inspect Python/venv/pip availability and present dependency versions WITHOUT changing the environment. Identify what remains unverified (proposed SPEC §18.3 versions are not proof of installation).
6. Identify any SPEC–PLAN–repository discrepancies, missing prerequisites, wrong scientific constants, forbidden APIs, unknown result provenance, and work at risk if continued. Cite exact section/REQ/TID for each discrepancy. Do not resolve conflicts by guessing.
7. Suggest only minimal setup changes and a safe order for T01. Do not make them.

Completion report: repository status; required source-file availability; existing modules/tests/results; environment; conflicts or none; minimal proposed T01 changes; mandatory human decisions; readiness classification (READY TO AUTHORIZE T01 / BLOCKED). STOP for my explicit approval.
~~~~

## 4. Recommended repository `CLAUDE.md` (copy only after review)

Create a repository-root `CLAUDE.md` with exactly the project governance below; do not treat it as a substitute for the technical contract. If CLAUDE.md already exists, reconcile non-destructively with the student rather than overwriting it.

~~~~markdown
# AdaptiveHealth — Repository Instructions for Claude Code

- Read `SPEC.md` v1.0.0 and `PLAN.md` before modifying code; read `INTERVIEW_DECISIONS.md` when scientific intent is unclear. Verified course/instructor rules and student-approved scientific decisions take precedence over generic advice.
- Implement only the task ID explicitly authorized by the student, after verifying its PLAN dependencies and required scientific gate approvals. Stop after every task and show the diff, commands, results, warnings and outstanding approvals. Never auto-run the task list or automatically commit/push.
- Freeze design_v1: RQ2 only; three fixed policies (`never`, `always`, `available`); values 16/19/19.5; known logging; prescribed independent synthetic DGP; exactly IPW, DR-full and DR-reduced. Do NOT introduce policy learning, RQ1, direct-method estimators, estimated propensity, cross-fitting, model tuning, normalized IPW, reward/prediction clipping or other scope expansion.
- Preserve `SPEC.md` formulas exactly: C1~Uniform(0,60), C2/C3 independent Bernoulli(0.5); mu=10+0.1C1+4C2+2C3+A(-2+8C2+2C3); R=60*Beta(20*mu/60,20*(1-mu/60)); action drawn from the stored known logger. `e_logged` always means P(observed A|C), including A=0.
- Fit only the approved unpenalized 7-column and 5-column OLS nuisance models on independent train batches. Rebuild counterfactual A interactions, use evaluation samples for estimation only, keep each policy's analytic population truth aligned by ID and never substitute sample-specific truth.
- IPW is the ordinary unnormalized sample mean of I(A=target)*R/e_logged. DR is mean(mhat_target+I(A=target)*(R-mhat_observed)/e_logged). Never switch denominator, fit nuisance on eval, use true mu inside fitted DR, or clip finite outputs.
- Use simple readable Python with the tested pinned dependency environment, explicit immutable configs, typed validation and small reviewable changes. Follow exact SPEC §18.2 SeedSequence/PCG64 stream keys; never use Python `hash()`, global RNG or clock-derived seeds. Preserve split/replication/condition IDs and full output provenance.
- Run and inspect relevant actual SPEC TEST IDs, including negative fixtures and scientific audits; report PASS/FAIL/REVIEW with commands and meaningful numerical evidence. Reject invalid propensities, shapes, nonfinite values, rank deficiency, duplicated rows, seed collisions and dataset leakage. Do not silently drop, redraw, reseed, normalize, overwrite or refactor unrelated files.
- Handle uncertain stochastic screens as documented reviews (SPEC §18.4); never tune thresholds/seeds or alter scientific design to get attractive results. Do not infer that DR must outperform IPW.
- Before editing run `git status --short`, inspect the target and never overwrite user changes; no destructive shell/git actions or automatic commits. Avoid large/raw generated datasets in source control; log dependency and environment changes, hashes, output manifests, code revisions and defect/rerun histories.
- Only approved validated simulations may create numeric claims. Do not invent papers, test runs, sample results, figures, citations, presentations, approvals or submission receipts. Use `smoke_only`, `failed`, `complete_core` and conditional extension statuses honestly.
- Write technical README, tests, scripts, plot source outputs, bullet outlines and AI-use records as authorized. Never write submission-ready term-project report sentences, paragraphs, results narratives or conclusions. The student writes and approves the final report, all scientific interpretations, slide claims and disclosures; do not mark human-only TEST-038/049 passed without human evidence.
- If SPEC/PLAN conflict, missing sources, dependencies or methodological ambiguity would require guessing, STOP and request authorization with exact citations. Document true defects and rerun affected tests/results; never silently rewrite SPEC or PLAN.
- End every authorized task with: files changed; actual test commands/output; mathematical and provenance invariants checked; acceptance PASS/FAIL; unresolved issues; next eligible task; explicit **STOP — AWAIT HUMAN REVIEW**.
~~~~

## 5. Ordered implementation task index

| Order | Task | Scope | PLAN prerequisites | Scientific stop point |
|---:|---|---|---|---|
| 01 | `T01` — Initialize minimal repository and pinned test environment | M | None (entry task) | — |
| 02 | `T02` — Frozen configuration and smoke/final modes | M | T01 | — |
| 03 | `T03` — Deterministic independent RNG stream mapping | M | T02 | — |
| 04 | `T04` — Typed observation batches and provenance checks | M | T02, T03 | — |
| 05 | `T05` — Pure context, reward-mean and moment calculations | M | T03, T04 | — |
| 06 | `T06` — Known logging assignments and propensities | M | T05 | — |
| 07 | `T07` — Scaled-beta rewards and complete independent batches | M | T04, T05, T06 | G1 |
| 08 | `T08` — Three immutable deterministic target policies | M | T04 | — |
| 09 | `T09` — Exact analytical population truth registry | M | T05, T08 | G3 |
| 10 | `T10` — Explicit full/reduced OLS designs and stable solver | M | T04, T07 | — |
| 11 | `T11` — Counterfactual predictions and nonleakage controls | M | T10, T04 | — |
| 12 | `T12` — Ordinary Horvitz–Thompson IPW | M | T06, T08, T04 | — |
| 13 | `T13` — DR score and two approved nuisance variants | M | T11, T12 | — |
| 14 | `T14` — Independent formula, input and leakage audit | M | T09, T11, T12, T13 | G2 |
| 15 | `T15` — One-replication scientific execution path | M | T07, T09, T14 | — |
| 16 | `T16` — Primary output schemas and collision-safe persistence | M | T02, T15 | — |
| 17 | `T17` — Minimal CLI and saved one-run smoke experiment | M | T15, T16 | — |
| 18 | `T18` — Single-run integration and failure-injection gate | M | T17, T14 | G4 |
| 19 | `T19` — Repeated-replication runner with fail-closed accounting | M | T18, T03 | — |
| 20 | `T20` — Repeated-simulation summary metrics and analytic joins | M | T19, T09 | — |
| 21 | `T21` — Scientific screening and machine-readable triage system | M | T20, T07 | — |
| 22 | `T22` — Execute and validate complete balanced Level 1 | M | T19, T20, T21, T16 | — |
| 23 | `T23` — Clean-run reproducibility and G5 audit | M | T22 | G5 |
| 24 | `T24` — Auditable core scientific table and two figures | M | T23 | — |
| 25 | `T25` — Reproducibility README, scope limits and AI-use provenance | M | T17, T23 | G6 |
| 26 | `T26` — Presentation-support materials and scientific rehearsal | M · human-owned | T24, T25 | — |
| 27 | `T27` — Student-authored report preparation and claim verification | M · human-owned | T24, T25 | — |
| 28 | `T28` — Final package, integrity, course-submission verification | M · human-owned | T23, T24, T25, T26, T27 | G7 |
| 29 | `T29` — Optional exact theoretical IPW SD diagnostic | C-L2 | T23 | — |
| 30 | `T30` — Optional paired whole-replication RMSE bootstrap | C-L2 | T23 | — |
| 31 | `T31` — Optional observed/target-action nuisance mean MSE | C-L2 | T23, T11 | — |
| 32 | `T32` — Optional paired estimator-error comparisons | C-L2 | T23, T20 | — |
| 33 | `T33` — Optional three paired policy contrasts | C-L2 | T23, T20, T09 | — |
| 34 | `T34` — Optional complete unequal-logging replication extension | C-L3 | T23, T19, T21, T06 | G5 extension |
| 35 | `T35` — Optional logging-comparison figure from complete extension | C-L3 | T34, T24 | — |

**Run only the T01–T28 mandatory path after approvals.** T29–T35 are included as individually executable **conditional** prompts solely because they are actual PLAN tasks; they are not new required methods. The task ID order above is documentation order, not permission to skip prerequisites or gates. If any task is incomplete or disputed, do not invoke the next dependent task.

## 6. Complete primary task prompts (one per T01–T35)

### Claude Code Task T01 — Initialize minimal repository and pinned test environment

~~~~text
# Claude Code Task T01 — Initialize minimal repository and pinned test environment

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T01, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Create importable src-layout Python project, small pytest suite, venv/pip instructions and dependency locking workflow.

## Relevant requirements
REQ-022, REQ-024, REQ-035. Actual SPEC test IDs required at this task: TEST-037, TEST-045, TEST-047. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: None; repository entry task. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: None (entry task); target gate: —.

## Files to inspect
`pyproject.toml`, `requirements.lock`, `src/adaptivehealth/__init__.py`, `tests/`, `.gitignore`, initial `README.md`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: SPEC §§15,18.3 and empty/new repository; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Inspect git status and existing files before editing; do not assume an empty repository. Create only the minimal src-layout package, metadata, test discovery and ignore rules. Test the SPEC §18.3 proposed Python/package versions on the actual machine; resolve and pin transitive versions in requirements.lock without claiming an untested version works. Exclude bulk simulated data and large generated outputs from git by default. Exercise installation/import in a newly created virtual environment, record actual Python/NumPy/BLAS versions, and document the exact command that succeeded.

## Statistical correctness requirements
No scientific effect, method or result may be inferred from a successful import or installation. None beyond verifying no conflicting dependency behavior; scientific results not claimed. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-037, TEST-045, TEST-047. Run installation in a fresh venv, `python -m pytest`, package import; document actual package and BLAS versions. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
Environment resolves, import/tests succeed and pinned transitive dependencies can be reproduced. Required outputs: Pinned, clean-installable package and a passing import/pytest smoke check Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No statistical functions, dashboard, cloud runner or report prose; proposed exact package versions must be verified on the actual platform.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: Student approves environment record and independently runs setup once. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T02 — Frozen configuration and smoke/final modes

~~~~text
# Claude Code Task T02 — Frozen configuration and smoke/final modes

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T02, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Implement typed `ExperimentConfig`, strict JSON loader, immutable design identity and separate smoke/final mode validation.

## Relevant requirements
REQ-001, REQ-008, REQ-013, REQ-026, REQ-029, REQ-035. Actual SPEC test IDs required at this task: TEST-001, TEST-015, TEST-023, TEST-045, TEST-046. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T01. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T01; target gate: —.

## Files to inspect
`config/design_v1.json`, `src/adaptivehealth/config.py`, `tests/test_pipeline_reproducibility.py`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: SPEC §§3,18.1 and proposed engineering defaults; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Implement a strict typed ExperimentConfig parser using SPEC §§16.8 and 18.1 with unknown-key rejection. Encode immutable design_v1 coefficients, sample sizes, ordered policy/estimator IDs, two model feature lists, scenario definitions, B and version markers. Add a separately identifiable smoke mode that cannot claim complete_core; reject altered scientific parameters and unequal-only final execution. Make scientific-config hashing deterministic and distinguish engineering base-seed selection from scientific-design changes. Do not add CLI overrides for immutable constants.

## Statistical correctness requirements
Check every frozen coefficient, policy, estimator, seed-map version and final grid field against SPEC §18.1. Check frozen scientific constants against SPEC and that smoke cannot masquerade as final. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-001, TEST-015, TEST-023, TEST-045, TEST-046. Mutate each frozen coefficient/field, unknown keys, estimator/policy name, forbidden unequal-only final request; assert typed `ConfigError`. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
All valid/invalid config fixtures pass; accepted configuration has deterministic fingerprint. Required outputs: Canonical resolved config with `design_v1`, B=1000 and sizes 500/1000/2000 in final mode; smoke marker Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No CLI override for scientific constants or unapproved policy/estimator; optional levels are switches, not new parameter grids.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: Student checks constant-by-constant comparison before G1. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T03 — Deterministic independent RNG stream mapping

~~~~text
# Claude Code Task T03 — Deterministic independent RNG stream mapping

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T03, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Implement exact `streams_v1` `SeedSequence` spawn-key derivation for context/action/reward, roles, conditions and replication IDs.

## Relevant requirements
REQ-015, REQ-028. Actual SPEC test IDs required at this task: TEST-025, TEST-026. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T02. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T02; target gate: —.

## Files to inspect
`src/adaptivehealth/config.py` (stream helper), `tests/test_pipeline_reproducibility.py`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: Validated config, base seed 8302026; literal namespace/scenario/n/b/role/stage codes from SPEC §18.2; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Implement make_stream using PCG64(SeedSequence(entropy=base_seed, spawn_key=(100, scenario_code, n, b, role_code, stage_code))). Map balanced/unequal to 0/1, train/eval to 0/1 and context/action/reward to 0/1/2; b is one-based and n is literal 500,1000,2000. Store exact stream descriptors with split metadata. Exhaustively enumerate all planned keys including optional unequal and compare mappings under reversed iteration order; replay selected streams with identical and different seeds. Never use hash(), a global Generator, wall-clock seeding, or sequential spawn() that depends on iteration order.

## Statistical correctness requirements
Unique spawn keys ensure controlled stream separation; do not claim a significance test proves independence. Validate unique keys, rather than claiming theoretical independence from different draws alone. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-025, TEST-026. TEST-025 full key enumeration and reordering; TEST-026 same-key replay and different-key fixtures. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
Stream keys collision-free for full planned grid and replay unchanged by loop order. Required outputs: Stable generator and persisted spawn-key descriptors; independent purpose-specific streams Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No shared train/eval or cross-condition streams, implicit `.spawn()` sequence, or use of system time as seed.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: Student reviews exact code/codes in SPEC §18.2. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T04 — Typed observation batches and provenance checks

~~~~text
# Claude Code Task T04 — Typed observation batches and provenance checks

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T04, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Create immutable train/eval batch containers, shape/value validation and stable split/row lineage IDs.

## Relevant requirements
REQ-007, REQ-011, REQ-027. Actual SPEC test IDs required at this task: TEST-013, TEST-020, TEST-022. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T02, T03. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T02, T03; target gate: —.

## Files to inspect
`src/adaptivehealth/simulation.py` (batch types and validators), `tests/test_independence.py`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: SPEC §16.1 batch fields and §17 exception types; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Create validated, immutable role-distinct TrainingBatch and EvaluationBatch containers with context columns [C1,C2,C3], action/reward/e1/e_logged arrays and row IDs. Define the SPEC §17 typed errors and identify experiment_id, design_version, scenario, n, b, split_id, role and seed lineage. Validate aligned shapes, finite values, action/context encoding, positivity and e_logged = A*e1+(1-A)*(1-e1) using same row ordering. Reject role/split collisions, duplicate row IDs and fabricated participant identity; leave the data in memory rather than writing raw cohorts.

## Statistical correctness requirements
The observed-action propensity must equal the probability actually used to randomize that logged action; provenance must identify distinct train/eval splits. Check `e_logged` is the observed-action probability, 0<e≤1, finite; not just a generic float. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-013, TEST-020, TEST-022. Invalid shape, type, range, row IDs, mismatched role and run/split identity fixtures produce specified typed errors. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
Every accepted batch has aligned length-n arrays and distinct train/eval split IDs. Required outputs: Validated `TrainingBatch`/`EvaluationBatch` metadata and typed failures Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No fake participant identifiers or requirement to persist raw records; batch constructors may be internal.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: Student examines two sample batch descriptors and a negative lineage fixture. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T05 — Pure context, reward-mean and moment calculations

~~~~text
# Claude Code Task T05 — Pure context, reward-mean and moment calculations

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T05, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Implement independent `C1~U(0,60)`, `C2,C3~Bernoulli(.5)` sampling plus pure `mu` and beta-moment/shape functions.

## Relevant requirements
REQ-002, REQ-028. Actual SPEC test IDs required at this task: TEST-002, TEST-003, TEST-004. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T03, T04. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T03, T04; target gate: —.

## Files to inspect
`src/adaptivehealth/simulation.py`, `tests/test_dgp.py`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: SPEC §§5,18.4; context-stage RNG; explicit actions; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Generate only mutually independent C1~Uniform(0,60), C2,C3~Bernoulli(0.5) from the designated context stream. Implement pure vectorized mu and reward-moment/beta-shape functions, with no random draws inside the pure functions. Keep μ=10+0.1*C1+4*C2+2*C3+A*(-2+8*C2+2*C3) and beta α=20μ/60, β=20(1-μ/60). Independently check the four treatment-effect cells and bounds, then run the predeclared validation-only N=100000 context diagnostics; record any stochastic flags instead of moving seeds or tolerances.

## Statistical correctness requirements
τ(c) for (C2,C3)=(0,0),(0,1),(1,0),(1,1) is −2,0,6,8; μ range is 8–30. Confirm `mu` range 8–30, effect table −2/0/6/8 and positive beta shapes; investigate stochastic flags. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-002, TEST-003, TEST-004. TEST-002/004 hand tables and boundaries; TEST-003 prespecified N=100000 independent validation-only context screening. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
Exact identities pass and all context screening outcomes are recorded. Required outputs: Validated context matrix, exact conditional mean/variance/second-moment arrays Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No reward draws or action assignment yet; no Gaussian noise, truncation, rounding, empirical coefficient tuning.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: Student verifies conditional-effect table by hand before G1. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T06 — Known logging assignments and propensities

~~~~text
# Claude Code Task T06 — Known logging assignments and propensities

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T06, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Implement balanced logging and the SPEC-specified unequal probability function, draw actions and store `e1` and `e_logged` from the same probabilities.

## Relevant requirements
REQ-003, REQ-011, REQ-028. Actual SPEC test IDs required at this task: TEST-006, TEST-007, TEST-020. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T05. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T05; target gate: —.

## Files to inspect
`src/adaptivehealth/simulation.py`, `tests/test_policies_logging.py`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: Context arrays, action-stage streams, approved scenario IDs; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Implement logging_probabilities as [P(A=0|C),P(A=1|C)] and action draws with the action-stage RNG. Balanced is 0.5; unequal is e1=0.2 if C2=0 and 0.8 otherwise. Construct e_logged from the exact action-generating e1 vector after drawing A. Test the full C2×A truth table under unequal and every balanced case. Run separate validation-only randomization screens overall and stratified by C2; implement the unequal function now but do not activate Level 3 runs.

## Statistical correctness requirements
Unequal observed-action e_logged truth table (C2,A): (0,0)=.8,(0,1)=.2,(1,0)=.2,(1,1)=.8; all positive. Check positivity and `e_logged` vs realized action per row; exact 0.8/.2/.2/.8 lookup. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-006, TEST-007, TEST-020. Enumerate four unequal `(C2,A)` cells and balanced cases; TEST-007 grouped N=100000 Bernoulli Z screens. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
Assignment/probability identity and seeded randomization checks pass or are transparently triaged. Required outputs: Binary action vector, paired probability columns and observed-action denominator Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: Implement unequal probability *formula/testing* now; do NOT schedule/run optional unequal experiment.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: Student signs off four-cell propensity truth table. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T07 — Scaled-beta rewards and complete independent batches

~~~~text
# Claude Code Task T07 — Scaled-beta rewards and complete independent batches

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T07, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Generate scaled-beta activity rewards and assemble one complete train or eval batch using its independent stage streams.

## Relevant requirements
REQ-002, REQ-007, REQ-015, REQ-027, REQ-028. Actual SPEC test IDs required at this task: TEST-005, TEST-013, TEST-022. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T04, T05, T06. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T04, T05, T06; target gate: G1.

## Files to inspect
`src/adaptivehealth/simulation.py`, `tests/test_dgp.py`, `tests/test_independence.py`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: Validated config, `make_stream`, context/logging/moment functions and split role; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Use the reward-stage Generator to draw R=60*Beta(α,β) using the frozen mean-based shapes, then assemble independent train or eval role batches with their distinct context/action/reward streams. Require strict theoretical reward support 0<R<60, valid beta shapes, finite data and correct metadata. Validate same-key replay and distinct train/eval provenance; explicitly forbid automatic redraw, post-hoc clipping, Gaussian replacement or storing millions of raw observations. Run N=100000 validation-only conditional mean/variance screens and record findings for Gate G1.

## Statistical correctness requirements
R∈(0,60), conditional Var[R|C,A]=μ(60−μ)/21; no reward-level truncation. Compare empirical conditional reward moments with known `mu` and variance using SPEC §18.4 screens. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-005, TEST-013, TEST-022. Validate beta support/shape, malformed inputs, role separation, N=100000 reward Z and second-moment tests. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
G1 evidence: TEST-002…007 hard tests pass, all seeded stochastic screens pass or have documented resolution. Required outputs: Independent `TrainingBatch` and `EvaluationBatch` with valid support and replayable split metadata Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No policy fitting, raw-data archive or action-dependent distribution changes; never redraw silently on failure.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: MANDATORY G1 review: student verifies sample schema, action and conditional reward moments. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T08 — Three immutable deterministic target policies

~~~~text
# Claude Code Task T08 — Three immutable deterministic target policies

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T08, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Implement `never`, `always`, `available=C2`, and one-hot action probabilities ordered [0,1].

## Relevant requirements
REQ-001, REQ-004, REQ-035. Actual SPEC test IDs required at this task: TEST-001, TEST-008, TEST-045. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T04. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T04; target gate: —.

## Files to inspect
`src/adaptivehealth/policies.py`, `tests/test_policies_logging.py`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: Validated contexts and frozen policy registry; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Implement pure immutable policy_actions and policy_probabilities, with policy order never, always, available and [A=0,A=1] probability-column order. Return zero for never, one for always and exactly C2 for available, preserving input row order. Include edge/permuted context fixtures and assert one-hot probabilities. Reject unknown IDs and do not create any training, tuning, learned-policy, stochastic-policy or evaluation-reward input interface.

## Statistical correctness requirements
π_never=0, π_always=1, π_available=C2, probabilities precisely [1−π,π]. Check output depends on C2 alone for available and no other covariate for never/always. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-001, TEST-008, TEST-045. Check mixed/edge/permuted contexts, unknown IDs, exact one-hot sums and fixed order. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
All three policies return precisely specified binary actions and reject others. Required outputs: Aligned target actions and optional one-hot `[n,2]` probabilities Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No learned, stochastic, tuned or additional policies; no evaluation-reward access.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: Student hand-checks representative contexts. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T09 — Exact analytical population truth registry

~~~~text
# Claude Code Task T09 — Exact analytical population truth registry

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T09, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Implement immutable `analytic_policy_value` and three-row truth table using the exact population expectation.

## Relevant requirements
REQ-005, REQ-017. Actual SPEC test IDs required at this task: TEST-009, TEST-030. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T05, T08. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T05, T08; target gate: G3.

## Files to inspect
`src/adaptivehealth/simulation.py` (truth function), `tests/test_dgp.py`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: DGP coefficients/context law and policy definitions; zero simulated rewards; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Implement analytic_policy_value(policy_id) independent of any dataset; construct exactly three truth records with policy_v1, analytic_exact and reference_mcse=0. Verify V_never=16, V_always=19 and V_available=19.5 via closed-form expectations and a second independent 4-cell (C2,C3) enumeration with C1 endpoint integration. Verify contrasts 3, 3.5 and 0.5 in approved direction. Reject swapped truth identifiers and sampled-context/oracle-sample averages. Truth output must be invariant to scenario, n and replication.

## Statistical correctness requirements
Population truth V(π)=E_C μ(C,π(C)), not a sample oracle average. Values 16/19/19.5 always. Exact truth independent of sample size, scenario, split and replication; `reference_mcse=0` is reference, not estimator SE. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-009, TEST-030. Independent four `(C2,C3)` cell and `C1` endpoint integration test, plus scrambled joins/conflicting truth rejection fixture. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
G3 evidence: exact algebra and SPEC TEST-009/030 pass; student certifies policy/truth mapping. Required outputs: Truths `never=16`, `always=19`, `available=19.5` and 3/3.5/.5 contrasts Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No Monte Carlo truth, evaluation-sample average, or learned-policy-specific truth.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: MANDATORY G3 review by student with independent algebra. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T10 — Explicit full/reduced OLS designs and stable solver

~~~~text
# Claude Code Task T10 — Explicit full/reduced OLS designs and stable solver

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T10, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Create ordered 7/5-column matrices and independent train-only unpenalized least-squares fitting with rank/condition diagnostics.

## Relevant requirements
REQ-006, REQ-027. Actual SPEC test IDs required at this task: TEST-010, TEST-011, TEST-022. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T04, T07. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T04, T07; target gate: —.

## Files to inspect
`src/adaptivehealth/estimators.py`, `tests/test_ols_estimators.py`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: `TrainingBatch` from G1 and model type full/reduced; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Implement build_design with EXACT ordered full [1,C1,C2,C3,A,A*C2,A*C3] and reduced [1,C1,C2,C3,A] float64 columns. Implement fit_ols accepting TrainingBatch only; solve via numpy.linalg.lstsq(...,rcond=None), record coefficients, rank, singular values, κ2(X), model type/version and train lineage. Fail on rank<p or nonfinite fit; flag rather than auto-fix κ≥eps64^(-1/2). Exercise full-rank noiseless fixture and singular fixture. No ridge, standardization, pseudoinverse of X'X, or evaluation refitting.

## Statistical correctness requirements
Fitted full regression is mean-specification-correct and reduced omits A×C2 and A×C3; both refit on train once per replication. Check `rank=p`, coefficients finite, conditioning warning threshold ε^-1/2; keep warnings distinct from fatal rank failure. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-010, TEST-011, TEST-022. TEST-010 exact designs; TEST-011 noiseless recovery and rank-deficient failure; TEST-022 malformed designs. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
Stable solver matches fixtures and records exactly two fit types. Required outputs: Immutable coefficients, column names, rank, singular values, condition number, fit split lineage Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No explicit `(XᵀX)^{-1}`, regularization, automatic ridge fallback, standardization or evaluation fitting.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: Student reviews explicit feature-order table and rank policy. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T11 — Counterfactual predictions and nonleakage controls

~~~~text
# Claude Code Task T11 — Counterfactual predictions and nonleakage controls

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T11, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Predict `m_hat_by_action[n,2]` by rebuilding designs for A=0 and A=1; index observed and policy actions with strong provenance checks.

## Relevant requirements
REQ-006, REQ-007, REQ-012. Actual SPEC test IDs required at this task: TEST-012, TEST-013, TEST-014, TEST-021. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T10, T04. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T10, T04; target gate: —.

## Files to inspect
`src/adaptivehealth/estimators.py`, `tests/test_ols_estimators.py`, `tests/test_independence.py`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: Train-fitted full/reduced OLS, eval contexts, eval split ID; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
For each fitted model, rebuild both counterfactual design matrices by substituting A=0 and A=1 and regenerating A*C2 and A*C3. Return [n,2] finite predictions in action order, then index observed action and every target action separately. Verify fit-split is train and prediction-split eval of same replication, with different IDs. Perturb only eval rewards: coefficients and predictions must not move; score calculations, performed in estimator tests, must move per their formulas. Count but do not clamp predictions outside [0,60].

## Statistical correctness requirements
Counterfactual prediction must recompute A*C2 and A*C3 and never require evaluation R. Inspect `A*C3=C2*C3` for available and count but retain predictions outside [0,60]. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-012, TEST-013, TEST-014, TEST-021. Hand-specified A-substitution for all 3 policies; attempt cross-replication model; perturb eval rewards and verify fitted coefficients/predictions unchanged. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
All counterfactual fixtures and negative provenance cases pass; TEST-014 invariance verified. Required outputs: Finite raw counterfactual/observed predictions, model fit lineage and out-of-range warning count Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No clipping, reward-aware predictor, stale A×C interactions or refitting at inference.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: MANDATORY statistical review of TEST-012/014 evidence. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T12 — Ordinary Horvitz–Thompson IPW

~~~~text
# Claude Code Task T12 — Ordinary Horvitz–Thompson IPW

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T12, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Implement one policy-value IPW scalar as full-evaluation-sample mean of `I(A=π(C))*R/e_logged`.

## Relevant requirements
REQ-009, REQ-011, REQ-012. Actual SPEC test IDs required at this task: TEST-016, TEST-017, TEST-020, TEST-021. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T06, T08, T04. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T06, T08, T04; target gate: —.

## Files to inspect
`src/adaptivehealth/estimators.py`, `tests/test_ols_estimators.py`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: Valid `EvaluationBatch`, matched policy actions; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Compute d_i=1(A_i=target_i), w_i=d_i/e_logged_i and return mean over ALL n evaluation rows of w_i*R_i. On matches use 2 for balanced or 1.25/5 for unequal; on nonmatches use 0. Hand-check deterministic fixtures including logged action 0, zero matches, a nonnormalized-vs-Hájek discriminating example and valid values outside [0,60]. Reject malformed e_logged or action alignment before division. Never normalize by sum of weights, clip or estimate propensity.

## Statistical correctness requirements
IPW = n⁻¹ Σ 1(A=π(C)) R / e_logged, not ΣwR/Σw. Weight zero on mismatch, 2 under balanced match, 1.25 or 5 under unequal match; divisor all n. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-016, TEST-017, TEST-020, TEST-021. Tiny hand fixture incl action-0 unequal denominator; zero-match yields exact zero; invalid propensity/NaN rejected. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
All hand score and invalid-input cases pass with no estimator range cap. Required outputs: Float64 value, optional unit-test score vector Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No Hájek/self-normalization, propensity learner, clipping, resampling on zero matches or IV-style weights.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: MANDATORY hand arithmetic check and signature review. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T13 — DR score and two approved nuisance variants

~~~~text
# Claude Code Task T13 — DR score and two approved nuisance variants

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T13, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Implement the single augmentation formula shared by `dr_full` and `dr_reduced`, using only pre-fitted OLS objects.

## Relevant requirements
REQ-010, REQ-012, REQ-008. Actual SPEC test IDs required at this task: TEST-015, TEST-018, TEST-019, TEST-021. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T11, T12. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T11, T12; target gate: —.

## Files to inspect
`src/adaptivehealth/estimators.py`, `tests/test_ols_estimators.py`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: Eval batch and policy actions, matched train OLS full/reduced fits, `[n,2]` predictions; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Implement a single DR score function that consumes a previously fitted full or reduced model: m_hat_target + 1(A=target)/e_logged * (R-m_hat_observed); average over all n eval records. The direct term uses target action; residual uses LOGGED action. Reuse both predictions from T11 and known e from T06; full/reduced differ only by 7/5 feature design. Hand-derive and check row-by-row tiny examples including unequal e. Reject oracle μ, DM, cross-fitting, estimated propensity, wrong fit lineage and truncated predictions.

## Statistical correctness requirements
DR = n⁻¹ Σ [m̂(C,π(C)) + 1(A=π(C))/e_logged × (R−m̂(C,A))]. Check residual uses actual logged A, direct term uses target A, all scores averaged over n. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-015, TEST-018, TEST-019, TEST-021. TEST-018 worked score table with unequal propensities; TEST-019 end-to-end fitted path; rejected model IDs. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
Both approved DR paths reproduce hand scores and preserve finite values even outside [0,60]. Required outputs: Two values per policy plus optional rowwise score audit Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No oracle mean, DM, propensity fitting, cross-fitting, policy learning or DR-specific clipping.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: MANDATORY student reproduces one DR score on paper. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T14 — Independent formula, input and leakage audit

~~~~text
# Claude Code Task T14 — Independent formula, input and leakage audit

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T14, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Execute an adversarial cross-module audit of formulas, bad-input failures, rejected APIs and provenance; archive validation evidence.

## Relevant requirements
REQ-007, REQ-008, REQ-021, REQ-027, REQ-035. Actual SPEC test IDs required at this task: TEST-011, TEST-014, TEST-015, TEST-019, TEST-020, TEST-022, TEST-035, TEST-045, TEST-010. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T09, T11, T12, T13. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T09, T11, T12, T13; target gate: G2.

## Files to inspect
`tests/test_ols_estimators.py`, `tests/test_independence.py`, validation fixture notes. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: Completed DGP, truth, policy, OLS, IPW and DR modules; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Independently reproduce at least two hand calculations for IPW and DR from a nontrivial small table with action-0 unequal propensities and nonzero residuals; do not rely exclusively on the estimator helper being tested. Inspect code call paths for train/eval separation and immutable policies, fit rank/error policy, allowed registries and no clipping. Run all SPEC TEST-010 through TEST-022, with independent eval-reward perturbation, malformed-input and cross-replication fitted-model tests. Capture actual commands and output; G2 fails on any mathematical/provenance flaw.

## Statistical correctness requirements
Known correct propensity plus train/eval independence—not nuisance correctness—is what protects the conditional DR expectation under the approved DGP. Check conditional unbiasedness proof assumptions and absence of any asserted universal DR advantage. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-011, TEST-014, TEST-015, TEST-019, TEST-020, TEST-022, TEST-035, TEST-045. Run TEST-010…022, especially eval-reward perturbation; test malformed policy/propensity/fit combinations. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
G2 only after all estimator hard tests pass and human calculation is signed off. Required outputs: Reviewed formula worksheet and passing focused test log, with unresolved failures listed Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No extra estimator, tuning or scientific redesign; only defects get corrected, with a log.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: MANDATORY G2 independent human verification of two toy IPW/DR calculations. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T15 — One-replication scientific execution path

~~~~text
# Claude Code Task T15 — One-replication scientific execution path

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T15, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Build `run_replication` for exactly one `(balanced,n,b)` with one independent train/eval pair, two fits, three policies and nine estimates.

## Relevant requirements
REQ-014, REQ-017, REQ-019. Actual SPEC test IDs required at this task: TEST-024, TEST-030, TEST-032. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T07, T09, T14. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T07, T09, T14; target gate: —.

## Files to inspect
`src/adaptivehealth/experiment.py`, `tests/test_pipeline_reproducibility.py`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: Validated DGP, truth mapping, OLS and estimator functions; smoke-configured n; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Wire one and only one (balanced,n,b) vertical slice: generate exactly one independent train/eval pair, fit full and reduced ONCE each, predict both actions ONCE per model, evaluate all three fixed policies using the one eval object and emit nine policy×estimator records. Attach exact immutable analytic truths and compute error/squared_error per record, plus two fit-diagnostic records. Check one evaluation_split_id and unique primary keys. Do not build the outer B loop, persist final results or claim a one-run bias estimate.

## Statistical correctness requirements
All nine estimates in one replication share one eval sample; all three truths are constant population quantities. No per-eval empirical truth or model refit on evaluation, all finite values and correct row pairing. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-024, TEST-030, TEST-032. TEST-024 same eval ID, TEST-030 truth joins, TEST-032 nine unique `(policy,estimator)` cells. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
Exact nine rows, one eval split, two train-only fits and valid estimate–truth alignment. Required outputs: Nine schema-ready records sharing a single evaluation split ID, with exact truth and error per record; two fit audits Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No outer B loop, plots, optional diagnostics or new estimator; reuse fit/prediction once per model.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: Student reviews the nine-row example and split lineage before first CLI. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T16 — Primary output schemas and collision-safe persistence

~~~~text
# Claude Code Task T16 — Primary output schemas and collision-safe persistence

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T16, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Implement validated CSV/JSON schemas, deterministic sorting/roundtrip, atomic file commit and immutable run manifests.

## Relevant requirements
REQ-018, REQ-022. Actual SPEC test IDs required at this task: TEST-031, TEST-033. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T02, T15. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T02, T15; target gate: —.

## Files to inspect
`src/adaptivehealth/outputs.py`, `tests/test_pipeline_reproducibility.py`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: One-replication rows, truth rows, full resolved config and lineage identifiers; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Implement strictly versioned schema validators and canonical serialization for SPEC §16 truths, estimates, summaries, fit diagnostics, config, validation and manifest. Enforce composite uniqueness, correct enum order and 17-digit-equivalent float64 roundtrips. Use temporary files and atomic replacement into a new run directory; refuse collisions/overwriting finalized run IDs and mixing experiments. Record SHA-256 file hashes, config fingerprint, seed/stream, environment and git state (or unavailable). Keep smoke_only and failed distinct from complete_core; never certify partial writes.

## Statistical correctness requirements
Numerical data and immutable provenance must roundtrip without key ambiguity; no partial run can be labeled complete. Confirm `true_value` fixed and no `smoke_only` run is certified `complete_core`. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-031, TEST-033. Inject duplicates, NaNs, wrong versions/columns; test float64 CSV roundtrip, sorted keys, file hash validation and overwrite rejection. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
Atomic output files re-read to identical numeric values; metadata and failure statuses accurate. Required outputs: `truths.csv`, `estimates.csv`, `config_resolved.json`, `run_manifest.json`, `diagnostics/fit_diagnostics.csv`, `diagnostics/validation.json` contract Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No half-written `complete_core`, no mixing experiment IDs, no rewriting an existing complete run; do not commit raw 7M observations.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: Student checks sample files and manifests before any full run. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T17 — Minimal CLI and saved one-run smoke experiment

~~~~text
# Claude Code Task T17 — Minimal CLI and saved one-run smoke experiment

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T17, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Wire `python -m adaptivehealth.run --config ... --output-dir ... --seed ... --smoke` to execute and save one full scientific path.

## Relevant requirements
REQ-022, REQ-029. Actual SPEC test IDs required at this task: TEST-033, TEST-047. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T15, T16. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T15, T16; target gate: —.

## Files to inspect
`src/adaptivehealth/run.py`, `tests/test_pipeline_reproducibility.py`, `README.md` command stub. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: Valid smoke config, full vertical-slice modules and output writer; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Create the documented minimal module CLI accepting --config, --output-dir, --seed and --smoke. Invoke the T15 vertical slice and T16 writer on a fresh smoke path; ensure nine primary records, two model fits, three exact truths and manifest status smoke_only. Test invocation from a clean working directory without private paths. Reject scientific-constant override flags, overwrites and mistaken final status. Record a measured runtime/storage observation for feasibility; do not interpret single-run point errors as population evidence.

## Statistical correctness requirements
A single stochastic estimate may be far from its analytic truth; this does not alone constitute a failure. Inspect single-run values only for finiteness, formula/truth accuracy and lineage—not required proximity of noisy estimate to truth. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-033, TEST-047. Integration test invokes CLI in clean workdir and validates artifacts/status/counts. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
All files exist, roundtrip, status `smoke_only`, and complete pipeline can be rerun. Required outputs: Replayable smoke-only result directory with one balanced one-replication evaluation, nine rows, two fit records and manifest Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No n-grid/B=1000 designation, theoretical plots, optional scenarios, UI or claims about empirical bias from one run.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: Student runs actual CLI and inspects nine-row result; not a scientific conclusion. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T18 — Single-run integration and failure-injection gate

~~~~text
# Claude Code Task T18 — Single-run integration and failure-injection gate

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T18, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Add a focused full-path test harness that records mandatory exact checks and fails closed on injected estimator, batch or fit errors.

## Relevant requirements
REQ-021, REQ-025, REQ-028. Actual SPEC test IDs required at this task: TEST-024, TEST-031, TEST-033, TEST-035, TEST-036, TEST-047. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T17, T14. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T17, T14; target gate: G4.

## Files to inspect
`tests/test_pipeline_reproducibility.py`, `diagnostics/validation.json` writer, defect-log template. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: Saved smoke run, mandatory unit results, perturbation fixtures; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Build and execute the one-run G4 test harness; first replay a saved balanced smoke and check all previous scientific gates. Then inject a zero propensity, a rank-deficient OLS train fixture and a late replication-level failure, verifying typed errors, retained failure lineage and status failed instead of complete_core. Audit all nine rows against one eval split and fixed truths. Record actual focused/full pytest outcomes, identify regression failures and stop repeated-simulation work until explicit G4 approval.

## Statistical correctness requirements
G4 acceptance requires actual failure-injection behavior and human signoff, not just an exit code. Validate all nine estimates use correct population truth and independent nuisance fit; no need for close-to-truth on one draw. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-024, TEST-031, TEST-033, TEST-035, TEST-036, TEST-047. Inject zero e and rank deficiency after earlier valid steps; assert `failed` status, captured `(s,n,b)`, no complete label. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
G4 passes only with reproducible saved single-run, all prior hard gates and fail-closed behavior. Required outputs: Integration-gate evidence: successful one-run reproduction, negative-test failure artifact and triage record Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No repetition grid or preference-based reruns; no success state with missing tests/failed replication.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: MANDATORY G4 human review; approval before implementing/running repeated simulation. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T19 — Repeated-replication runner with fail-closed accounting

~~~~text
# Claude Code Task T19 — Repeated-replication runner with fail-closed accounting

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T19, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Generalize verified `run_replication` to three balanced `(n,n)` conditions and B=1000 each, streaming/releasing in-memory batches.

## Relevant requirements
REQ-013, REQ-015, REQ-019, REQ-025. Actual SPEC test IDs required at this task: TEST-023, TEST-025, TEST-032, TEST-036. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T18, T03. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T18, T03; target gate: —.

## Files to inspect
`src/adaptivehealth/experiment.py`, `tests/test_pipeline_reproducibility.py`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: G4-approved one-run function, validated config, stable streams; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Expand the approved run_replication loop in strict scenario/n/b order to the balanced n=500,1000,2000, b=1..1000 plan. Preserve the same shared eval sample for all nine estimates per b and two independently refitted nuisance models. Stream/release raw in-memory batches rather than keeping 7 million observations. Count 9 rows/rep and 9000 per balanced size, 2 model fits/rep; preserve unique stream keys. Inject a b-specific failure and prove that the entire affected run remains incomplete rather than skipping, reseeding or silently retrying.

## Statistical correctness requirements
Within a replication policies/estimators are paired; n and scenarios are independent/unpaired. Ensure methods/policies share eval **within** replication and conditions are unpaired. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-023, TEST-025, TEST-032, TEST-036. Plan-only dry count, small smoke B fixture, injected b-specific failure, all unique IDs; anticipate 9000 rows/condition. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
All loop indices 1..B, cardinality and error propagation tested; no partial condition treated as complete. Required outputs: Complete ordered primary row collection, 2×B OLS-fit diagnostics per condition, explicit failure keys and statuses Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No new statistics or plotting; no silent skip/reseed/retry on failure; unequal run not enabled by default.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: Student checks replication accounting and failure behavior. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T20 — Repeated-simulation summary metrics and analytic joins

~~~~text
# Claude Code Task T20 — Repeated-simulation summary metrics and analytic joins

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T20, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Implement per-condition/policy/estimator bias, `ddof=1` variance/SD, `ddof=0` RMSE and MCSE_bias; require complete unique joins.

## Relevant requirements
REQ-016, REQ-017. Actual SPEC test IDs required at this task: TEST-027, TEST-028, TEST-029, TEST-030. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T19, T09. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T19, T09; target gate: —.

## Files to inspect
`src/adaptivehealth/metrics.py`, `tests/test_metrics.py`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: Complete estimates table and analytically fixed three-row truth table; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Aggregate only complete keyed estimates joined one-to-one to the analytic truth table. For each scenario,n,policy,estimator compute E_b=estimate_b-V_policy; bias=mean(E), empirical_variance=sum((E-bias)^2)/(B-1), empirical_sd=sqrt(variance), rmse=sqrt(sum(E^2)/B), mcse_bias=sd/sqrt(B). Unit-test B=3 hand fixtures and algebraic RMSE decomposition, then enforce B=1000 for final cells. Reject mismatched policy truths, missing B, duplicate keys, NaNs or pooling across scenarios and sizes. Do not add bootstrap/CI yet.

## Statistical correctness requirements
Use B−1 for empirical variance, B for mean squared error, and SD/√B for MCSE of bias. Check `RMSE²=bias²+(B-1)/B*variance`, exact units, required B=1000 in final mode. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-027, TEST-028, TEST-029, TEST-030. TEST-027 hand 3-row errors; TEST-028 RMSE decomposition; TEST-029 MCSE_bias=SD/sqrt(B); TEST-030 conflicting joins. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
Every valid complete cell produces one finite row; incomplete cell rejected. Required outputs: Primary `summaries.csv`-ready rows and accurate error/rmse definitions with B count Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No extra estimator, participant SE, confidence intervals, optional bootstrap or figures yet.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: Student hand-calculates metric fixture before full core execution. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T21 — Scientific screening and machine-readable triage system

~~~~text
# Claude Code Task T21 — Scientific screening and machine-readable triage system

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T21, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Implement reusable seeded N=100000 DGP screens and B=1000 bias/sqrt(n) IPW SD screens; track flags, rationale and resolution.

## Relevant requirements
REQ-021, REQ-028, REQ-025. Actual SPEC test IDs required at this task: TEST-003, TEST-005, TEST-007, TEST-035, TEST-036, TEST-048. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T20, T07. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T20, T07; target gate: —.

## Files to inspect
`src/adaptivehealth/metrics.py`, `src/adaptivehealth/outputs.py`, `tests/test_dgp.py`, `tests/test_metrics.py`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: Frozen threshold formulas in SPEC §18.4 and validated summary records; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Implement SPEC §18.4 validation-only N=100000 context/assignment/reward six-SE/Z checks and full-run B=1000 |bias|≤6*mcse_bias review screens. For IPW compare T_n=sqrt(n)*empirical_sd at independent sizes with the specified approximate 6-SE bound; do not require monotonic finite-sample SD. Distinguish hard fail from stochastic review and resolved-with-evidence, record test IDs, seeds, actual numbers, circumstances and student triage in validation.json. Exercise deliberately wrong β mean/propensity and out-of-band summary fixtures; never tune thresholds retrospectively.

## Statistical correctness requirements
Six-SE checks are diagnostic review thresholds, not deterministic truth claims and never grounds for selective seed choice. Bias six-MCSE screen and independent-size IPW sqrt(n) SD screen are probabilistic, not hard equality tests. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-003, TEST-005, TEST-007, TEST-035, TEST-036, TEST-048. Inject known wrong mean/propensity and synthetic out-of-band summary; assert correct flag/review behavior. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
Hard errors abort; every stochastic flag either resolved with evidence or blocks `complete_core`/scientific claims. Required outputs: `diagnostics/validation.json` with test IDs, seeds, statuses `pass/fail/review/resolved`, and triage notes Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No data-driven threshold tuning, deleting difficult replications or declaring DR uniformly better.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: Student reviews all prespecified thresholds and flags before interpreting results. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T22 — Execute and validate complete balanced Level 1

~~~~text
# Claude Code Task T22 — Execute and validate complete balanced Level 1

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T22, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Run **actual** 1000 replications for each balanced n=500,1000,2000; persist estimates, summaries, truths, fits and validation evidence.

## Relevant requirements
REQ-013, REQ-018, REQ-019, REQ-022, REQ-025, REQ-028. Actual SPEC test IDs required at this task: TEST-023, TEST-031, TEST-032, TEST-033, TEST-035, TEST-036, TEST-047, TEST-048. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T19, T20, T21, T16. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T19, T20, T21, T16; target gate: —.

## Files to inspect
`results/<experiment_id>/estimates.csv`, `summaries.csv`, `truths.csv`, `diagnostics/fit_diagnostics.csv`, manifests and validation. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: G4-approved pipeline, full frozen final config, tested environment; measured smoke runtime and storage; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Execute—not simulate verbally—the complete FINAL balanced Level 1 n=500,1000,2000 with B=1000 each using frozen design_v1 and recorded seed. Generate and validate 3000 train/eval pairs, 27,000 finite primary estimate rows, 27 summary cells, 6000 fit diagnostics, 3 analytic truth rows, a manifest and validation.json. Run required hard and stochastic screens, inspect any failures, preserve failure evidence, and recompute selected summary cells independently from estimates.csv. Do not represent partial/smoke output as complete or run optional unequal first. If execution cannot finish, report incomplete with exact gap and do not invent results.

## Statistical correctness requirements
RMSE is primary accuracy criterion. Any result ordering, including DR worse than IPW, must be retained. Inspect all TEST-048 flags without assuming DR wins; verify n jointly varies training/evaluation size. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-023, TEST-031, TEST-032, TEST-033, TEST-035, TEST-036, TEST-047, TEST-048. Run full suite, verify unique keys/finite data/file hashes; compare summaries against independent recomputation of a few cells. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
Actual outputs complete and all hard checks passed, with anomalies resolved; else mark failed and correct/rerun affected runs. Required outputs: Exactly 3000 complete replications, 27000 estimates, 27 summary rows, 6000 full/reduced fit rows, full provenance Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No output editing, reselecting seeds, partial conditions, optional Level3 before core validation, or made-up results.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: MANDATORY student audits counts, selected raw replication recomputations and anomaly log. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T23 — Clean-run reproducibility and G5 audit

~~~~text
# Claude Code Task T23 — Clean-run reproducibility and G5 audit

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T23, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Replay selected splits and primary/summary results under documented environment; repeat clean run if practical, compare canonical numeric content.

## Relevant requirements
REQ-015, REQ-018, REQ-022. Actual SPEC test IDs required at this task: TEST-026, TEST-031, TEST-033, TEST-047, TEST-048. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T22. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T22; target gate: G5.

## Files to inspect
`tests/test_pipeline_reproducibility.py`, `results/<experiment_id>/diagnostics/validation.json`, review ledger. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: T22 completed core artifact set, git/dependency/BLAS metadata; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Use the documented environment in a clean isolated setup to install from the tested lock, import the package, run tests, and replay chosen split and one-run outputs from identical stream keys. Compare canonical numeric content of replicated primary records and selected summary recomputations while excluding timestamp/experiment ID fields; allow only SPEC §18 numerical tolerances when platform/BLAS differs. If feasible, rerun the full balanced grid into a DIFFERENT run ID and compare. Verify source/manifest hashes, B/cell counts, stochastic anomaly dispositions, and no data mixing; stop at G5 for student signoff.

## Statistical correctness requirements
Canonical numerical content replay is required; timestamps and run-specific identifiers may differ. Compare canonical values with §18 tolerances, full B and MCSE screens; all material anomalies resolved. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-026, TEST-031, TEST-033, TEST-047, TEST-048. Controlled replay TEST-026, primary CSV/JSON roundtrip TEST-031/033 and clean CLI TEST-047. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
G5 passes only after independently replayed core and complete statistical/result accounting. Required outputs: Independent rebuild/replay evidence and signed G5 validation checklist Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: Run-specific timestamps/experiment IDs may differ; no unsupported cross-hardware bitwise promise.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: MANDATORY G5: student runs command, inspects checksum/numeric-diff report and signs off. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T24 — Auditable core scientific table and two figures

~~~~text
# Claude Code Task T24 — Auditable core scientific table and two figures

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T24, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Create core summary presentation table and exactly `rmse_by_n.png`, `bias_with_mcse.png` from validated `summaries.csv`.

## Relevant requirements
REQ-020, REQ-029. Actual SPEC test IDs required at this task: TEST-034. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T23. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T23; target gate: —.

## Files to inspect
`src/adaptivehealth/outputs.py` (plot helper), `results/<id>/figures/*.png`, `summaries.csv`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: G5-approved 27-row balanced summary and true-value labels; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Read only G5-approved summaries.csv as the numeric source for a 27-cell auditable table and core figures figures/rmse_by_n.png and figures/bias_with_mcse.png. Map each plot point to exact (scenario,n,policy,estimator) rows, use minutes for RMSE and bias, use ±MCSE_bias clearly labeled as Monte Carlo simulation uncertainty (not subject CI), include bias zero reference. Test fixture-driven axes/legends/series mapping and ensure logging_comparison.png is ABSENT from core-only runs. Never fabricate a smooth curve or manually enter plausible values.

## Statistical correctness requirements
Plot raw validated summary values only; MCSE of simulation bias is not an individual participant CI. All plotted points agree numerically with summary; RMSE metric primary and bias units minutes. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-034. TEST-034 fixture verifies displayed group mapping, axes, zero line, bias ±MCSE and core-only absence of third figure. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
Figure/table regeneration yields stable auditable labeling and G6 evidence. Required outputs: Human-readable 27-cell summary and two source-linked figures with matching raw table values Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No logging comparison when Level3 absent; no fabricated trends, clinical efficacy figure or confidence-interval labels.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: Student inspects plots against at least three table cells and reviews all caption wording. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T25 — Reproducibility README, scope limits and AI-use provenance

~~~~text
# Claude Code Task T25 — Reproducibility README, scope limits and AI-use provenance

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T25, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. 

## Task objective
Document full install/run/replay steps, synthetic assumptions, exact outputs, result interpretation boundaries, bug handling and AI-assistance log.

## Relevant requirements
REQ-023, REQ-024, REQ-035. Actual SPEC test IDs required at this task: TEST-037, TEST-038, TEST-039, TEST-045. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T17, T23. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T17, T23; target gate: G6.

## Files to inspect
`README.md`, `AI_USE_LOG.md` (internal contribution ledger), `requirements.lock`, source revision record. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: Validated core outputs, tested commands and actual package versions; course guide and instructor feedback; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
Update technical README with actual tested install, CLI, smoke/final and replay commands, config/seed/provenance, 16/19/19.5 truths, formulas, summaries, output schemas and known limitations. Clearly indicate one-step synthetic decisions, randomized known logging, no learned policy/RQ1, joint n_train/n_eval scaling, no universal DR advantage or clinical/real-data claim. Create/maintain AI_USE_LOG.md with actual AI tool attribution and human review evidence, never assert use that did not occur. Check documented commands against installed environment and request student approval for attribution and limitations.

## Statistical correctness requirements
Do not conflate independent synthetic one-step decisions with HeartSteps observations or long-term clinical intervention efficacy. Explicitly state synthetic independent decisions, no RQ1, known logging, joint n scaling, no clinical extrapolation or guaranteed DR superiority. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-037, TEST-038, TEST-039, TEST-045. TEST-037 command/readme checklist, TEST-038 signed AI use and authorship checklist, TEST-039/045 scope checks. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
Reviewed docs reproduce real setup and avoid unsupported scientific or course claims. Required outputs: Accurate user-facing technical README, citation inventory and student verification checklist Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No student report paragraphs or ready-made conclusions; historical title not evidence of learned policy implementation.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: MANDATORY student authors/approves disclosure and verifies READMEs claims. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T26 — Presentation-support materials and scientific rehearsal

~~~~text
# Claude Code Task T26 — Presentation-support materials and scientific rehearsal

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T26, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. **This is a HUMAN-OWNED PLAN task.** You may only perform the technical/checklist support described below; you cannot unilaterally declare the student presentation/report/submission completed.

## Task objective
Prepare slide outline, verified plots/table exports, method/equation checks and rehearsal questions for likely Dec 9 presentation.

## Relevant requirements
REQ-023, REQ-024, REQ-036. Actual SPEC test IDs required at this task: TEST-038, TEST-039, TEST-049. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T24, T25. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T24, T25; target gate: —.

## Files to inspect
`presentation/outline.md` (bullet-point planning only), `presentation/figures/` or link manifest, student-managed slides. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: G6 figures/table, validation log, current class-homepage instructions verified by student; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
HUMAN-OWNED task: Claude Code may prepare only bullet-point presentation/outline.md, a verifiable table/figure source-path manifest, equation audit and rehearsal questions from validated G6 artifacts; student must create/review slides and deliver presentation. Check every proposed numeric slide element against actual summary row/manifest, and identify which data remain unverified. Make no invented result claims. Request the student to confirm current course homepage presentation date/time/length (instructor's Dec 9 was tentative); do not mark TEST-049 pass without that evidence.

## Statistical correctness requirements
All slide numbers and conclusions require human review against actual output. AI support and authorship stay distinct. Can explain why DR-reduced can remain unbiased, why RMSE vs n cannot isolate training effect and why data are synthetic. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-038, TEST-039, TEST-049. TEST-049 administrative check; verify every numerical slide point against CSV, labels and equations against SPEC. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
Presentation materials reviewed, rehearsed and ready for confirmed schedule. Required outputs: Student-built presentation with actual counts, formulas, findings, uncertainty, caveats and citation disclosure Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: AI may assist slides per instructor, but not fabricate findings or write report prose; date remains provisional until verified.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: HUMAN-OWNED: student verifies homepage, chooses claims, rehearses and presents. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T27 — Student-authored report preparation and claim verification

~~~~text
# Claude Code Task T27 — Student-authored report preparation and claim verification

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T27, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. **This is a HUMAN-OWNED PLAN task.** You may only perform the technical/checklist support described below; you cannot unilaterally declare the student presentation/report/submission completed.

## Task objective
Assemble a report evidence/outline checklist; student independently drafts all prose and verifies own interpretation against validated results.

## Relevant requirements
REQ-024, REQ-036, REQ-023. Actual SPEC test IDs required at this task: TEST-038, TEST-039, TEST-049. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T24, T25. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T24, T25; target gate: —.

## Files to inspect
`report/outline_checklist.md` (topics, equations, source paths; **no report paragraphs**), student-authored report file outside Claude tasks. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: Actual core results, SPEC, limitations and course submission instructions; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
HUMAN-OWNED task: create only report/outline_checklist.md containing heading/topic bullets, SPEC formula references, precise CSV/figure provenance paths, a claim-verification table with numeric source keys and authorship/AI citation checklist. Do not draft, paraphrase into, or insert complete report sentences/paragraphs, results interpretation or final conclusions. The student must independently write the actual report, verify numerical and scientific statements and sign the checklist. If student report is missing, label T27 human completion PENDING rather than finished.

## Statistical correctness requirements
Student is the sole author of submitted final-project prose; no Claude-written findings or conclusions. Check all numbers against results, avoid universal efficiency/real-world or joint-n attribution overclaims. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-038, TEST-039, TEST-049. TEST-038 authorship verification, TEST-039 claims checklist, TEST-049 report-format/citation/admin evidence. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
Student signs report authorship and factual verification; outline itself does not count as report completion. Required outputs: Student-owned original report text and references plus verified statement of AI assistance Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: Claude Code must never author final-report sentences/paragraphs, substantive interpretations or conclusions for submission.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: HUMAN-OWNED: independently write, revise, cite, and approve report. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T28 — Final package, integrity, course-submission verification

~~~~text
# Claude Code Task T28 — Final package, integrity, course-submission verification

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T28, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. **This is a HUMAN-OWNED PLAN task.** You may only perform the technical/checklist support described below; you cannot unilaterally declare the student presentation/report/submission completed.

## Task objective
Perform final read-only integrity/clean-install/manifest/test audit and personally verify actual submission requirements and uploads.

## Relevant requirements
REQ-021, REQ-022, REQ-024, REQ-036. Actual SPEC test IDs required at this task: TEST-035, TEST-037, TEST-038, TEST-039, TEST-049. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T23, T24, T25, T26, T27. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T23, T24, T25, T26, T27; target gate: G7.

## Files to inspect
`DELIVERY_CHECKLIST.md`, final repository version/tag, validated results manifest, student-owned course submission. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: G5/G6 evidence, presentation and independently authored report, authoritative current Canvas/course homepage; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
HUMAN-OWNED final gate: perform a read-only repo integrity audit, optionally rerun safe tests and reproducibility commands, and prepare DELIVERY_CHECKLIST.md tracking each gate, required file, checksum, provenance and unresolved finding. Confirm that all core numeric artifacts are from validated final rather than smoke results. Request student confirmation of Canvas/class-homepage instructions, independent report authorship, actual presentation completion and submission receipts. Never submit coursework on behalf of the student, forge signoffs or mark G7 passed on code-only evidence.

## Statistical correctness requirements
Scientifically valid code is not proof of successful submission; student-provided course-site/receipt evidence is required. No unresolved mandatory gate or interpretive anomaly, optional features labelled absent if not executed. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-035, TEST-037, TEST-038, TEST-039, TEST-049. Rerun checks, verify file existence/hashes/test logs, check final due Dec 15 11:59 PM ET; TEST-049 manual confirmation. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
G7 passes only after student has checked required uploads/receipts; code alone cannot pass course-deliverable gate. Required outputs: Signed G7 record: tested code, correct repo/results, AI attribution, presentation/report completion and submission receipt Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No silent post-freeze scientific changes or claiming submission complete before an actual receipt.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: HUMAN-OWNED: course-site verification, final upload, receipts and sign-off. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T29 — Optional exact theoretical IPW SD diagnostic (conditional)

~~~~text
# Claude Code Task T29 — Optional exact theoretical IPW SD diagnostic (conditional)

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T29, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. **CONDITIONAL TASK.** Before doing any work, confirm that G5 has passed and the student explicitly enabled this Level 2/3 item; otherwise report NOT ENABLED and stop without code changes.

## Task objective
Compute four-cell polynomial IPW second-moment variance/SD, compare with independent quadrature and empirical SD by condition.

## Relevant requirements
REQ-031. Actual SPEC test IDs required at this task: TEST-041. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T23. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T23; target gate: —.

## Files to inspect
`src/adaptivehealth/metrics.py`, `diagnostics/theory_ipw.csv`, `tests/test_metrics.py`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: Frozen DGP, logging formula, truth and full balanced estimates; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
CONDITIONAL Level 2 only AFTER G5 and affirmative feasibility choice. Implement theory E_C[E(R^2|C,π(C))/e(π(C)|C)] using the four equally weighted C2,C3 cells, k+0.1*C1, Eμ=k+3 and Eμ²=k²+6k+12, with R second moment [20(k²+6k+12)+60(k+3)]/21. Subtract V², divide by n and sqrt to get IPW SD. Independently verify with deterministic quadrature; compare empirical SD with the approved sampling-uncertainty diagnostic. Emit separate theory_ipw.csv, not a fourth estimator or replacement truth.

## Statistical correctness requirements
Variance expression uses E[R²|C,π(C)] divided by the propensity of the policy action, not just a conditional mean squared. Correct 1/e weighting by policy/context, 1/n factor, deviation interpreted with across-B sampling uncertainty. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-041. TEST-041 four-cell polynomial vs direct integration; independent fixed-fixture variance calculation. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
If enabled, all theory cells and diagnostics validate; otherwise no `theory_ipw.csv` claim. Required outputs: Finite theoretical variance/SD and screening status for each 3 policies × 3 sizes; optional unequal rows only if executed Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No DR theory, numerical truth replacement or extra estimator.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: Student reviews one analytic moment expansion and signs optional evidence. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T30 — Optional paired whole-replication RMSE bootstrap (conditional)

~~~~text
# Claude Code Task T30 — Optional paired whole-replication RMSE bootstrap (conditional)

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T30, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. **CONDITIONAL TASK.** Before doing any work, confirm that G5 has passed and the student explicitly enabled this Level 2/3 item; otherwise report NOT ENABLED and stop without code changes.

## Task objective
Compute RMSE MCSE with exactly 1000 whole-vector bootstrap resamples using reserved namespace 200.

## Relevant requirements
REQ-032. Actual SPEC test IDs required at this task: TEST-042. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T23. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T23; target gate: —.

## Files to inspect
`src/adaptivehealth/metrics.py`, `tests/test_metrics.py`, optional `mcse_rmse` and bootstrap metadata. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: Complete B=1000 per condition table; independent recorded bootstrap stream keys; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
CONDITIONAL Level 2 only AFTER G5. Within each scenario×n, construct a B=1000 matrix whose rows are COMPLETE replication-level errors for all policies/estimators. For each of exactly 1000 draws use SPEC namespace-200 reproducible bootstrap keys and one resampled B-row index vector shared across all estimator/policy columns; calculate each bootstrapped RMSE and its across-draw SD. Preserve draw-key metadata and replay; verify paired indices versus a deliberate incorrect marginal bootstrap fixture. Do not bootstrap individual evaluation observations or report a participant-level CI.

## Statistical correctness requirements
Resampling unit is an independent whole replication, with shared indices across methods/policies. Ensure B replication vectors are resampling unit and draws do not alter DGP streams. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-042. TEST-042 uses complete-row vector fixture, deterministic resample index replay; delta comparison only when well behaved. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
All enabled cells have valid MCSE and correct shared bootstrap indices; otherwise omit nullable column/artifacts per schema. Required outputs: Optional `mcse_rmse` entries with method and 1000 resample provenance Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No observation-level bootstrap, independent resampling by estimator, CI coverage or p-values.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: Student checks sampled-index example and output method label. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T31 — Optional observed/target-action nuisance mean MSE (conditional)

~~~~text
# Claude Code Task T31 — Optional observed/target-action nuisance mean MSE (conditional)

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T31, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. **CONDITIONAL TASK.** Before doing any work, confirm that G5 has passed and the student explicitly enabled this Level 2/3 item; otherwise report NOT ENABLED and stop without code changes.

## Task objective
Compute held-out squared prediction error against **true conditional mu** for observed actions and each policy, for both OLS fits.

## Relevant requirements
REQ-033. Actual SPEC test IDs required at this task: TEST-043. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T23, T11. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T23, T11; target gate: —.

## Files to inspect
`src/adaptivehealth/metrics.py`, `diagnostics/nuisance_mse.csv`, `tests/test_metrics.py`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: Existing fit/prediction path and full replayable eval-context lineage; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
CONDITIONAL Level 2 only AFTER G5. Replay/get each matched eval context and train-fitted full/reduced model, predict both actions via the existing T11 path, and score observed and each of three target actions against the known μ(C,a), NOT noisy R. Produce two observed plus six target-model MSE records per replication in nuisance_mse.csv with correct lineage and units minutes². Perturb evaluation R and prove these diagnostics are unchanged; never route oracle μ into OLS fitting or DR scoring.

## Statistical correctness requirements
Outcome-regression MSE is against true conditional μ, not R; oracle μ has no place in DR fitting. Validate counterfactual target indexing and finite squared error in minutes². The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-043. TEST-043 hand-scored target/observed MSE and eval-reward perturbation invariance. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
If enabled, complete unique diagnostic records and no primary-row modifications. Required outputs: Eight secondary MSE records per enabled replication (two models × four targets) Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: Oracle mu used only after fitting for diagnosis, never inside DR score; no new model.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: Student reviews comparison target and at least one manually scored row. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T32 — Optional paired estimator-error comparisons (conditional)

~~~~text
# Claude Code Task T32 — Optional paired estimator-error comparisons (conditional)

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T32, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. **CONDITIONAL TASK.** Before doing any work, confirm that G5 has passed and the student explicitly enabled this Level 2/3 item; otherwise report NOT ENABLED and stop without code changes.

## Task objective
Summarize within-replication squared-error differences for fixed approved estimator pairs.

## Relevant requirements
REQ-034. Actual SPEC test IDs required at this task: TEST-044. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T23, T20. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T23, T20; target gate: —.

## Files to inspect
`src/adaptivehealth/metrics.py`, `diagnostics/paired_estimator_comparisons.csv`, `tests/test_metrics.py`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: Complete replication-level error vectors for each `(scenario,n,policy)`; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
CONDITIONAL Level 2 only AFTER G5. First inspect SPEC/PLAN/decision records and repository for an explicitly student-approved fixed estimator-pair registry, left-minus-right orientations, and Monte Carlo uncertainty calculation. The supplied SPEC lists the three estimator IDs but does NOT enumerate the pair registry or fully fix the uncertainty method. If this is still unspecified, do not compute or implement T32: report BLOCKED, cite SPEC §§14/16.7 and PLAN T32, request authorization of the exact pair registry/orientation/method, and STOP. Only after that decision is recorded should you assemble paired replication vectors of estimator error² for each (scenario,n,policy), compute approved left-minus-right differences within b, record B/keys/authorized MCSE method in paired_estimator_comparisons.csv, and confirm the signs on a tiny fixture. NEVER compare independent n/scenarios as paired. Do not turn a descriptive comparison into invented p-values or a universal DR superiority statement.

## Statistical correctness requirements
Squared-error comparisons must use paired b-level differences; unpaired scenario or sample-size comparisons are excluded. Paired—not unpaired—error contrasts within replications; no comparison of unrelated sample-size conditions. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-044. TEST-044 fixed vector subtraction and pairing test, sign/orientation and key uniqueness. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
Paired comparison calculations and metadata pass, or file is omitted and disabled in manifest. Required outputs: Secondary paired-difference table with signed orientation, B and MCSE method Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No independent-estimator bootstrap or claim of statistically significant DR superiority by default.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: Student signs off explicit left-minus-right convention. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T33 — Optional three paired policy contrasts (conditional)

~~~~text
# Claude Code Task T33 — Optional three paired policy contrasts (conditional)

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T33, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. **CONDITIONAL TASK.** Before doing any work, confirm that G5 has passed and the student explicitly enabled this Level 2/3 item; otherwise report NOT ENABLED and stop without code changes.

## Task objective
Compute all within-replication estimated differences `(always,never)`, `(available,never)`, `(available,always)` and their error summaries.

## Relevant requirements
REQ-034. Actual SPEC test IDs required at this task: TEST-044. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T23, T20, T09. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T23, T20, T09; target gate: —.

## Files to inspect
`src/adaptivehealth/metrics.py`, `diagnostics/policy_contrasts.csv`, `policy_contrast_summaries.csv`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: Per-replication nine primary estimates, exact truths and B=1000; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
CONDITIONAL Level 2 only AFTER G5. Within each replication and estimator, compute the three approved directed policy contrasts: always−never, available−never, available−always. Subtract exact population contrast truths 3,3.5,0.5 respectively, and apply T20 bias/SD/RMSE/MCSE formula to the paired b-level contrast errors. Save separate per-replication contrasts and summary CSVs with keys/counts. Verify one seeded replication by hand; no policy ranking or learned-policy selection.

## Statistical correctness requirements
Differences are oriented high−low exactly as specified and evaluated against their analytic contrast truths. Keep each within-replication covariance and measure against exact contrast truth. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-044. TEST-044 exact differences and 3/3.5/.5 truth orientations; full key/cardinality tests. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
Optional outputs complete and verified or explicitly marked not executed. Required outputs: Three fixed contrast directions per estimator per replication and separate bias/SD/RMSE/MCSE summaries Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: No policy ranking/selection criterion or new target policy.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: Student checks one full replication of three contrasts. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T34 — Optional complete unequal-logging replication extension (conditional)

~~~~text
# Claude Code Task T34 — Optional complete unequal-logging replication extension (conditional)

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T34, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. **CONDITIONAL TASK.** Before doing any work, confirm that G5 has passed and the student explicitly enabled this Level 2/3 item; otherwise report NOT ENABLED and stop without code changes.

## Task objective
Execute prespecified 0.2/0.8 by availability at n=500/1000/2000, B=1000, with all Level 1 safeguards applied; retain balanced results.

## Relevant requirements
REQ-030. Actual SPEC test IDs required at this task: TEST-040, TEST-006. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T23, T19, T21, T06. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T23, T19, T21, T06; target gate: G5 extension.

## Files to inspect
`results/<new_experiment_id>/estimates.csv`, `summaries.csv`, manifests, fit/validation records. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: G5-pass balanced core and already unit-verified unequal logging function; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
CONDITIONAL Level 3 only AFTER G5 and student feasibility authorization. Execute the entire unequal scenario with e1=0.2 for C2=0 and 0.8 for C2=1 across all three n and B=1000, retaining balanced core unchanged and using independent scenario streams. Validate e_logged for all four (C2,A) combinations, especially observed A=0; run all mandatory G1–G5 checks on unequal results plus TEST-040. The completed combined output must have 6000 replications, 54,000 primary rows, 54 summaries and 12,000 fits. If incomplete, preserve core-only scientific status and report exactly what was not completed; never silently merge runs.

## Statistical correctness requirements
Unequal e_logged is conditional on observed A; both scenarios are retained, streams independent and primary truths unchanged. Known e_logged by actual A, policy-specific overlap patterns; across scenarios unpaired by design. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-040. TEST-040 alongside TEST-006/007 and all core regression/seed/summary/count/sanity checks, now for both scenarios. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
Optional Level3 tagged complete only if every unequal condition passes its G5-extension checks; otherwise label core-only. Required outputs: Combined complete two-scenario run: 6000 replications, 54000 primary rows, 54 summary rows, 12000 fits Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: Never replace balanced with unequal, reuse its eval rows across conditions, or silently modify design/B/estimators.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: Student makes explicit pre-execution feasibility decision and reviews extension failure/precision record. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

### Claude Code Task T35 — Optional logging-comparison figure from complete extension (conditional)

~~~~text
# Claude Code Task T35 — Optional logging-comparison figure from complete extension (conditional)

## Context
You are implementing AdaptiveHealth, a BIOSTAT 830 scientific simulation project with sole active RQ2. Read the relevant `SPEC.md` and `PLAN.md` sections COMPLETELY, particularly PLAN §6 T35, SPEC §3 requirement register, §§15–19 contracts/tests, and the relevant mathematics. Consult `INTERVIEW_DECISIONS.md` if needed. Follow frozen `design_v1` and do not alter the approved scientific design. **CONDITIONAL TASK.** Before doing any work, confirm that G5 has passed and the student explicitly enabled this Level 2/3 item; otherwise report NOT ENABLED and stop without code changes.

## Task objective
Render `logging_comparison.png` from the completed 54-row two-scenario summary with policy-specific logging notes.

## Relevant requirements
REQ-030, REQ-020. Actual SPEC test IDs required at this task: TEST-034, TEST-040. Read the exact definitions in SPEC §19; do not treat citation of a test as execution.

## Dependencies
PLAN: T34, T24. Review the actual prerequisite completion reports, gate evidence and student approvals; if missing, STOP and report BLOCKED. Task-list prerequisite field: T34, T24; target gate: —.

## Files to inspect
`src/adaptivehealth/outputs.py`, `results/<id>/figures/logging_comparison.png`. Inspect SPEC §§15–17 for exact path/module contracts, then verify which paths actually exist. Additional inputs: G5-extension approved complete 54-row summary, correct scenario labels; do not overwrite unrelated existing or uncommitted work.

## Implementation instructions
CONDITIONAL Level 3 only AFTER complete G5-extension approval. Render figures/logging_comparison.png solely from the validated 54-row two-scenario summaries; audit each balanced/unequal RMSE point by policy, estimator and n. Clearly state independent (unpaired) across-scenario samples and explain policy-specific support/overlap rather than generic improvement. If Level 3 is absent/failed, verify the figure is not created and the manifest does not claim it exists. Do not add a third core figure in core-only mode.

## Statistical correctness requirements
Never plot or imply unavailable unequal results; the scenario effect on precision is policy-specific. Interpret higher/lower importance-weight support by **policy**, not as a universal logging effect. The fixed design and estimand are immutable. Uphold train/eval independence, correct observed-action propensities, exact policy-truth mapping, deterministic stream lineage, finite numerical checks and approved output schemas wherever these are touched.

## Required tests
TEST-034, TEST-040. TEST-034 data-point lookup/labels; TEST-040 complete extension condition count. Run focused tests/fixtures corresponding to every listed ID that is implementable at this stage. Create/update those actual tests where part of this task; for tests depending on later modules, execute the testable subset and explicitly report DEFERRED with reason rather than claiming a pass. Run an appropriate regression suite for any previously completed module that changed. Record exact shell commands, observed exit codes and diagnostic numerical values (not invented summaries).

## Acceptance criteria
Optional figure exists only with completed two-scenario results and labels accurately match. Required outputs: Figure with auditably exact balanced-vs-unequal RMSE grouping by policy/estimator Acceptance requires the actual recorded evidence, no unresolved hard errors and objective verification of the stated statistical invariants. If this task has a human/gate approval, the human must approve it separately; Claude's self-report is not approval.

## Restrictions
- Do NOT implement other PLAN tasks, alter the DGP or estimands, or add unnecessary dependencies.
- Do NOT modify `SPEC.md`/`PLAN.md` or the frozen scientific design without explicit student authorization.
- Do NOT add policy learning/RQ1, propensity estimation, a direct method, cross-fitting, normalization, clipping, extra estimator families, a UI or other rejected methods.
- Do NOT fabricate results, report a smoke run as complete, write final-project report prose, selectively remove failed replications or ignore failing tests.
- Task boundary from PLAN: Never generate in core-only mode or compare scenarios as paired.
- Run `git status --short` first; preserve user changes, avoid destructive commands and automatic commits, and describe environment/dependency edits.

## Required execution procedure
1. Inspect relevant code, SPEC/PLAN requirements and `git status --short`.
2. Briefly state the implementation approach and exact intended file changes.
3. Make only the smallest necessary changes within this task.
4. Write/update focused unit, statistical, negative and/or integration tests as prescribed.
5. Run focused tests and any necessary regression/CLI checks; inspect output and code.
6. Report actual numerical outcomes, failures, warnings and reproducibility evidence.
7. Identify unresolved dependencies, scope questions or methodological anomalies; do not silently fix scientific assumptions.
8. STOP and await my task-specific review/approval; do not start the next prompt.

## Completion report
Return: (a) files created/modified and diff summary; (b) preserved scientific assumptions and relevant REQ/TEST IDs; (c) exact test commands with observed PASS/FAIL/REVIEW, output, exit code and important calculations; (d) acceptance criteria met/unmet; (e) provenance, environment or seed changes; (f) warnings and unresolved issues; (g) named human review requirement and next **eligible** task. PLAN's human review instruction: Student independently checks several points and chooses whether to discuss in presentation. Do not claim success unless supported.

**STOP — AWAIT HUMAN REVIEW.**
~~~~

## 7. Scientific validation-gate prompts — separate from task implementations

Run the following review **after** its PLAN gate entry condition and before dependent work. These are *gate verification operations*, not new primary TIDs; use the existing approved tests and inspect the actual implementation. The reviewer should be independent where practical, and the **student makes the gate decision**. For a stochastic screen, record PASS / REVIEW / RESOLVED with the actual diagnostics; exact formula/schema/provenance failures cannot be waved away.

### Scientific gate G1 — DGP validity

~~~~text
# AdaptiveHealth Gate G1 — DGP validity (EVIDENCE-BASED REVIEW)

This is an individually executable read/execute/review prompt in the SAME repository. Do not implement another task or change SPEC/PLAN. Inspect `git status --short`; read SPEC §§3,18–20 and PLAN §8 gate G1, then inspect the actual source, test fixtures, manifests and outputs.

Entry conditions: After T03–T07; frozen config and seed lineage available.
Required SPEC tests: TEST-002/003/004/005/006/007, TEST-013/022 for batch roles and shapes. Locate the actual pytest functions covering each SPEC ID; run focused tests and relevant previously approved regressions. For human-owned TEST-038/049, obtain evidence rather than claiming pytest passed. If a required test does not exist or could not execute, report MISSING/NOT RUN and block the gate.

Independent scientific inspection: Independently inspect simulation.py/config stream map and check: C1 uniform, C2/C3 independent, beta conditional mean μ and Var=μ(60−μ)/21, logging e1/e_logged from the SAME generator vector. Produce a hand table of τ for the four C2/C3 cells and of unequal e_logged for four C2/A cells, even though the unequal full run is optional. Report N=100000 numerical Z statistics from a separate validation-only draw, with seeds and thresholds; do not assert passing based merely on plausible histograms.

PLAN evidence to inspect: Exact coefficients/effect/shape identities; 0<R<60; propensity cell table; N=100000 seeded context/reward/assignment Z screens; split IDs and RNG key log.
PLAN pass/fail rule: All deterministic checks pass; stochastic six-SE screens pass **or** receive signed documented resolution; no missing/nonfinite rewards, invalid e or cross-role collision.
On failure, blocked downstream work: Stop OLS data trust, T10, T15 and any full simulation.
Allowed corrective response: Fix context/action/moment/beta/stream bug, add regression test, rerun G1 from original seeds; unresolved stochastic anomaly gets review, not seed shopping.

Procedure: (1) inspect actual code paths and data lineage, not just unit-test names; (2) run every appropriate test and save command/exit code/output; (3) compare relevant mathematical expressions, constants and numerical checks against SPEC; (4) calculate an independent hand/table diagnostic for this gate; (5) check statistical vs deterministic discrepancies, seed provenance and exact data counts as applicable; (6) report PASS/FAIL/REVIEW and affected REQs/TESTs, with no unsupported claims; (7) propose the smallest corrective action; (8) STOP for my explicit gate authorization.

Completion report: gate G1; source revision; tests requested versus executed; actual results and independent numerical evidence; violations/flags; artifact IDs and hashes; pass/fail criteria met or not; corrective instruction if needed; whether student human signoff remains pending. **DO NOT advance automatically. STOP — AWAIT HUMAN GATE APPROVAL.**
~~~~

### Scientific gate G3 — Ground-truth correctness

~~~~text
# AdaptiveHealth Gate G3 — Ground-truth correctness (EVIDENCE-BASED REVIEW)

This is an individually executable read/execute/review prompt in the SAME repository. Do not implement another task or change SPEC/PLAN. Inspect `git status --short`; read SPEC §§3,18–20 and PLAN §8 gate G3, then inspect the actual source, test fixtures, manifests and outputs.

Entry conditions: T05 and T08 complete, T09 implemented; no evaluation records needed.
Required SPEC tests: TEST-008/009, and analytical-truth join portion of TEST-030. Locate the actual pytest functions covering each SPEC ID; run focused tests and relevant previously approved regressions. For human-owned TEST-038/049, obtain evidence rather than claiming pytest passed. If a required test does not exist or could not execute, report MISSING/NOT RUN and block the gate.

Independent scientific inspection: Compute the truth independently of the production helper using E[C1]=30, E[C2]=E[C3]=0.5 and four (C2,C3) cells with endpoint integration in C1. Inspect the code path for any dependence on eval rows, simulation seeds or fitted models. Check never=16, always=19, available=19.5 and ordered contrasts 3,3.5,0.5; fail if any policy or truth is misjoined, even when estimated bias appears small.

PLAN evidence to inspect: Independent four-cell × affine C1 integration worksheet; truths.csv prototype 16/19/19.5; contrast 3/3.5/.5; invariant across scenario,n,b.
PLAN pass/fail rule: Exact formulas agree to SPEC floating tolerance; source is population law, not sampled contexts.
On failure, blocked downstream work: Stop any estimator **error/bias/RMSE** computation, T15 integration and truth-linked result output.
Allowed corrective response: Correct policy action or analytical algebra; rerun every affected truth join and downstream estimate/summaries if previously generated.

Procedure: (1) inspect actual code paths and data lineage, not just unit-test names; (2) run every appropriate test and save command/exit code/output; (3) compare relevant mathematical expressions, constants and numerical checks against SPEC; (4) calculate an independent hand/table diagnostic for this gate; (5) check statistical vs deterministic discrepancies, seed provenance and exact data counts as applicable; (6) report PASS/FAIL/REVIEW and affected REQs/TESTs, with no unsupported claims; (7) propose the smallest corrective action; (8) STOP for my explicit gate authorization.

Completion report: gate G3; source revision; tests requested versus executed; actual results and independent numerical evidence; violations/flags; artifact IDs and hashes; pass/fail criteria met or not; corrective instruction if needed; whether student human signoff remains pending. **DO NOT advance automatically. STOP — AWAIT HUMAN GATE APPROVAL.**
~~~~

### Scientific gate G2 — Estimator correctness and leakage

~~~~text
# AdaptiveHealth Gate G2 — Estimator correctness and leakage (EVIDENCE-BASED REVIEW)

This is an individually executable read/execute/review prompt in the SAME repository. Do not implement another task or change SPEC/PLAN. Inspect `git status --short`; read SPEC §§3,18–20 and PLAN §8 gate G2, then inspect the actual source, test fixtures, manifests and outputs.

Entry conditions: G1/G3 evidence accessible; T10–T14 complete.
Required SPEC tests: TEST-010–022, including TEST-014 eval-reward perturbation and TEST-015 exclusions. Locate the actual pytest functions covering each SPEC ID; run focused tests and relevant previously approved regressions. For human-owned TEST-038/049, obtain evidence rather than claiming pytest passed. If a required test does not exist or could not execute, report MISSING/NOT RUN and block the gate.

Independent scientific inspection: Independently calculate at least two IPW and two DR toy scores, including mismatches, action-zero unequal propensities and nonzero residuals; compare each summand and the n-denominator to source. Review exact X_full 7/X_reduced 5 feature order, lstsq rank behavior and counterfactual rebuilt interactions. Fit on train only, perturb evaluation R and prove coefficients and predictions are unaffected; inspect source for no DM, oracle fit, clipping, Hájek normalization or propensity estimation. Fail scientifically even if a unit test accidentally encodes the same wrong formula.

PLAN evidence to inspect: Hand-scored IPW/DR toys with unequal e; 7/5-column X fixtures; rank/condition diagnostics; train/eval provenance; no-clipping case.
PLAN pass/fail rule: All deterministic and typed-error fixtures pass; two signed hand calculations; no eval-outcome influence on fit, no forbidden estimator/model.
On failure, blocked downstream work: Stop T15–T22 and all scientific estimator interpretations.
Allowed corrective response: Correct formula/index/provenance; rerun G2 and any affected experiment records; do not add an oracle/DM estimator to compensate.

Procedure: (1) inspect actual code paths and data lineage, not just unit-test names; (2) run every appropriate test and save command/exit code/output; (3) compare relevant mathematical expressions, constants and numerical checks against SPEC; (4) calculate an independent hand/table diagnostic for this gate; (5) check statistical vs deterministic discrepancies, seed provenance and exact data counts as applicable; (6) report PASS/FAIL/REVIEW and affected REQs/TESTs, with no unsupported claims; (7) propose the smallest corrective action; (8) STOP for my explicit gate authorization.

Completion report: gate G2; source revision; tests requested versus executed; actual results and independent numerical evidence; violations/flags; artifact IDs and hashes; pass/fail criteria met or not; corrective instruction if needed; whether student human signoff remains pending. **DO NOT advance automatically. STOP — AWAIT HUMAN GATE APPROVAL.**
~~~~

### Scientific gate G4 — Single-run integration

~~~~text
# AdaptiveHealth Gate G4 — Single-run integration (EVIDENCE-BASED REVIEW)

This is an individually executable read/execute/review prompt in the SAME repository. Do not implement another task or change SPEC/PLAN. Inspect `git status --short`; read SPEC §§3,18–20 and PLAN §8 gate G4, then inspect the actual source, test fixtures, manifests and outputs.

Entry conditions: G1/G2/G3 pass, T15–T18 complete.
Required SPEC tests: TEST-024/030/031/033/035/036/047 plus G1–G3 regression suites. Locate the actual pytest functions covering each SPEC ID; run focused tests and relevant previously approved regressions. For human-owned TEST-038/049, obtain evidence rather than claiming pytest passed. If a required test does not exist or could not execute, report MISSING/NOT RUN and block the gate.

Independent scientific inspection: Inspect one actually saved smoke manifest and compute exact counts: 9 unique primary estimates, exactly one shared eval split, two train-only fit diagnostics, three population truths, and smoke_only status. Independently recalculate one each of IPW, DR_full and DR_reduced from debug/test fixture inputs. Inject zero e_logged and singular X; verify failed run status and no complete-core marker. A shell exit code of zero is not enough.

PLAN evidence to inspect: One actual balanced saved smoke with nine unique estimates, two train fits, one eval split, config/seed/manifests, and injected-failure artifact.
PLAN pass/fail rule: CLI executes cleanly, outputs replay and roundtrip, no lineage/schema/finite failures; `smoke_only` never tagged complete.
On failure, blocked downstream work: Stop T19–T23 and any B=1000 runs.
Allowed corrective response: Correct minimum path, rerun one-slice/negative test, reconfirm G4 with student before scale.

Procedure: (1) inspect actual code paths and data lineage, not just unit-test names; (2) run every appropriate test and save command/exit code/output; (3) compare relevant mathematical expressions, constants and numerical checks against SPEC; (4) calculate an independent hand/table diagnostic for this gate; (5) check statistical vs deterministic discrepancies, seed provenance and exact data counts as applicable; (6) report PASS/FAIL/REVIEW and affected REQs/TESTs, with no unsupported claims; (7) propose the smallest corrective action; (8) STOP for my explicit gate authorization.

Completion report: gate G4; source revision; tests requested versus executed; actual results and independent numerical evidence; violations/flags; artifact IDs and hashes; pass/fail criteria met or not; corrective instruction if needed; whether student human signoff remains pending. **DO NOT advance automatically. STOP — AWAIT HUMAN GATE APPROVAL.**
~~~~

### Scientific gate G5 — Repeated-simulation validity

~~~~text
# AdaptiveHealth Gate G5 — Repeated-simulation validity (EVIDENCE-BASED REVIEW)

This is an individually executable read/execute/review prompt in the SAME repository. Do not implement another task or change SPEC/PLAN. Inspect `git status --short`; read SPEC §§3,18–20 and PLAN §8 gate G5, then inspect the actual source, test fixtures, manifests and outputs.

Entry conditions: G4 passed; T19–T23 and actual full balanced Level 1 run completed.
Required SPEC tests: TEST-023/025–033/035/036/047/048 and full hard-test suite. Locate the actual pytest functions covering each SPEC ID; run focused tests and relevant previously approved regressions. For human-owned TEST-038/049, obtain evidence rather than claiming pytest passed. If a required test does not exist or could not execute, report MISSING/NOT RUN and block the gate.

Independent scientific inspection: Recompute a sample of complete B=1000 cells directly from estimates.csv and truths.csv. Verify unique b keys 1..1000 for each balanced size, 3000 independent (scenario,n,b) pairs, 27000 estimates, 27 summaries and 6000 OLS fits. Check bias/variance/SD/RMSE/MCSE_bias formulas, 6-MCSE screens, independent-n sqrt(n) IPW SD diagnostic, outcome of ALL anomaly flags, file hashes, canonical clean-run replay and independence/pairing rules. Do not claim DR must win or that changing both n_train/n_eval isolates a causal effect of training size.

PLAN evidence to inspect: 27,000 estimates/27 summaries/6000 fit rows; 3000 replicate keys; B=1000 per cell; MCSE-aware bias and sqrt(n) IPW SD screening; replay diff/manifest hashes.
PLAN pass/fail rule: All hard/count/roundtrip checks pass; every material stochastic flag resolved with record; repeated values reproduced within controlled numerical tolerance.
On failure, blocked downstream work: Stop T24 core figures, scientific interpretation/presentation claims and G6.
Allowed corrective response: Fail run, preserve diagnostics, fix verified defect, version/re-execute affected conditions, regenerate aggregate statistics; do not omit outliers.

Procedure: (1) inspect actual code paths and data lineage, not just unit-test names; (2) run every appropriate test and save command/exit code/output; (3) compare relevant mathematical expressions, constants and numerical checks against SPEC; (4) calculate an independent hand/table diagnostic for this gate; (5) check statistical vs deterministic discrepancies, seed provenance and exact data counts as applicable; (6) report PASS/FAIL/REVIEW and affected REQs/TESTs, with no unsupported claims; (7) propose the smallest corrective action; (8) STOP for my explicit gate authorization.

Completion report: gate G5; source revision; tests requested versus executed; actual results and independent numerical evidence; violations/flags; artifact IDs and hashes; pass/fail criteria met or not; corrective instruction if needed; whether student human signoff remains pending. **DO NOT advance automatically. STOP — AWAIT HUMAN GATE APPROVAL.**
~~~~

### Scientific gate G6 — Scientific results readiness

~~~~text
# AdaptiveHealth Gate G6 — Scientific results readiness (EVIDENCE-BASED REVIEW)

This is an individually executable read/execute/review prompt in the SAME repository. Do not implement another task or change SPEC/PLAN. Inspect `git status --short`; read SPEC §§3,18–20 and PLAN §8 gate G6, then inspect the actual source, test fixtures, manifests and outputs.

Entry conditions: G5 passed; T24 core numeric products and T25 documented limitation/attribution checks complete.
Required SPEC tests: TEST-034/037/039/045; reconciled G5 validation.json; optional TEST-040–044 for any feature claimed. Locate the actual pytest functions covering each SPEC ID; run focused tests and relevant previously approved regressions. For human-owned TEST-038/049, obtain evidence rather than claiming pytest passed. If a required test does not exist or could not execute, report MISSING/NOT RUN and block the gate.

Independent scientific inspection: Independently verify every plotted data series against all appropriate summaries.csv keys, then select at least three distinct policy/estimator/n points and check the displayed RMSE and bias±MCSE. Inspect exact axis labels, minutes units, uncertainty label, documented scope limitations and AI attribution record. Ensure core-only results have no unequal-logging comparison figure; any conditional results asserted complete must have passed their own TEST-040–044.

PLAN evidence to inspect: Exactly 27 core summary cells and two figures with data/units/MCSE labels checked against CSV; README notes joint n scaling, simulation limits and no guaranteed DR dominance.
PLAN pass/fail rule: No figure/table mismatch or unsupported claim; conditional Level 3 plot only if full 54-row extension passed; all reported conditional outputs tested.
On failure, blocked downstream work: Stop final presentation claims and report interpretation about affected findings.
Allowed corrective response: Regenerate chart/table from validated data, correct labels, remove unsupported optional feature/claim; re-review after any numeric rerun.

Procedure: (1) inspect actual code paths and data lineage, not just unit-test names; (2) run every appropriate test and save command/exit code/output; (3) compare relevant mathematical expressions, constants and numerical checks against SPEC; (4) calculate an independent hand/table diagnostic for this gate; (5) check statistical vs deterministic discrepancies, seed provenance and exact data counts as applicable; (6) report PASS/FAIL/REVIEW and affected REQs/TESTs, with no unsupported claims; (7) propose the smallest corrective action; (8) STOP for my explicit gate authorization.

Completion report: gate G6; source revision; tests requested versus executed; actual results and independent numerical evidence; violations/flags; artifact IDs and hashes; pass/fail criteria met or not; corrective instruction if needed; whether student human signoff remains pending. **DO NOT advance automatically. STOP — AWAIT HUMAN GATE APPROVAL.**
~~~~

### Scientific gate G7 — Deliverable readiness

~~~~text
# AdaptiveHealth Gate G7 — Deliverable readiness (EVIDENCE-BASED REVIEW)

This is an individually executable read/execute/review prompt in the SAME repository. Do not implement another task or change SPEC/PLAN. Inspect `git status --short`; read SPEC §§3,18–20 and PLAN §8 gate G7, then inspect the actual source, test fixtures, manifests and outputs.

Entry conditions: G5/G6 passed; T26–T28 complete and student has verified course instructions.
Required SPEC tests: TEST-037/038/039/049 and final read-only environment/file hashes and submission checklist. Locate the actual pytest functions covering each SPEC ID; run focused tests and relevant previously approved regressions. For human-owned TEST-038/049, obtain evidence rather than claiming pytest passed. If a required test does not exist or could not execute, report MISSING/NOT RUN and block the gate.

Independent scientific inspection: Verify the actual code/install/replay/manifest/figures against G5/G6 records, then ask the student for dated source evidence of presentation instructions, their independently authored report and any actual upload/submission receipts. Distinguish completed code from course submission; never infer TEST-038/049 completion from the presence of an outline or generated technical files. No student signoff or receipt means G7 PENDING/BLOCKED, not PASS.

PLAN evidence to inspect: Working code repo and reproducible run, course-homepage verification for Dec 9 (or corrected date), student-authored presentation/report, citations, actual upload/receipt.
PLAN pass/fail rule: Student verifies every required deliverable, authorship and source of figures/claims; authoritative submission confirmation recorded before Dec 15 11:59 PM ET.
On failure, blocked downstream work: Stop assertion of project completion/submission; correct administrative deficiency before deadline.
Allowed corrective response: Prioritize missing required human work or upload, avoid optional programming and re-run final checksum/receipt checks.

Procedure: (1) inspect actual code paths and data lineage, not just unit-test names; (2) run every appropriate test and save command/exit code/output; (3) compare relevant mathematical expressions, constants and numerical checks against SPEC; (4) calculate an independent hand/table diagnostic for this gate; (5) check statistical vs deterministic discrepancies, seed provenance and exact data counts as applicable; (6) report PASS/FAIL/REVIEW and affected REQs/TESTs, with no unsupported claims; (7) propose the smallest corrective action; (8) STOP for my explicit gate authorization.

Completion report: gate G7; source revision; tests requested versus executed; actual results and independent numerical evidence; violations/flags; artifact IDs and hashes; pass/fail criteria met or not; corrective instruction if needed; whether student human signoff remains pending. **DO NOT advance automatically. STOP — AWAIT HUMAN GATE APPROVAL.**
~~~~

### Conditional scientific gate — G5 extension (Level 3 only)

~~~~text
# AdaptiveHealth G5-extension — Unequal-logging full-grid verification

Run ONLY after G5-approved balanced Level 1, conditional T34, and the student's prior Level 3 scope decision. Read SPEC §§6,13,16,18–20, PLAN §8 G5 and T34. Check `git status --short`. Independently inspect unequal randomization code and enumerate (C2,A,e_logged) as (0,0,.8),(0,1,.2),(1,0,.2),(1,1,.8). Execute TEST-006, TEST-007, TEST-040, TEST-023, TEST-025–033, TEST-035, TEST-036, TEST-047, TEST-048 as applicable to BOTH scenarios, plus mandatory exact and regression tests. Check that no core dataset was silently overwritten or mixed; 6000 complete scenario-size replications, 54000 primary estimates, 54 summaries, 12000 fit diagnostics, and independent scenario streams are required for completion. Review all stochastic anomalies rather than assuming the unequal run should improve accuracy for every policy. Report actual commands, row counts, math/lineage checks, hashes, review flags, omissions and PASS/FAIL/PENDING decision. If any enabled condition is incomplete, preserve an honestly labeled core-only result and do not authorize T35. STOP for student approval.
~~~~

## 8. Integration, execution and reproducibility verification prompts

The following are reusable read/verify prompts, **not replacements for T17–T25** or authorization to run unrelated tasks. Use the complete final run only when the specified prior gate and task are authorized. Every prompt ends with a stop condition.

### Verification V1 — End-to-end smoke and provenance

~~~~text
# AdaptiveHealth V1 — End-to-end smoke and provenance check
Read SPEC §§12–19 and PLAN T15–T18; verify G1/G3/G2 have passed and the student approved T17/T18. Inspect repo status and locate tested config/CLI. In a separate unused smoke output directory, run the documented smoke CLI, then inspect actual truths.csv, estimates.csv, fit_diagnostics.csv, config_resolved.json, run_manifest.json and validation.json. Verify 3 policies × 3 estimators = 9 records, two fit records, single shared eval split, source-linked 16/19/19.5 truths, valid known e and no eval reward leakage. Independently recalculate at least one hand IPW and DR fixture and check manifest status smoke_only. Report commands/exit codes, file hashes and every discrepancy. Do not run full B=1000, modify science or declare complete_core. STOP for review.
~~~~

### Verification V2 — Clean-environment reproduction

~~~~text
# AdaptiveHealth V2 — Clean environment and numerical replay
Read SPEC §18.3–18.4, PLAN T01/T23 and gate G5. Check repository git status first; do not overwrite an existing venv or run directory. Create a distinct fresh virtual environment using documented, pinned dependencies; record actual Python/NumPy/BLAS environment, import/test results and any lock resolution failure. Run the precise documented smoke/replay command into a NEW run ID. Recreate at least one train and eval split from the recorded (base_seed,spawn_key), compare canonical arrays and selected estimate rows with the source run. Compare numeric CSV/JSON data after excluding timestamps/experiment IDs; apply SPEC tolerances across differing platforms, not an invented universal bitwise guarantee. Check output hashes and filenames. If time/compute permits and separately authorized, replay full B=1000 balanced grid in a distinct output directory. Report exactly what was and was not reproduced and why; do not certify incomplete reproducibility. STOP for review.
~~~~

### Verification V3 — Statistical sanity and adversarial audit

~~~~text
# AdaptiveHealth V3 — Statistical sanity check
Read SPEC §§5–14,18.4,19 and all active G1–G5 records. Inspect the source math for μ, beta shapes/moments, policy target actions, logger e_logged (especially A=0), OLS matrices/interaction recomputation, train/eval separation, IPW and DR score terms, and analytic fixed truth joins. Execute exact toy tests, validation-only N=100000 context/action/reward screens and the complete B=1000 |bias|/mcse_bias and sqrt(n)*IPW-SD screens where full outputs exist. List all actual numerical Z scores, threshold formulas, anomalous cells and seed lineages. State which discrepancies are confirmed bugs, which are stochastic deviations requiring review and which are expected finite-sample behavior. Do not change seeds, omit outliers, clip results or force DR to beat IPW. STOP for student statistical review.
~~~~

### Verification V4 — Primary results generation and table/figure audit

~~~~text
# AdaptiveHealth V4 — Rebuild and audit numeric results
After approved G5 and T24, inspect run_manifest.json and validate that estimates.csv is the final 27000-row core output and summaries.csv contains 27 uniquely keyed true/estimator/policy/n cells. Independently recalculate selected cell bias, ddof=1 SD/variance, ddof=0 RMSE, SD/sqrt(1000) MCSE_bias and the RMSE decomposition from the raw estimates. Using the approved output renderer only, regenerate rmse_by_n.png and bias_with_mcse.png from validated summaries into a separate safe location. Audit labels, axes, minutes, MCSE annotation, zero line, point-to-cell mappings and absence of any unrun unequal comparison. Return file/manifest references, actual commands/counts, errors and a human verification checklist; do not add scientific prose, extra visualizations or invented numbers. STOP.
~~~~

### Verification V5 — Documentation and scope compliance

~~~~text
# AdaptiveHealth V5 — README, dependency and scope audit
Read SPEC §§1–3,7,14,18,21–24 and PLAN T25. Inspect the current README commands in a clean environment (where safe), actual dependency lock, immutable config/seed mapping and provenance, and compare all documented output definitions and limitations against source/validated artifacts. Search source, test and CLI exports for forbidden learned policy, RQ1 evaluation, direct-method/estimated-propensity/cross-fit/self-normalized estimators, result clipping, dashboard or real-patient pipeline. Verify README identifies synthetic one-step data, fixed truth, correct known logging, jointly scaled n_train/n_eval, and no universal DR or real-world efficacy claims. Audit actual AI_USE_LOG.md entries without inventing tool use and request the student to approve attribution. Report omissions and smallest corrective doc-only changes; do not write report prose. STOP.
~~~~

### Verification V6 — Academic integrity and attribution

~~~~text
# AdaptiveHealth V6 — Academic-integrity evidence audit
Read FEEDBACK_INTEGRATION.md, INTERVIEW_DECISIONS.md §13, SPEC §23 and PLAN §§16–17. Inspect AI_USE_LOG.md and technical files for actual AI tools, dates, roles, code/slide assistance, human tests and attribution records. Prepare a bullet-only inventory of citations/claims requiring student confirmation; do not generate a submission-ready AI-use sentence or term-project report paragraph. If the student provides their own draft, supply only factual consistency checks or line-specific feedback without replacement prose. TEST-038 and TEST-049 require human confirmation; do not mark passed from an internal log alone. State known versus unverified evidence and request signoff. STOP.
~~~~

### Verification V7 — Final repository readiness (pre-human submission)

~~~~text
# AdaptiveHealth V7 — Read-only final repository readiness
Review SPEC §§19–24 and PLAN §§8,15–19, confirmed T01–T28 completion/gate reports, full final run manifests and student-authorized optional scope decisions. Check git status, package install, pytest outcomes, exact core counts, truth/score/lineage and repeated-metric validation, file hashes, figures, README, AI ledger and missing artifacts. Recheck regression and reproducibility after any last code change; do not modify science or commit automatically. Present a requirements-by-requirements and tasks-by-task evidence matrix (M vs enabled C vs deferred C) with TRUE run/test links, not guesses. Identify student-only report/presentation/course-site/upload obligations as PENDING until evidence is supplied. Return READY FOR STUDENT SUBMISSION REVIEW / BLOCKED, not 'submitted'. STOP.
~~~~

## 9. Failure recovery prompts

### Recovery A — Failed implementation or test

~~~~text
# AdaptiveHealth Recovery A — Minimal correction for the failed authorized task
Read SPEC.md, PLAN.md and the active task's exact REQ/TEST IDs; inspect `git status --short` and preserve user work. Reproduce the named failure with the original command, seed, fixture and environment; record actual exit code and diagnostic. Compare expected versus observed values at the smallest failing function/boundary, identify the minimal probable root cause, and propose a narrow fix before editing. Correct ONLY the affected implementation/tests without scientific changes or unrelated formatting. Reexecute the failing test, nearby negative fixtures and regression tests/gates impacted by the edit. If previously produced scientific results may be invalid, flag those run IDs for versioned rerun rather than mutating CSVs. Report cause, diff, actual test commands/results, open risks and new gate status. If unresolved, mark BLOCKED rather than claiming success. STOP for review.
~~~~

### Recovery B — Statistical discrepancy

~~~~text
# AdaptiveHealth Recovery B — Investigate numerical or statistical discrepancy
Read SPEC §§5–14,18.4,19 and PLAN relevant gate; inspect existing logs, numeric rows and seed lineage. State observed discrepancy quantitatively with policy/estimator/scenario/n/b and the relevant truth (never=16, always=19, available=19.5). Reconstruct from SPEC the exact μ, beta moments, target π, e1/e_logged, OLS full/reduced, IPW n-denominator, DR target plug-in and LOGGED-action residual, and B-denominator metrics. Independently compute a minimal hand/deterministic example and trace every affected row and joined truth, especially e_logged when A=0 and per-policy population V. Verify the nuisance fit consumed only train, never eval rewards or oracle μ; check action interactions, unique stream keys and common evaluation data. Distinguish a deterministic bug, reproducible numerical effect, plausible finite-sample variation and a six-SE screen requiring review. Do not tune seeds, discard outliers, change DGP, clip estimates or claim DR ought to win. Propose the smallest justified correction or unresolved review, report actual diagnostics and affected outputs, and STOP for student approval.
~~~~

### Recovery C — Specification conflict or scope drift

~~~~text
# AdaptiveHealth Recovery C — SPEC/PLAN conflict or scope drift
STOP implementation of the affected task and inspect `git status --short` without modifying code. Quote only the short, specific conflicting passages with exact SPEC/PLAN section, REQ/TEST/TID, and if necessary DEC/FB IDs. Distinguish a genuine methodological conflict, a provisional Phase 1 statement superseded by frozen DEC-001–031, an engineering implementation detail, an administrative unknown, and a confirmed software defect. Explain which downstream gates/results are affected; identify the smallest alternative resolutions without selecting a new scientific design. Do not edit SPEC/PLAN, add a learned policy, alter coefficients, introduce new estimators or reinterpret Level 2/3 as required. Ask the student to authorize a documented amendment if scientific scope must change; otherwise propose a contract-faithful minimal bug fix. Return BLOCKED with a one-decision question and STOP.
~~~~

## 10. Independent ChatGPT implementation-review prompt

Use this in a **separate ChatGPT conversation** after a Claude Code task or scientific gate. Attach/provide the relevant SPEC.md and PLAN.md sections (or full documents), the task prompt, actual diff, test console output, changed file snippets, run manifest and Claude completion report. **Claude's own success claim is not independent verification.**

~~~~text
# Independent AdaptiveHealth implementation review (ChatGPT)
Act as an independent statistical software reviewer. Use the attached SPEC.md v1.0.0, PLAN.md, current TID/Gate instructions, actual source diff and observed test outputs as evidence. First identify what evidence is missing; do not infer tests passed because Claude said so. Check exact task/dependencies and approved scope, DGP, e_logged, policy/truth alignment, train/eval separation, OLS feature order/solver, IPW/DR equations, RNG streams, B=1000 summary denominators, results provenance and academic-integrity limits WHERE RELEVANT TO THIS TASK. Make at least one independent numerical/math check for high-risk methods. Distinguish a hard scientific defect from a stochastic flag needing triage and a nonblocking stylistic issue.

Return exactly one verdict: **APPROVE**, **REVISE**, or **BLOCKED**.
- APPROVE only if required evidence and acceptance criteria are satisfied, with no unreviewed hard defect; a separate human gate signoff still applies.
- REVISE if narrowly fixable discrepancies are verified; identify one smallest corrective instruction, files/tests to rerun and whether any results need regeneration.
- BLOCKED if essential sources, evidence, human approval, or methodological decisions are missing or contradictory; do not guess or invent an amendment.

Report: TID/gate; verdict and reasons with SPEC/PLAN ID citations; test evidence actually checked and absent; one independent statistical calculation/diagnostic if applicable; required action; next eligible task (or NONE). Do not write final-report prose or claim independent code execution that you did not perform. STOP.
~~~~

## 11. Final deliverable verification prompt (after T28; read-only)

~~~~text
# Claude Code FINAL completion verification — AdaptiveHealth RQ2-only

Read SPEC.md v1.0.0 completely (especially REQ-001–036 and TEST-001–049), PLAN.md completely (T01–T35 and gates G1–G7), INTERVIEW_DECISIONS.md and current approved course constraints. First inspect git status and currently accessible files. Do not implement another task, change experiment configuration, overwrite results, auto-commit/push or fabricate a submission receipt.

Perform these checks against ACTUAL repository/test/manifests/source and report evidence for each:
1. Every SPEC mandatory requirement REQ-001–029 and REQ-035/036, and enabled conditional REQ-030–034: exact pass/fail/not-run references, files, tests and gate status; label disabled options DEFERRED, not failed.
2. Every mandatory PLAN task T01–T28 and every enabled optional T29–T35: dependency completion, actual diff/run/test/approval evidence. T26–T28 remain human-owned; do not treat Claude-created checklists as human completion.
3. G1, G3, G2, G4, G5, G6, G7 evidence: exact formula/moment/rank checks, propensity correctness, truth and evaluator separation, simulated anomaly review, and human gate approvals; include G5-extension if Level 3 is claimed.
4. Formula check: μ=10+.1C1+4C2+2C3+A(-2+8C2+2C3); beta scale 60/concentration 20; target actions 0,1,C2; analytic policy truths 16/19/19.5; e_logged probability of actual observed action; ordinary unnormalized IPW and DR target plug-in plus observed-action residual.
5. Models/data: full/reduced OLS 7/5 ordered columns, independent per-replication train-only fits, counterfactual interactions rebuilt, shared within-replication eval, no evaluation reward nuisance fitting, no propensity learner, clipping, DM, learned policy or scope drift.
6. Repeated simulation: balanced final n=500,1000,2000, B=1000 each; 3000 independent replication pairs, 27000 unique estimates, 27 summaries, 6000 fit records; correct bias, B-1 variance/SD, B RMSE, SD/sqrt(B) MCSE_bias and analytic truth joins; real statistical sanity and full failure accounting. If Level 3 complete, verify 54000/54/12000 and independent scenarios.
7. Reproducibility: fresh environment using documented pinned lock, observed Python/NumPy/BLAS, exact config/base_seed 8302026 or documented explicit run seed, SPEC streams_v1, split/replication lineage, new-run replay, canonical floating comparisons, manifest/file SHA-256 and execution instructions. State what was actually replayed.
8. Results: truths.csv, estimates.csv, summaries.csv, fit_diagnostics.csv, validation.json, config_resolved.json, run_manifest.json, accurate summary table and two required figures; only add third comparison after complete approved Level 3. Verify numerical source-to-plot agreement and units.
9. README, scope limitations and AI_USE_LOG.md: validated commands, versioned provenance, synthetic short-term decision caveats, joint scaling of train/eval n, no universal DR/real-world claims, accurate AI tool references and human review.
10. Student-only responsibilities: independent report prose, slide preparation/presentation, verified authoritative course homepage/Canvas details, AI-use disclosure, deadline and actual submitted files/receipts. Mark UNVERIFIED/INCOMPLETE absent human-supplied evidence; do NOT manufacture it.

For each item, return an evidence table with status PASS/FAIL/DEFERRED/NOT VERIFIED, SPEC REQ/TEST, PLAN TID/gate, concrete file/line or manifest key, command/actual observed result and required next step. Clearly identify any incomplete task or untriaged stochastic anomaly; an attempted task is NOT sufficient evidence of completion. Conclude **READY FOR STUDENT FINAL REVIEW** only when mandatory science, results and technical delivery are evidenced; conclude **COURSE SUBMISSION VERIFIED** only if the student supplies real human/receipt evidence. Otherwise conclude **BLOCKED** or **CONDITIONALLY READY** and specify exact gaps. Do not write report-ready sentences. STOP — AWAIT FINAL HUMAN SIGNOFF.
~~~~

## 12. Final human approval and review checklist

Use these checkpoints personally; check a box only after you have viewed **the actual evidence**. An unchecked human-only action is not an automatic Claude task failure but does block course completion where required.

- [ ] Planning inputs are copied to the Claude Code repository; SPEC v1.0.0 and PLAN match the approved Phase 2 design.
- [ ] Initial audit found no unapproved repo drift, overwritten work or mystery scientific results; persistent CLAUDE.md was reviewed and installed without erasing existing instructions.
- [ ] At each T01–T28: inspected diff, files and actual test/command results; personally approved the task before authorizing another.
- [ ] G1: checked μ/τ/beta moments, distributions, action probabilities, strict reward support, RNG lineage, seeded screens and role-specific batches.
- [ ] G3: independently recomputed never=16, always=19, available=19.5 and contrast truths; inspected policy-specific truth joins.
- [ ] G2: hand-checked unnormalized IPW and both DR scores, e_logged under A=0, 7/5 feature order, counterfactual interactions, rank policy and eval-reward perturbation.
- [ ] G4: exercised saved nine-row smoke and observed injected-failure status; no smoke data are passed off as final.
- [ ] G5: independently checked final 3000 replication keys, 27000 estimates, 27 summaries and 6000 fits; verified sample independence, repeatability, formula/metric denominators and all anomaly dispositions.
- [ ] G6: compared multiple plotted points with summaries.csv, checked units and MCSE labels; no unsupported statistics or clinical claims.
- [ ] G7: reran clean documented commands, reviewed hashes/version provenance, README, AI contribution log and all mandatory presentation/report/submission materials.
- [ ] If any Level 2/3 task was enabled: validated TEST-040–044 applicable to it, recorded permission/feasibility and marked unavailable outputs absent.
- [ ] Confirmed current class-homepage/Canvas presentation and submission logistics rather than relying only on the provisional Dec 9 date; confirmed final deadline and format.
- [ ] Authored every submitted final-report sentence/paragraph independently; checked equations/numerical statements and scientific interpretations against real artifacts.
- [ ] Verified and approved required AI attribution, course/group-work rules if relevant, slides, final project submission and actual receipt(s); did not rely on Claude's self-report.

## 13. Academic-integrity and safety boundaries

- AI code generation/debugging, tests, technical documentation, results tables/figures, slide-support assets and outlines are allowed within course rules, subject to verification and attribution. Claude Code must never supply final-report prose to paste into the submitted term project.
- Instructor feedback recommends focusing on RQ2 and confirms that a documented code repo suffices; it does not constitute instructor approval of every chosen numeric DGP parameter or a claim that RQ1 is prohibited by the instructor. RQ1 is excluded by the **student's own frozen decision**.
- No real HeartSteps data, patient study, long-term clinical intervention or deployment is being simulated here. Avoid causal/clinical/external-validity claims not supported by the one-step synthetic randomized DGP.
- Treat test runs, quantitative output, source citations, AI-use entries, student author attestations and submission receipts as evidence-dependent; never fabricate missing evidence.
- For any unknown current course instruction, require student verification; don't silently replace primary sources with a derived course guide.

## 14. Phase 5 quality-control audit and completion assessment

**Prompt-generation audit (not software validation):** This document contains exactly **35 individually copyable primary task prompts** matching PLAN T01–T35, with their original objectives, REQ and TEST references, task-specific source paths, dependencies, statistical safeguards, testing, acceptance, review reports and STOP conditions. It also contains the read-only initial setup audit, persistent CLAUDE.md text, separate G1/G3/G2/G4/G5/G6/G7 and conditional G5-extension gate prompts, reusable integration/reproducibility checks, three recovery prompts, independent ChatGPT review, final verification and student checklist. T26/T27/T28 remain correctly human-owned; optional Level 2/3 tasks are **not** newly mandatory. No AdaptiveHealth code, datasets, figures or simulated findings were created in Phase 5.

**Assessment: CONDITIONALLY READY.** The scientific planning documents provide a complete, nonconflicting mandatory RQ2-only Level 1 implementation contract. Optional T32 has an unresolved estimator-pair/orientation/uncertainty-method detail and must be deferred or explicitly clarified before implementation; this does not block Level 1. Start with the repository audit, then T01 after human authorization. Conditions during implementation: actual environment and runtime testing, evidence-based gate approvals, a valid complete Level 1 experiment and student verification of current course logistics/AI disclosure. Optional Levels 2/3 are deferrable and must not hold up a correct core. **Nothing in this prompt file asserts that the experiment has already been implemented or validated.**
