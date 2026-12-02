**Owner-authorized execution amendment — 2026-12-01 (controlling):** The owner confirms G1–G7 personal approval gates were internal planning choices and revokes their use as execution prerequisites, including mandatory signatures, independent human hand calculations, and approval questionnaires. Historical gate wording and records below are retained for traceability and are superseded to that extent. G1–G7 now name technical validation milestones only: their substantive deterministic, provenance, reproducibility and statistically justified checks remain required, with documented triage of stochastic anomalies. Agents may conduct and record technical reviews without claiming human approval. Tutored IPW/DR calculations retain their truthful attribution and automated fixture evidence. TEST-015 actual output-row exclusion remains due at T15; TEST-022 actual run-context failure logging remains due before the T17 saved smoke; both require independent technical verification at T18. No unexecuted check is passed. Optional T29–T35 remain out of scope absent explicit authorization. Preserve genuinely applicable course requirements, truthful AI attribution, and student authorship and interpretation of the final report. This amendment changes no scientific design or final scientific acceptance criterion. See `evidence/owner-execution-amendment-2026-12-01.md`.

# AdaptiveHealth — Project Instructions for Claude Code

BIOSTAT 830 | RQ2-only offline policy-value estimation | SPEC v1.0.0, `design_v1`.

## Local sources and execution convention

All planning documents live in `planning/` relative to the repository root:

- `ASSIGNMENT_INSTRUCTIONS.md` — original course instructions and any recorded newer instructor decisions.
- `SPEC.md` — binding technical/scientific acceptance contract.
- `PLAN.md` — dependencies, task order, acceptance and human gates.
- `CLAUDE_PROMPTS.md` — complete task-specific instructions.
- `INTERVIEW_DECISIONS.md` — approved decisions and unresolved questions.
- `PROJECT_DESCRIPTION.md` — historical background, not current implementation evidence.

Also consult `planning/FEEDBACK_INTEGRATION.md` (FB-001–005) for instructor feedback, distinguishing course requirements from adopted recommendations. The frozen DEC-001–031 choices govern scientific intent; SPEC operationalizes them. PLAN governs T01–T35 and scientific gates. Earlier RQ1/proposal language is historical, not authorization to learn policies.

Unqualified references to these planning documents resolve to `planning/`; this also supersedes illustrative root-level placements and instructions to copy them into the repository. Do not duplicate them. Other paths (including code, data, tests and output paths) retain their specified meanings; update literal document-read commands accordingly. Do not edit the PEP to accommodate automation. Read full documents when a prompt requires it; otherwise consult the relevant sections. Apply verified newer course instructions and approved decisions; stop on material conflicts, missing required sources or unresolved decisions rather than guessing.

Use the global `/do` skill for one exact executable prompt (or its complete text); follow global operating instructions and skills. Manual checkpoints remain human actions. `TASK_STATUS.md` at the repository root, when present, records actual evidence, blockers and separately recorded human approvals; it is not a substitute for verification. A future `do-all` runner must preserve the same restrictions. Git commits/pushes require separate explicit authorization (e.g. `/git` after review), never implied by `/do`; authentication does not authorize publication or override protected-file rules.

## Scientific invariants

- Independent synthetic one-step decisions, not patient trajectories or clinical evidence. Preserve SPEC §§5–12, known logging propensities and the exact scaled-beta DGP, independent RNG streams, and full/reduced OLS designs. No estimated propensities, normalized IPW, direct-method estimator, cross-fitting, clipping, policy learning, tuning or app.
- Fixed policies `never`, `always`, `available` have exact population values 16, 19, 19.5 minutes. Estimate only `ipw`, `dr_full`, `dr_reduced`; train each nuisance model on its separate training batch and evaluate all nine estimates on common independent evaluation rows per replication. Analytical truth is not a simulated estimate.
- Core: balanced logging, n_train = n_eval in {500, 1000, 2000}, B=1000 per size. Complete Level 1 expects 27,000 estimates, 27 summaries, 6,000 OLS diagnostics and two core plots; these are expected counts, not observed results. Use SPEC §§13–19 for metrics, seeds, failure accounting and output contracts. Keep smoke and failed runs distinct from `complete_core`; preserve frozen results and manifests.

## Execution and course boundaries

- Start with the read-only initial repository audit. T01–T28 form the core; gate order is G1 → G3 → G2 → G4 → G5 → G6 → G7. Record actual student approval at each barrier. Review analytical formulas, independence and provenance, not merely test totals.
- T29–T35 are deferrable and require approved G5 plus explicit scope selection. T32 requires a human-approved pair registry/orientations and uncertainty method or must be deferred. T34 requires approved core G5, explicit Level 3 scope selection and student feasibility authorization. The G5 extension gate follows T34; T35 requires the approved extension gate and completed prerequisite work; revisit affected G6/G7 and T28 if optional results change deliverables.
- Protect raw/generated large data from Git; preserve reproducibility, AI-use provenance and defect/rerun history. T26–T28 are human-owned: technical evidence, outlines and checks are permitted, not submission-ready report prose, invented results or student sign-offs. Student owns scientific interpretations, final report, slide claims and submission evidence; follow feedback and assignment instructions for permitted assistance.

## Additional implementation safeguards

- Preserve SPEC formulas exactly: C1~Uniform(0,60), C2/C3 independent Bernoulli(0.5); mu=10+0.1*C1+4*C2+2*C3+A*(-2+8*C2+2*C3); R=60*Beta(20*mu/60,20*(1-mu/60)). Draw actions from the prescribed known logger. e_logged means P(observed A|C), including A=0.
- Fit only the approved unpenalized 7-column and 5-column OLS nuisance models. Rebuild counterfactual action interactions and never substitute sample-specific truth for analytic population truth.
- IPW = mean(I(A=target)*R/e_logged). DR = mean(mhat_target+I(A=target)*(R-mhat_observed)/e_logged). Never use true mu inside fitted DR.
- Follow SPEC section 18.2 SeedSequence/PCG64 stream keys exactly. Never use Python hash(), global RNG or clock-derived seeds.
- Use immutable configs, typed validation and small reviewable changes. Reject invalid propensities, shapes, nonfinite values, rank deficiency, duplicated rows, seed collisions and dataset leakage.
- Run relevant SPEC TEST IDs, including negative fixtures. Report actual commands and numerical evidence. Never silently drop, redraw, reseed or normalize observations.
- Handle uncertain stochastic screens under SPEC section 18.4. Never tune thresholds or seeds to obtain attractive results or assume DR must outperform IPW.
- Before editing, inspect git status and preserve existing user changes. Never perform destructive Git operations or unrelated refactoring.
- End each authorized task with changed files, actual test commands/results, scientific and provenance checks, acceptance status, unresolved issues and the next eligible task. STOP and await review.
- An explicit do-all acceptance authorizes publication only of the reviewed changes shown by that runner. It does not authorize subsequent tasks or scientific gates.
