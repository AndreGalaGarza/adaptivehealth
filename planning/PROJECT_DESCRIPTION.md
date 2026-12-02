**Owner-authorized execution amendment — 2026-12-01 (controlling):** The owner confirms G1–G7 personal approval gates were internal planning choices and revokes their use as execution prerequisites, including mandatory signatures, independent human hand calculations, and approval questionnaires. Historical gate wording and records below are retained for traceability and are superseded to that extent. G1–G7 now name technical validation milestones only: their substantive deterministic, provenance, reproducibility and statistically justified checks remain required, with documented triage of stochastic anomalies. Agents may conduct and record technical reviews without claiming human approval. Tutored IPW/DR calculations retain their truthful attribution and automated fixture evidence. TEST-015 actual output-row exclusion remains due at T15; TEST-022 actual run-context failure logging remains due before the T17 saved smoke; both require independent technical verification at T18. No unexecuted check is passed. Optional T29–T35 remain out of scope absent explicit authorization. Preserve genuinely applicable course requirements, truthful AI attribution, and student authorship and interpretation of the final report. This amendment changes no scientific design or final scientific acceptance criterion. See `evidence/owner-execution-amendment-2026-12-01.md`.

# AdaptiveHealth — Phase 1: Project Description

**Status:** Provisional planning description, pending Phase 2 methodological decisions. **Prepared:** November 21, 2026. **Not for direct submission as final-report prose.**

## Project identity

- **Title:** AdaptiveHealth: Offline Policy Learning for Personalized Mobile-Health Interventions (original approved title; retain unless student elects a narrower RQ2-oriented title).
- **Course:** BIOSTAT 830, Fall 2026.
- **Scientific setting:** Independently simulated mobile-health decision points inspired by the HeartSteps setting; not real participants, not a longitudinal MRT analysis.
- **Primary focus following instructor guidance:** Offline policy-value estimation and accuracy of inverse propensity weighting (IPW) and doubly robust (DR) estimators.
- **Project form:** Reproducible, working, reasonably documented code repository with statistical experiments, figures/tables, presentation, and student-authored final report. No user-facing application required.

## Research questions and priority

**RQ2 — PRIMARY (verbatim from approved proposal):** “How accurately do IPW and DR estimate policy values using simulated randomized intervention data?”

**RQ1 — ORIGINAL, DEPRIORITIZED (verbatim from approved proposal):** “Does a contextual-bandit policy learned through regularized reward regression achieve higher expected next-hour activity than fixed and rule-based intervention policies?”

- Instructor: “RQ2 if you only choose one”; “Just focus on RQ2 if possible.” These are recommendations to narrow, not categorical bans on RQ1.
- Phase 1 working interpretation: prioritize rigorous RQ2 analysis. Policy learning may be a secondary example or deferred; decide during Phase 2.

## Scientific motivation and statistical task

- Decision context \(C\): recent activity, exercise opportunity/availability, and time of day.
- Intervention \(A\): binary, send reminder or do not send reminder.
- Proximal reward \(R\): next-hour physical-activity minutes.
- Logged behavior: randomized interventions with stated initial assignment probabilities \(P(A=0\mid C)=P(A=1\mid C)=0.5\).
- Target: expected next-hour reward under a specified candidate policy \(\pi\), and accuracy/variability of estimators based on randomized logged data.
- Four distinct scientific objects: (1) policy-learning performance, (2) simulator-defined true policy values, (3) IPW/DR estimated policy values, (4) bias/variance of estimators across replications.

## Original proposal commitments

| Element | Original commitment | Phase 1 treatment |
|---|---|---|
| Data | Independent synthetic decision points; three context variables; binary randomized reminders; context-varying reward | Retain |
| Policy classes | Fixed, rule-based, and regularized reward-regression learned policy | Retain as original design; narrow actual targets in Phase 2 |
| Evaluation separation | Separate training and evaluation samples | Protect if any policy/nuisance fitting occurs |
| True values | Calculable from known simulation mechanism | Essential for RQ2 |
| Estimators | IPW and DR | Essential |
| Repetitions | Repeated datasets; estimator bias and variance | Essential |
| Scientific claims | Short-term synthetic outcomes only; no real-world or long-term efficacy inference | Essential limitation |

## Minimum viable scientific contribution (recommended, not all instructor-mandated)

1. **One transparent synthetic DGP:** independent contexts, known binary randomization, plausible context/action-dependent rewards; parameters and distributions remain unspecified until Phase 2.
2. **A small prespecified policy set:** enough to demonstrate off-policy evaluation without requiring a large policy-search study. Whether to include a learned policy remains open.
3. **Reliable ground truth:** true value of each evaluated policy under the same DGP, analytically or by validated high-precision reference computation.
4. **Correct IPW and DR implementations:** use logged propensities, explicit nuisance-model fitting rules, and evaluation data not improperly reused for training.
5. **Repeated independent simulations:** compare estimates against the corresponding true values and summarize empirical bias and variance with reproducible settings.
6. **Transparent outputs:** tables/figures for true versus estimated policy values and estimator error, plus documented assumptions and limitations.

These six elements define a *proposed* RQ2-centered MVP, not a claim that the instructor specified their exact design.

## Scope boundaries

**In scope:** simulated mobile-health context and rewards; known randomized logging; a small set of target policies; true policy values; IPW/DR estimation; repeated simulation; statistical validation; documented reproducible code; presentation; student-written report.

**Deferred or conditional:** full RQ1 learned-versus-baseline policy comparison; regularized learned-policy demonstration; additional sample-size scenarios, only if they add clear value after core RQ2 results.

**Out of MVP:** deep RL, extra bandit algorithms, live mobile intervention delivery, real-patient deployment, complex UI, broad hyperparameter sweeps, extensive sensitivity analyses.

## Scientific interpretation boundaries

- The estimand is expected *next-hour* activity under a synthetic policy, not a long-term clinical benefit.
- Randomization and known propensities support identification within the defined simulated experiment; they do not establish external validity.
- A learned policy's true value can vary across training replicates; estimator error must be computed relative to the correct replicate-specific target.
- DR is not guaranteed to outperform IPW in every finite-sample configuration. No directional result is assumed.
- No experimental results have yet been produced or claimed.

## Phase 2 decision queue (do not resolve here)

**Critical:** Define the target policy set and whether a learned policy is included; specify context/reward DGP and plausible reward range; select reliable true-value computation; establish leakage-free training/nuisance/evaluation roles.

**Important:** Choose replication and sample-size budget, evaluation metrics and Monte Carlo uncertainty reporting, known-vs-estimated propensity treatment, and any secondary RQ1 comparison. Verify presentation slot and submission logistics separately.

**Minor:** Repo layout, plotting/test packages, environment management, figure style.

## Deliverables and timeline context

- **Code:** Functioning, reasonably documented repository (instructor clarification).
- **Presentation:** AI assistance with slides allowed; instructor said presentation “should be dec 9,” subject to class homepage confirmation.
- **Report:** Independently authored student prose; cite AI technologies used; verify all scientific conclusions.
- **Final due:** December 15, 2026, 11:59 PM ET (course guide).
- **Internal checkpoints from earlier AI plan:** first complete experiment November 29; experiment freeze December 5. These are adjustable internal targets, not course requirements.

## Evidence hierarchy and project governance

1. Actual instructor email and current course requirements control permissions, deliverables, and preferred focus.
2. Original approved proposal establishes the original scientific commitments.
3. Prior AI planning guides inform implementation tradeoffs but do not confer instructor approval.
4. `FEEDBACK_INTEGRATION.md` records exact instructor quotations, distinctions, and methodological concerns.
5. Phase 2 will resolve open scientific design choices; Phase 3 will turn those decisions into a precise specification.

**Phase 1 exit:** Project purpose, RQ2 priority, scope boundaries, scientific objects, constraints, and decision queue documented. **No SPEC.md, PLAN.md, code, or final-report prose generated.**
