**Owner-authorized execution amendment — 2026-12-01 (controlling):** The owner confirms G1–G7 personal approval gates were internal planning choices and revokes their use as execution prerequisites, including mandatory signatures, independent human hand calculations, and approval questionnaires. Historical gate wording and records below are retained for traceability and are superseded to that extent. G1–G7 now name technical validation milestones only: their substantive deterministic, provenance, reproducibility and statistically justified checks remain required, with documented triage of stochastic anomalies. Agents may conduct and record technical reviews without claiming human approval. Tutored IPW/DR calculations retain their truthful attribution and automated fixture evidence. TEST-015 actual output-row exclusion remains due at T15; TEST-022 actual run-context failure logging remains due before the T17 saved smoke; both require independent technical verification at T18. No unexecuted check is passed. Optional T29–T35 remain out of scope absent explicit authorization. Preserve genuinely applicable course requirements, truthful AI attribution, and student authorship and interpretation of the final report. This amendment changes no scientific design or final scientific acceptance criterion. See `evidence/owner-execution-amendment-2026-12-01.md`.

# AdaptiveHealth — Phase 2 Methodological Interview Decisions

**Document:** `INTERVIEW_DECISIONS.md`  
**Course:** BIOSTAT 830 — Foundations and Practice of Modern AI for Health Data Sciences  
**Project:** *AdaptiveHealth: Offline Policy Learning for Personalized Mobile-Health Interventions* (original approved title)  
**Prepared:** November 21, 2026  
**Status:** **FINAL — STUDENT CONFIRMED; METHODOLOGICAL DESIGN FROZEN**  
**Next phase:** Phase 3 technical specification; this document is the authoritative methodological handoff, **not** `SPEC.md`, implementation code, or final-report prose.

> **Approval and provenance.** The student approved DEC-031 (freeze the design), reviewed the consolidated design, and explicitly authorized creation of this record. DEC-001 through DEC-031 are accepted decisions. This is a structured decision record, not a verbatim transcript; where an earlier option label or every wording of an alternative is not needed for implementation, the record states the substantive selection and competing design approach rather than inventing verbatim choices. No simulation has been executed and no empirical findings are asserted.

---

## 1. Project identity, evidence hierarchy, and governance

### Research questions

- **Sole active RQ — RQ2 (verbatim):** “How accurately do IPW and DR estimate policy values using simulated randomized intervention data?”
- **Original RQ1 (excluded from this implementation):** “Does a contextual-bandit policy learned through regularized reward regression achieve higher expected next-hour activity than fixed and rule-based intervention policies?”
- **Task classification:** Repeated-simulation evaluation of **offline policy-value estimators**, not contextual-bandit policy learning, deployment, or empirical treatment-effect estimation in real patients.
- **Motivating setting:** Independently simulated one-step mobile-health reminder decisions inspired by the HeartSteps setting; no HeartSteps participant data are used, and this is not a longitudinal micro-randomized trial (MRT).

### Sources actually reconciled

1. **Course/instructor authority:** Instructor responses quoted in `FEEDBACK_INTEGRATION.md` and the available `Syllabus - BIOSTAT 830 (AI Statistically Speaking).md` course guide. The uploaded guide is a derived course guide rather than the original nine-page syllabus; verify changing administrative details with the class homepage.
2. **Original scientific proposal:** `BIOSTAT 830 AdaptiveHealth Final Project Proposal.md`.
3. **Phase 0 analysis:** `FEEDBACK_INTEGRATION.md` (instructor-response register, source precedence, scientific cautions, deadlines).
4. **Phase 1 design context:** `PROJECT_DESCRIPTION.md` (provisional project scope prior to this interview).
5. **Phase 2 procedure and actual choices:** `Pasted text(1).txt` (interview protocol) and the student's confirmed DEC-001–DEC-031 choices in the interview, culminating in explicit authorization to finalize.

**Precedence:** Explicit current course requirements and instructor instructions outrank an earlier proposal; instructor **recommendations** inform but do not prohibit alternatives. The approved proposal defines historical commitments. **Student-confirmed Phase 2 methodological choices** settle previously open design details; AI recommendations are advisory and not independent instructor requirements. If a subsequent verified instructor instruction conflicts, escalate rather than silently override it.

### Distinguish source authority

- **Instructor-confirmed clarification:** A functioning, reasonably documented code repository is sufficient; no app or UI is required. AI assistance with code/debugging and slides was permitted, with student responsibility.
- **Instructor recommendation, adopted by student:** “RQ2 if you only choose one” and “Just focus on RQ2 if possible.” These are **recommendations**, not categorical prohibitions on RQ1.
- **Student-selected technical choices:** Numeric DGP, policies, estimators, simulation grid, logging extension, diagnostics, plotting, code architecture, and scope hierarchy below. The instructor did **not** explicitly approve each numerical choice.
- **Administrative:** Final deliverable December 15, 2026 at 11:59 p.m. Eastern; presentation **provisionally** December 9, pending class-homepage confirmation.

---

## 2. Executive design summary

Study the population-average expected **next-hour activity minutes** under three prespecified deterministic reminder policies using an independently simulated population of contexts. Draw an independently randomized binary action with **known logging propensity**, and draw a bounded continuous reward from a scaled beta distribution with a fully specified context/action-dependent conditional mean. Policy values have exact analytic truths of **16, 19, and 19.5 minutes**.

Fit two ordinary least-squares outcome regressions on a **separate training sample**: a correctly specified linear model with action–context interactions, and a deliberately reduced model without them. Evaluate ordinary Horvitz–Thompson IPW, DR-full, and DR-reduced on the **same held-out evaluation sample** within each replication, using the correct known propensity. The three fixed policies and the DGP do not change between replications.

The **mandatory core** comprises balanced logging, three equal training/evaluation sample-size pairs (500, 1,000, 2,000), 1,000 independent replications per size, analytical truth, bias/SD/RMSE with MCSE of bias, and full correctness/reproducibility checks. Supporting analytical, bootstrap, nuisance-model, and policy-contrast diagnostics are lower priority. The **planned, deferrable** extension repeats the grid under context-dependent logging probabilities 0.2/0.8. All decisions about priority and scope are prespecified, not driven by observed results.

**No learned policy; no RQ1 experiment; no claims that DR must outperform IPW; no clinical efficacy or external-validity claims.**

### Experimental accounting

| Scope | Logging scenarios | Sizes | Replications per scenario-size | Policies | Estimators | Replication-level policy-value estimates | Summary rows |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Level 1, required** | 1 | 3 | 1,000 | 3 | 3 | **27,000** | **27** |
| **Complete Level 1 + Level 3** | 2 | 3 | 1,000 | 3 | 3 | **54,000** | **54** |

A *replication* produces **nine** policy-value estimates (three estimators × three policies). With both scenarios, there are **6,000 independent scenario-size replications**. The optional secondary metrics create additional *diagnostic records*, not extra primary policy-value estimator families. The complete design generates about **14 million individual simulated rows** across training and evaluation datasets; regenerating them from seeds avoids storing all participant-level records.

---

## 3. Confirmed requirements and commitments

### 3.1 Course/instructor requirements (do not mislabel recommendations)

- Deliver a **working, reasonably documented repository**, final project implementation, presentation, and independently authored report; a user-facing app is **not required**.
- Final deliverables due **Tuesday, December 15, 2026, 11:59 p.m. ET** per the available course guide.
- AI-assisted research planning, code drafting/debugging, and slide help are permitted within course rules; **cite the AI technologies used**, check outputs, and retain student accountability.
- **Do not use AI-written sentences, paragraphs, report sections, or papers as submitted term-project prose.** This file is an internal technical/planning record, not report text.
- Presentation date/format must be checked on the class homepage; the instructor's “should be dec 9” is provisional.

### 3.2 Instructor recommendations explicitly adopted

- Make **RQ2 the sole active research question**.
- Defer the original learned-policy/RQ1 comparison instead of letting it displace accurate IPW/DR evaluation.
- Prefer a complete, reproducible implementation over feature breadth.

### 3.3 Proposal elements retained, revised, or deferred

| Original element | Final treatment | Reason |
|---|---|---|
| Synthetic independent decision points | **Retained** | Supports simple one-step offline evaluation and exact truth. |
| Three contexts; binary randomized reminders; next-hour activity | **Retained and numerically specified** | Preserves health motivation and observable task. |
| Baseline 0.5/0.5 action randomization | **Retained as mandatory scenario** | Proposal baseline and known positivity. |
| Fixed and rule-based policies | **Retained: three fixed targets** | Enough target heterogeneity for RQ2. |
| Regularized learned policy and RQ1 | **Excluded/deferred** | Instructor's RQ2-first advice and deadline; original approved proposal was broader. |
| Separate training/evaluation datasets | **Retained for outcome nuisance fitting** | No nuisance/evaluation leakage. |
| Simulator-known policy values | **Strengthened to analytic exact truth** | Unambiguous bias/RMSE reference. |
| IPW, DR, repeated bias/variance evaluation | **Retained and specified in detail** | Core RQ2 methods. |
| Real-world or long-term efficacy | **Not claimed** | No human subjects or longitudinal DGP. |

### 3.4 Student-confirmed scientific requirements

- Fixed population estimand and a frozen DGP/policy set across replications.
- Known, correctly stored logging probabilities and positivity; no estimated-propensity experiments.
- Correct ordinary IPW and two DR variants; no self-normalized weighting or clipping.
- Independent training and evaluation observations for each replication.
- Shared evaluation sample for all estimators and target policies within the same replication; independent random streams across replications, sizes, and logging scenarios.
- Repeated-simulation **RMSE as primary point-accuracy measure**; bias, empirical SD and simulation uncertainty additionally reported.
- Automated mathematical, distributional, numerical, leakage, and reproducibility validation.
- Saved replication-level estimates, metadata, summary tables, graphics and diagnostic evidence.

---

## 4. Complete Phase 2 decision register (DEC-001 through DEC-031)

**Reading the table:** “Not chosen” identifies relevant rejected/deferred approaches, not a claim about an unrecorded verbatim option label. All entries are **student-approved**; “authority” indicates the underlying source relationship. Every row specifies a consequence for the Phase 3 specification.

| ID | Decision | Selected alternative | Rationale | Rejected / deferred alternatives | Source / authority | Consequence for `SPEC.md` |
|---|---|---|---|---|---|---|
| **DEC-001** | Research scope | **RQ2 only**; no learned policy or RQ1 experiment | Directly follows instructor preference; protects estimator rigor and feasibility | Full RQ1 + RQ2; learned policy as secondary target | Student choice consistent with FB-004/005 *recommendations* | Explicit RQ2 success criteria; no training/policy-search API |
| **DEC-002** | Target policies | Three fixed deterministic policies: never, always, availability rule | Two fixed contrasts and one context rule, no target-policy fitting | Additional/learned or stochastic targets | Student | Three exact binary policy functions and tests |
| **DEC-003** | Reward mechanism structure | Context/action-dependent **linear conditional mean** with bounded beta outcome | Interpretable heterogeneity and tractable truth; bounded minutes | Unbounded Gaussian reward; unnecessarily complex nonlinear DGP | Student | Specify mean equation, distribution, support and numerical checks |
| **DEC-004** | Context distribution | Independent `Uniform(0,60)`, `Bernoulli(.5)`, `Bernoulli(.5)` | Transparent population, exact integration | Correlated/longitudinal contexts; extra covariates | Student | Context generator, encoding and distribution checks |
| **DEC-005** | Numerical mean and truths | Fixed coefficients; exact policy values 16, 19, 19.5 | Nontrivial effect heterogeneity; exact analytical benchmark | Arbitrary/unverified values; simulation-only truth | Student | Freeze constants and truth tests; no tuning after results |
| **DEC-006** | Conditional reward noise | `60 × Beta` with precision/concentration 20 | Matches mean; continuous rewards strictly between 0 and 60 | Normal noise outside support; truncation/clipping | Student | Beta shape formulas, range/mean/variance tests |
| **DEC-007** | Primary estimators | Ordinary IPW, DR-full OLS, DR-reduced OLS | Isolates correct vs misspecified outcome regression under known propensity | Additional estimator families; no misspecification comparison | Student | Three estimator implementations and matching tests |
| **DEC-008** | Sample separation | Fit outcome regressions on independent training; evaluate on holdout | Protects DR unbiasedness and interpretation | Same-data nuisance fitting without cross-fitting; unnecessary cross-fit complexity | Student | Per-replication training/evaluation generator and fit/eval boundaries |
| **DEC-009** | Sample-size grid | `n_train = n_eval ∈ {500,1000,2000}` | Three manageable sizes with common protocol | Single size; large grid; unequal-size factorial | Student | Parameterized paired sample sizes; note joint scaling confound |
| **DEC-010** | Simulation repetitions | 1,000 independent replications per condition | Stabilizes MC summaries while feasible | Very few replications; unbounded sweep | Student | Loop indexing, exact count and failure handling |
| **DEC-011** | Primary assessment | Bias, empirical SD, RMSE; MCSE of bias; optional paired squared-error differences | Covers bias, dispersion, overall accuracy, simulation precision | Accuracy from a single run; unsupported interval/coverage claims | Student | Mathematical metric definitions; aggregation and MCSE |
| **DEC-012** | Logging scenarios | Balanced `e(1|C)=0.5` mandatory; unequal `.2/.8` by `C2` planned | Tests overlap sensitivity with known randomization, positive probabilities | Estimated propensity; zero-probability actions; many scenarios; weight clipping | Student; base .5 in proposal | Two explicit logging functions and known-propensity contracts |
| **DEC-013** | Validation protocol | Analytical truth, formula toy tests, DGP checks, separation and convergence checks | Prevents plausible but invalid simulation results | Trusting plot appearance; full duplicate implementation | Student | Unit/integration/statistical validation inventory |
| **DEC-014** | Code organization | Modular Python scripts, centralized config, reproducible entry point; no UI | Auditable and lightweight | Monolithic notebook as sole pipeline; application/dashboard | Student; instructor repo clarification | Module boundaries, CLI/entry point, manifests and saved artifacts |
| **DEC-015** | Reporting | RMSE by size, bias with MCSE, logging-scenario comparison if executed; complete table | Readable primary answer with granular reproducibility | Dense unlabeled plots; claiming comparisons from overlapping MCSE bars | Student | Conditional figure generator; 27/54-row primary summary |
| **DEC-016** | Delivery scope | Tiered core vs optional unequal-logging extension | Finish valid core before scope expansion | All-or-nothing two-scenario deliverable | Student | Priority switches, minimum acceptance gate, optional extension |
| **DEC-017** | Estimand | **Population** `V(π)=E_C[μ(C,π(C))]`, fixed across replications | Matches RQ2 and analytical reference | Evaluation-sample-specific value; learned-policy-specific truth | Student | Fixed truth per policy and exact population definition |
| **DEC-018** | Theory benchmark | Closed-form IPW variance and SD vs empirical SD | Strong independent statistical sanity check | Full DR variance derivations or confidence-interval inference as core | Student | IPW moment/variance helper and comparison diagnostic |
| **DEC-019** | Random streams / comparisons | Independent across scenarios, sizes, replications, and train/eval; pair methods/policies within eval | Avoids hidden dependence and enables meaningful within-run contrasts | Common random numbers across scenarios/sizes; global fragile seed sequence | Student | Stable seed derivation and pairing keys; within/between design notation |
| **DEC-020** | IPW form | Ordinary **Horvitz–Thompson** sample average | Matches estimand and theoretical variance; easy to test | Self-normalized/Hájek IPW; wrong action denominator | Student | Exact weights; do not clip or force output into reward range |
| **DEC-021** | MCSE of RMSE | 1,000 bootstrap resamples of replication rows per condition | Reflects uncertainty of nonlinear RMSE summary; preserves pairing | Observation-level bootstrap; resampling marginal estimates separately; CI coverage claims | Student | Paired replication-level bootstrap and optional delta check |
| **DEC-022** | Unexpected-result protocol | Frozen design, deterministic tests, MCSE/theory checks, documented triage | Separates bugs from legitimate finite-sample behavior | Modify DGP or analysis because results are inconvenient | Student | Diagnostic flags, bug/re-run log, no result-driven redesign |
| **DEC-023** | Results retention | Tidy replication-level primary estimates + summary/metadata; regenerate raw datasets by seeds | Auditable 27k/54k estimates without storing millions of simulated rows | Summary-only retention; full participant-data archive | Student | Exact output schema, pairing IDs, experiment/version identity |
| **DEC-024** | OLS implementation | **Option B:** explicit design matrices + `numpy.linalg.lstsq` or equally stable solver | Transparent models with no explicit inverse; easy counterfactual tests | Manual `(X'X)^{-1}X'R`; formula-only dependence as primary implementation | Student | Full/reduced columns, rank checks, A-substitution and interactions |
| **DEC-025** | Direct-method estimators | **Option A:** retain exactly three primary estimators; no DM | Scope focus and defensible RQ2 comparison | Add DM-full/reduced; DM-only supplemental study | Student | No DM estimator or extra primary output rows |
| **DEC-026** | Outcome-model fit diagnostic | **Option B:** observed-action prediction MSE against true `μ` | Quantifies conditional-mean model error without noisy-reward scoring | No diagnostics; comprehensive coefficient/reliability audit | Student | Fit-level secondary metric, separate from value RMSE |
| **DEC-027** | Policy-specific model diagnostic | **Option B:** target-policy prediction MSE for two OLS models × three policies | Detects target-policy mismatch obscured by logging-weighted error | Observed-action-only; full analytic reduced-model projection | Student | Reuse counterfactual prediction path; secondary output schema |
| **DEC-028** | Analysis priority | **Option B:** Level 1 mandatory, Level 2 supporting, Level 3 extension | Protect completion; diagnostics must not displace correctness | Make every analysis mandatory; make all diagnostics mandatory | Student | Required-vs-optional feature gates, conditional outputs |
| **DEC-029** | Policy contrasts | **Option B:** secondary all-three pairwise value differences, paired by replication | Shows uncertainty of small contrasts without policy learning | No contrasts; policy ranking/selection accuracy | Student | Contrast calculations and secondary summaries, no ranking metric |
| **DEC-030** | Clinical interpretation | **Option B:** structured claims, motivation, and nonclaims | Preserve health relevance without external-validity or clinical overreach | Bare statistical framing; complex clinical-realism expansion | Student; consistent with proposal limitations | Explicit limitations and interpretation checklist |
| **DEC-031** | Methodological freeze | **Option A:** freeze and move to consolidation/Phase 3 | Stop scope creep and enable implementation | Extra audit loop; unrestricted result-dependent flexibility | Student; final explicit confirmation received | Version the frozen design; only documented corrections/amendments |

### Rationale and trade-off notes that should survive implementation

1. **RQ2-only is a student scope choice, not an instructor prohibition of RQ1.** The original title may still contain “Policy Learning”; it should not be used to imply that a learned policy is implemented. A cosmetic RQ2-oriented title change, if desired, does not alter the methods.
2. **DR-reduced is intentionally misspecified:** it omits the action–availability and action–time interactions. Because the *known propensity remains correct* and nuisance fitting is independent, **both DR variants and IPW are unbiased for the fixed population policy value conditional on the fitted nuisance**, under the model assumptions. No universal DR variance superiority is presumed.
3. **Joint sample-size scaling:** because `n_train=n_eval` in every condition, lower RMSE with larger `n` reflects both improved nuisance estimation and a larger evaluation sample; the design **cannot separately identify their contributions**.
4. **Unequal logging is positive but policy-dependent in precision:** the availability rule always chooses an action logged with probability **0.8**; always- and never-remind target actions sometimes have only **0.2** propensity. An imbalance effect cannot be generalized as identical for all target policies.
5. **Different diagnostic targets:** observed-action prediction MSE is logging-distribution weighted; policy-specific prediction MSE describes counterfactual outcomes under a target policy. Neither is interchangeable with DR policy-value RMSE or a full DR variance decomposition.
6. **Decisions freeze design choices, not software defects.** Corrections for verified formula, seed, indexing, or numerical bugs must be logged and affected simulations rerun; proposed scientific changes require explicit amendments.

---

## 5. Frozen experimental and statistical specification inputs

### 5.1 Population and observed variables

For each independent decision point `i`:

\[
C_i=(C_{1i},C_{2i},C_{3i}),\quad
C_1\sim\operatorname{Uniform}(0,60),\quad
C_2\sim\operatorname{Bernoulli}(0.5),\quad
C_3\sim\operatorname{Bernoulli}(0.5).
\]

The three components are **mutually independent**, and records are independent within and across generated datasets under independent streams. Interpret `C1` as recent activity minutes, `C2=1` as exercise available, and `C3=1` as evening (`0` morning). `A=1` means send a reminder; `A=0` means none. `R` is a synthetic continuous measure of next-hour activity minutes. The DGP does not generate participant identities, repeated within-person trajectories, missingness, adherence, or time-varying confounding.

### 5.2 Conditional reward mean and distribution

\[
\mu(C,A)
=10+0.10C_1+4C_2+2C_3+A(-2+8C_2+2C_3).
\]

Effect of sending a reminder in context `C`:

\[
\tau(C)=\mu(C,1)-\mu(C,0)=-2+8C_2+2C_3.
\]

| Availability `C2` | Time `C3` | `τ(C)` minutes |
|---|---|---:|
| 0 | Morning (0) | -2 |
| 0 | Evening (1) | 0 |
| 1 | Morning (0) | +6 |
| 1 | Evening (1) | +8 |

Conditional mean ranges **8–30** minutes over the stipulated context/action support. Fix beta concentration `κ=20`:

\[
R\mid C,A\sim 60\,\mathrm{Beta}(\alpha(C,A),\beta(C,A)),
\quad\alpha=20\frac{\mu(C,A)}{60},\quad
\beta=20\left(1-\frac{\mu(C,A)}{60}\right).
\]

Consequently,

\[
E[R\mid C,A]=\mu(C,A),\qquad
\operatorname{Var}(R\mid C,A)=\frac{\mu(C,A)[60-\mu(C,A)]}{21},
\quad 0<R<60\ \text{(mathematical support)}.
\]

No zero inflation or exactly-0/exactly-60 outcomes are modeled. Assert strictly positive beta parameters, finite values, and valid reward support; allow documented floating-point tolerances for implementation diagnostics without modifying the DGP.

### 5.3 Logging policies and positivity

**Level 1 (required):**

\[
e_{\mathrm{bal}}(1\mid C)=0.5,\quad e_{\mathrm{bal}}(0\mid C)=0.5.
\]

**Level 3 (planned, optional robustness):**

\[
e_{\mathrm{uneq}}(1\mid C)=
\begin{cases}
0.2,&C_2=0,\\
0.8,&C_2=1,
\end{cases}
\qquad e_{\mathrm{uneq}}(0\mid C)=1-e_{\mathrm{uneq}}(1\mid C).
\]

Actions are sampled `A | C ~ Bernoulli(e(1|C))`, with the **actual generating propensity recorded and reused** for inference. Both logging scenarios satisfy `0.2 ≤ e(a|C) ≤ 0.8` for all admissible actions under the full design; the balanced scenario is a special case. No propensities are estimated, truncated, clipped, or learned. Logged treatment assignment frequencies should agree with stated probabilities within justified simulation tolerance.

### 5.4 Target policies and exact population truths

\[
\pi_0(C)=0,\qquad \pi_1(C)=1,\qquad \pi_2(C)=C_2.
\]

For deterministic `π`, the **sole primary estimand** is

\[
V(\pi)=E_C\left[E\{R\mid C,A=\pi(C)\}\right]
=E_C[\mu(C,\pi(C))].
\]

Analytical moments `E(C1)=30`, `E(C2)=E(C3)=1/2`, with independent contexts, imply:

\[
\begin{aligned}
V(\pi_0)&=10+0.1(30)+4(1/2)+2(1/2)=16,\\
V(\pi_1)&=16+E[-2+8C_2+2C_3]=19,\\
V(\pi_2)&=16+E[C_2(-2+8C_2+2C_3)]=19.5.
\end{aligned}
\]

These fixed population truths apply across sample sizes, logging scenarios, and replications. **Do not replace them with the particular evaluation sample's empirical average of `μ(C_i,π(C_i))` when computing bias/RMSE.** This latter quantity is a sample-specific reference and would change the estimand. No additional high-precision Monte Carlo reference is needed; analytic verification tests are mandatory.

### 5.5 Training, evaluation, and regression design

For each scenario–sample-size–replication, generate **independent** datasets:

- `train`: `n_train=n` observations, used **only** to fit the two reward regressions.
- `eval`: `n_eval=n` independent observations, used to compute all policy-value estimates, contrasts, and evaluation diagnostics; **never** used to refit nuisance parameters.
- `n ∈ {500,1000,2000}`; no policy-learning dataset because all target policies are fixed.

OLS **full/correctly specified** model:

\[
X_{\mathrm{full}}=[1,C_1,C_2,C_3,A,AC_2,AC_3].
\]

OLS **reduced/misspecified** model:

\[
X_{\mathrm{reduced}}=[1,C_1,C_2,C_3,A].
\]

Use explicitly ordered columns and a numerically stable least-squares solver (e.g. `numpy.linalg.lstsq`); **do not** compute an explicit inverse of `XᵀX`. Fit an intercept in each model. Inspect rank/conditioning and finite coefficients. Predict `m_hat(C_i,A_i)` on observed actions and `m_hat(C_i,π(C_i))` on target actions. For counterfactual predictions replace `A` **and recompute** `A*C2`, `A*C3`; preserve exact column order. Do not clip OLS predictions to `[0,60]`; monitor out-of-range predictions separately.

### 5.6 Ordinary IPW and DR estimators

Let `e_i = e(A_i | C_i)` denote the probability of the **observed** action under the selected scenario. For a deterministic target policy, define `I_i(π)=1{A_i=π(C_i)}`.

**Ordinary Horvitz–Thompson IPW:**

\[
\widehat V_{\mathrm{IPW}}(\pi)
=\frac1{n_{\mathrm{eval}}}\sum_{i=1}^{n_{\mathrm{eval}}}
\frac{I_i(\pi)}{e(A_i\mid C_i)}R_i.
\]

**Doubly robust (full or reduced outcome regression):**

\[
\widehat V_{\mathrm{DR}}(\pi)=\frac1{n_{\mathrm{eval}}}
\sum_{i=1}^{n_{\mathrm{eval}}}
\left[
\widehat m(C_i,\pi(C_i))
+\frac{I_i(\pi)}{e(A_i\mid C_i)}
\{R_i-\widehat m(C_i,A_i)\}
\right].
\]

`DR-full` and `DR-reduced` differ **only** in their fitted reward regression. They share logging probabilities, policies, evaluation observations, and computation paths. Under the synthetic randomization, correct known propensity and independent nuisance fitting ensure both DR versions and ordinary IPW are unbiased for `V(π)` conditional on the fitted nuisance models (for IPW no nuisance fit is needed). The experiment probes **accuracy and variance**, not the case of a misspecified logging propensity. IPW or DR estimates **can fall outside** `[0,60]` in finite samples; do not truncate them.

### 5.7 Repeated simulation and seed governance

- Conditions: `logging ∈ {balanced, unequal (optional)}` × `n ∈ {500,1000,2000}`.
- For each condition `b=1,...,1000` independent replications; within each generate a new training and evaluation dataset.
- Use stable, explicit seed/stream identifiers (e.g. `numpy.random.SeedSequence` with deterministic integer spawn keys or a documented deterministic ID mapping). Do **not** derive seeds from Python's randomized `hash()` or rely on uncontrolled global RNG state.
- Separate train and evaluation random streams; separate conditions and replications. Pair all methods and policies **within** a single evaluation sample. Because streams differ, treat results across sample sizes and logging conditions as **unpaired** unless future technical specification intentionally changes this decision via documented amendment.
- No new policy fitting or retuning across replications; only the OLS nuisance coefficients are refit.

### 5.8 Primary repeated-simulation summaries

For estimator `j`, policy `π`, condition `s`, and replication `b`, write

\[
E_{b,j,\pi,s}=\widehat V_{b,j,s}(\pi)-V(\pi),\quad B=1000.
\]

Compute

\[
\widehat{\mathrm{Bias}}=\frac1B\sum_b E_b,\qquad
\widehat{\mathrm{SD}}=\sqrt{\frac1{B-1}\sum_b(\widehat V_b-\overline{\widehat V})^2},
\]

\[
\widehat{\mathrm{RMSE}}=\sqrt{\frac1B\sum_b E_b^2},\qquad
\mathrm{MCSE}(\widehat{\mathrm{Bias}})=\widehat{\mathrm{SD}}/\sqrt B.
\]

**RMSE is the primary point-accuracy summary.** Monte Carlo standard errors describe simulation precision; they are **not** participant-level confidence intervals or coverage results. Empirical variance may be calculated as `SD²`. Any estimator comparison on the same replication should operate on paired errors, not on marginal summaries.

### 5.9 Optional supporting statistical analyses (Level 2)

**Bootstrap MCSE for RMSE (DEC-021).** Within each condition resample the **1,000 complete replication rows**, with replacement, **1,000 times**; carry each row's entire vector of policy/estimator estimates together to maintain pairing. Recompute RMSE per bootstrap draw and take its bootstrap SD as MCSE. For paired RMSE differences, reuse the same bootstrap indices for both estimators. An optional numerical cross-check is

\[
\mathrm{MCSE}(\widehat{\mathrm{RMSE}})\ \approx\
\frac{s_Q}{2\sqrt{B\,\overline Q}},\qquad Q_b=E_b^2,
\]

provided `\bar Q>0` and the approximation is numerically appropriate. No formal estimator superiority test or confidence-interval coverage is promised.

**Theoretical IPW variance (DEC-018).** For `Z=I(A=π(C))R/e(A|C)`,

\[
\operatorname{Var}(\widehat V_{\mathrm{IPW}}(\pi))=
\frac{E_C\left[\frac{E(R^2\mid C,\pi(C))}{e(\pi(C)\mid C)}\right]-V(\pi)^2}
{n_{\mathrm{eval}}},
\]

where

\[
E(R^2\mid C,A)=\mu(C,A)^2+\frac{\mu(C,A)[60-\mu(C,A)]}{21}.
\]

Compare predicted IPW SD to empirical IPW SD by scenario, sample size and policy. If evaluated through numerical integration instead of closed symbolic algebra, define independent accuracy checks and tolerances in Phase 3; do not claim unquantified numerical values are exact. Theoretical DR variance derivations are outside the required scope.

**Observed-action outcome-model MSE (DEC-026).** For each fitted OLS model,

\[
\widehat{\mathrm{MSE}}_{\mu,\mathrm{obs}}=
\frac1{n_{\mathrm{eval}}}\sum_i
[\widehat m(C_i,A_i)-\mu(C_i,A_i)]^2.
\]

This measures approximation of the **known conditional mean**, not realized noisy rewards, and is weighted by the observed logging action distribution.

**Policy-specific outcome-model MSE (DEC-027).** For each of two outcome regressions and three target policies,

\[
\widehat{\mathrm{MSE}}_{\mu,\pi}=
\frac1{n_{\mathrm{eval}}}\sum_i
[\widehat m(C_i,\pi(C_i))-\mu(C_i,\pi(C_i))]^2.
\]

Use the very same counterfactual prediction function employed in DR. These MSE measures are **not** policy-value RMSE and do not completely explain DR variance.

**Secondary policy contrasts (DEC-029).** Define, on each **paired** replication, all three differences:

\[
\Delta_{1,0}=3.0,\qquad\Delta_{2,0}=3.5,\qquad\Delta_{2,1}=0.5,\quad
\widehat\Delta_{k,\ell,b,j}=\widehat V_{b,j}(\pi_k)-\widehat V_{b,j}(\pi_\ell).
\]

Summarize bias, SD, RMSE of these within-replication differences, not differences of marginal RMSEs. The covariance of two value estimates affects contrast variance. **Do not** add policy ranking, selection rates, or claims about clinical superiority. Keep contrasts in supplementary output and defer if Level 1 is incomplete.

### 5.10 Reporting and saved artifacts

**Primary tidy results** (one row per condition × replication × policy × estimator) shall minimally contain:

`experiment_id`, `logging_scenario`, `n_train`, `n_eval`, `replication_id`, `policy`, `estimator`, `estimate`, `true_value`.

Add unambiguous design version and seed/stream metadata in linked run/config files; optional computed columns include error and squared error. Stable keys must prevent accidental duplication or mixing runs. The complete grid contains 54,000 rows; the core contains 27,000. Do not store only summary results.

**Primary summaries:** one row per scenario × sample size × policy × estimator, with true value, bias, empirical SD, RMSE, MCSE of bias, replication count, and optional RMSE MCSE (27 or 54 rows). Save **separate** outcomes for secondary regression diagnostics, paired estimator differences, and policy contrasts; do not mislabel them as additional primary estimator rows.

**Primary graphics under the complete design:**

1. RMSE vs sample size for each estimator/policy (small multiples or equivalent readable layout).
2. Bias with MCSE for the same methodological comparison.
3. Logging-scenario comparison highlighting differences in accuracy and positivity/overlap by policy.

If Level 3 is not executed, the **third logging figure is omitted** and the complete output is explicitly identified as **core-only**; never manufacture or imply results for unfinished conditions. Preserve full numeric tables so plotted rankings are auditable. Optional theoretical/diagnostic/contrast results are supplementary and do not require new primary figures.

---

## 6. Significant alternatives considered and excluded/deferred

| Alternative | Disposition | Reason / trade-off |
|---|---|---|
| Learn a regularized contextual-bandit policy and test RQ1 | **Excluded from this implementation** | Adds policy-fitting uncertainty, replicate-specific target values, tuning/leakage issues; not necessary for RQ2 and conflicts with adopted scope preference. |
| Add learned policy only as extra RQ2 target | **Rejected** | Extra ground-truth and training design without sufficient value before deadline. |
| More stochastic/rule-based target policies | **Rejected** | Three deterministic targets suffice; extra policies dilute interpretability. |
| Longitudinal MRT simulation, participant clustering, histories | **Excluded** | Would change estimand and dependence structure; beyond proposal's independent synthetic decisions. |
| Complex/correlated context DGP | **Rejected** | Harder analytic ground truth and additional dependencies for limited RQ2 gain. |
| Unbounded normal reward or ad hoc clipping/truncation | **Rejected** | Violates intended 0–60-minute support or changes modeled mean. |
| Estimate or misspecify logging propensities | **Excluded** | Correct-known logging isolates IPW/DR and outcome-model effects; study does not test both directions of double robustness. |
| Zero/near-zero logging probabilities, importance-weight clipping | **Rejected** | Positivity failure or estimator modification; current scenario already exposes weight differences without zeros. |
| Self-normalized IPW | **Rejected** | Different finite-sample bias/variance and different theoretical benchmark. |
| Direct-method full/reduced estimator family | **Rejected at DEC-025** | Not required for RQ2; would expand primary outputs from three to five estimators. |
| Cross-fitting using evaluation sample | **Not selected** | Independent nuisance training is simpler and valid. |
| Full DR analytic-variance theory and coverage analysis | **Not selected** | More derivation, interval procedures and validation burden; outside primary accuracy question. |
| Exhaustive nuisance-model coefficient/reliability analysis | **Not selected** | Targeted conditional-mean MSE diagnostics are sufficient. |
| Policy ranking or choosing best estimated policy | **Rejected** | Shifts from estimator evaluation toward policy selection/RQ1. |
| All diagnostics and unequal logging as mandatory | **Rejected** | Threatens completion of validated core by deadline. |
| Mobile app, dashboard, live reminder delivery, deployment | **Excluded** | Instructor says documented working repo sufficient; no implementation/clinical need. |
| Deep reinforcement learning or large bandit/hyperparameter benchmarks | **Excluded** | Unnecessary algorithmic breadth relative to RQ2. |
| Freeze without bug corrections, or change DGP to favor results | **Rejected** | Scientific correctness and reproducibility require documented corrective reruns but prohibit outcome-driven redesign. |

---

## 7. Methodological safeguards (mandatory versus supporting)

### Mandatory safeguards — cannot be deferred

1. **No leakage:** Simulate independent train/eval streams per replication; fit outcome regressions only on `train`. Evaluation rewards never affect fitted nuisance models or target policies.
2. **Propensity consistency:** Generate actions and store probabilities from the same logging function. For any observed action `A`, use **`e(A|C)`**, not always `e(1|C)`; in unequal logging `e(0|C2=0)=0.8` and `e(0|C2=1)=0.2`.
3. **Positivity:** Check both action probabilities lie strictly within `(0,1)` for every generated context; no undefined or nonfinite weights.
4. **Correct target and truth:** Compare all replications to fixed **population** true values (16, 19, 19.5), not noisy/sampled values; do not accidentally use true regression predictions as DR nuisance predictions.
5. **Counterfactual regressions:** Verify intercept, column ordering, actions, and recomputed interactions for each policy. Use stable least squares; inspect rank/conditioning; retain raw predictions.
6. **Correct IPW/DR equations:** Use unnormalized sample means, matching indicators, observed-action denominator and DR augmentation. Never silently clip value estimates.
7. **Randomness and pairing:** Fixed controlled streams, independent conditions/replications/train-eval; shared evaluation datasets across estimators and policies within a replication.
8. **DGP invariants:** Finite valid beta parameters; rewards within support, true conditional moments; action frequencies and context distributions consistent with generator.
9. **Results integrity:** Unique key per estimate, exact expected row counts, no missing/duplicate or nonfinite estimates without explicit diagnostic failure. Retain precise config/version/seeds and records of reruns.
10. **No selective redesign:** Freeze core DGP, sample grid and estimators before full results; categorize unexpected outcomes and log/redo confirmed bugs.
11. **Interpretation boundaries:** No real-user efficacy, causality outside simulated randomized setup, longitudinal benefit, real-patient fairness or deployment claims. No universal DR superiority claim.

### Supporting safeguards/analyses — important but deferrable after core correctness

- Theoretical-vs-empirical IPW SD benchmark across conditions.
- Bootstrap MCSE for RMSE with whole-replication paired resampling.
- Observed-action and policy-specific conditional-mean MSE of fitted regressions.
- Paired squared-error/RMSE differences and secondary policy-value contrasts.
- Unequal-logging scenario after the mandatory core is validated.

**Scope rule:** A theoretical *summary plot* is deferrable; a unit test ensuring correct IPW weights is not. A nuisance-model *secondary MSE table* is deferrable; a test of the correct DR counterfactual design matrix is not.

---

## 8. Statistical validation requirements and failure modes

| Check (priority) | Example procedure | Intended failure detected |
|---|---|---|
| Analytical truths (**mandatory**) | Independent algebraic tests for `V(π0)=16`, `V(π1)=19`, `V(π2)=19.5`; test several contexts | Wrong mean, policy or population expectation |
| Context distributions (**mandatory**) | Seeded large-sample checks of means, support, coding, independence and shape | Distribution/encoding mix-up, unintended dependence |
| Logging assignment (**mandatory**) | Check empirical `A=1` rates by `C2` in both scenarios and stored propensities against generator | Wrong action randomization/propensity or scenario leakage |
| Positivity/weights (**mandatory**) | Enumerate `C2=0/1`, `A=0/1`; assert denominators and expected 0.2/0.5/0.8 values | Wrong denominator, missing action, zero/invalid weight |
| Beta parameter/support (**mandatory**) | Check `α>0`, `β>0`, reward finite and `[0,60]` support; empirical conditional means/variance | Negative shape, mismatched scale/mean, implementation drift |
| Hand-calculated IPW (**mandatory**) | Tiny synthetic evaluation table with matching and nonmatching actions, nonconstant propensities | Weight/indicator/normalization error |
| Hand-calculated DR (**mandatory**) | Tiny table with known predictions and residuals; verify augmentation and observed vs target actions | DR score sign, action substitution or residual bug |
| Regression matrices (**mandatory**) | Exact full/reduced column count/order; synthetic coefficient recovery in noiseless full-rank cases; rank checks | Missing interactions/intercept, singular design, wrong columns |
| Counterfactual predictions (**mandatory**) | Hand-check all three policies, including `π2=C2` and `A*C3=C2*C3` | Stale interaction columns after changing action |
| Train/eval independence (**mandatory**) | Verify disjoint generated streams/identifiers and fit API reads train only; try perturbing eval rewards and confirm coefficients unchanged | Outcome leakage into nuisance fitting |
| Policy/replication consistency (**mandatory**) | Reuse exact policy functions; independently regenerated seeds reproduce specific rows and same truths | Incorrect policy versions, fragile RNG or truth misalignment |
| Numerical integrity (**mandatory**) | Finite inputs/coefficients/values, rank/conditioning diagnostics, no silent fallback/clipping | NaNs, numerical instability, changed estimand |
| MC accounting (**mandatory**) | Expected 9 estimates/replication, 27k core / 54k full, correct B and uniqueness | Missing methods, duplication, off-by-one indexing |
| Convergence/simulation checks (**mandatory**) | Bias estimates compatible with theory within *predefined MCSE-aware tolerances*; empirical IPW SD/`sqrt(n)` patterns | Gross formula or RNG defects; not an automatic assertion of DR RMSE ranking |
| Theoretical IPW SD (**supporting**) | Evaluate moment expression and compare observed SD within uncertainty | Variance/moment derivation error, implementation mismatch |
| Bootstrap MCSE (**supporting**) | Paired whole-replication bootstrap; compare delta-method approximation when stable | Wrong resampling unit, broken covariance structure |
| Regression diagnostics (**supporting**) | True-mean MSE observed and under each policy | Inadequate outcome approximation, wrong target-prediction path |
| Contrast algebra (**supporting**) | Exact `3, 3.5, 0.5` truths and pairwise differences on a toy row | Incorrect contrast orientation or failure to preserve pairing |
| Clean-run reproduction (**mandatory**) | Two clean runs with same environment/config/seed produce identical files or semantically identical numerical tables | Hidden RNG, state, version, or output-order dependence |

**Statistical threshold policy:** Formal numerical tolerances, conditioning thresholds and MCSE-aware acceptance bands are **Phase 3 implementation details requiring justification**. Do not hard-code an arbitrary acceptance tolerance or treat an expected finite-sample random fluctuation as conclusive evidence of a bug. Fail deterministic identity/formula tests strictly within appropriate floating-point precision; classify Monte Carlo diagnostics probabilistically.

**Diagnostic triage (DEC-022):** `confirmed implementation/mathematical bug` → correct, document, rerun affected conditions; `plausible finite-sample behavior` → retain and explain; `unresolved anomaly` → flag and withhold unsupported conclusions. Never silently delete inconvenient replications.

---

## 9. Unresolved issues, assumptions, and specification defaults

No **critical methodological decision** remains open under the approved scope. Administrative confirmations and lower-level engineering defaults remain; these must not be mistaken for new research questions.

| ID | Issue / assumption | Current status | Risk if incorrect | Needed resolution | Blocks Phase 3? |
|---|---|---|---|---|---|
| **OPEN-01** | Exact presentation slot, duration, delivery and submission logistics | Provisional Dec 9; instructor directs student to class homepage | Results/slides may not be ready on actual date | Verify current schedule and assignment logistics | **No**, but time-sensitive |
| **OPEN-02** | Exact repository path, naming, Python version, environment/lockfile, plotting/test packages | Modular Python approach selected; specific stack defaults not frozen | Hard-to-reproduce environment | Choose and pin in `SPEC.md` | **No** |
| **OPEN-03** | Base RNG seed and deterministic mapping into condition/replicate/train/eval streams | Separation and stable integer IDs fixed; exact ID mapping not selected | Hard-to-reproduce independent runs | Define explicit seed schema + tests in `SPEC.md` | **No** |
| **OPEN-04** | Matrix-conditioning thresholds, float tolerance, statistical sanity-check acceptance bands | Checks mandatory; numerical cutoffs intentionally unchosen | False failures or undetected bugs | Document justified values/pilot power in `SPEC.md` | **No** |
| **OPEN-05** | Exact file formats, folder paths and schema for secondary outputs | Minimum primary columns and retention agreed | Confusing or non-auditable artifacts | Specify stable CSV/Parquet/JSON choices, keys and metadata | **No** |
| **OPEN-06** | Actual runtime/memory and whether all Level 2/3 tasks fit | Full plan ~14 million generated rows, no benchmark yet | Optional tasks may overrun available time | Run small vertical-slice pilot; enforce agreed priority gates | **No**; **Level 1 execution is mandatory** |
| **OPEN-07** | Whether every Level 2 and unequal-logging Level 3 analysis will be finished | Explicitly optional/deferred if needed | Incomplete originally planned third figure or summary | Record completed analysis set honestly and adapt figures | **No** |
| **OPEN-08** | Exact theoretical-IPW moment integration implementation | Formula chosen; symbolic vs independently verified quadrature not fixed | Inaccurate variance benchmark | Select/verifiably implement if Level 2 pursued | **No** |
| **OPEN-09** | Original project title includes “Policy Learning” while RQ1 is omitted | Historical approved title retained for continuity | Readers may expect learned-policy results | Either retain with prominent RQ2-only scope or obtain cosmetic title revision | **No** |
| **OPEN-10** | Final report length/format, slide count, final repository submission mechanism | Not established by verified primary guidance in sources reviewed | Missing delivery requirement | Check current class homepage/instructor instructions | **No** for methods; mandatory before submission |
| **OPEN-11** | Exact date of first valid end-to-end implementation and extension cutoff | Internal milestones proposed; dates are planning targets | Schedule slip | Adjust implementation schedule without changing scientific design | **No** |

### Explicit modeling assumptions, not unresolved choices

- Context variables and decision points are independent by construction; not empirical claims about patients.
- Randomization is correctly implemented and known; positivity holds for the simulated context/action support.
- The specified conditional mean and beta reward distribution define the synthetic truth; their parameters are not estimated from real data.
- Fixed target policies are independent of evaluation outcomes.
- Separate training/evaluation data are independently generated; OLS nuisance fitting uses only training rows.
- The bounded reward is continuous; zero activity minutes are not a possible exact simulated observation.
- Outcomes reflect a single proximal window; there is no long-term effect or participant trajectory.

---

## 10. Scope exclusions and amendment policy

**Explicitly excluded from the frozen project:** RQ1 testing, learned/optimized contextual-bandit policies, regularized policy-learning pipelines, deep RL, additional bandit algorithms, stochastic target-policy exploration, direct-method estimator comparisons, estimated or deliberately misspecified logging propensity, self-normalized IPW, time-varying confounding, longitudinal MRT dependence, missingness/nonadherence modeling, real-patient analysis, external validation, fairness/subgroup claims not supported by data, clinical deployment, reminder-delivery app, dashboard/UI, large hyperparameter searches, broad simulation sweeps, formal coverage claims, and unsupported causal/clinical claims.

**Not a reversal of the proposal:** The original proposal's learned-policy work is intentionally **deferred** under an instructor-aligned student narrowing decision. Reintroducing it would be a **new, explicit scope amendment** with a revised experimental/estimand/validation plan, not an implicit “optional extra” during Phase 3.

**Optional within the frozen project:** The Level 2 supporting analyses, the Level 3 unequal-logging scenario, and non-primary supplementary tables. Deferral is documented **before** peeking at unfavorable findings; any omission after partial execution must be explained transparently.

**Amendments versus corrections:** A correction to wrong weighting, wrong truth, wrong counterfactual matrices, seed contamination, or incorrect data generation is **mandatory defect remediation** and may require reruns. Adding an estimator, changing DGP coefficients, changing policy definitions, or changing the sample/replication design is a scientific amendment requiring clear rationale and versioning; not justified by a desire to improve results.

---

## 11. Phase 3 handoff — consequences for `SPEC.md`

The following is a **checklist of specification obligations**, not the specification itself.

### A. Mathematics and estimands

- [ ] Reproduce the exact context distribution, conditional mean, beta-shape equations and support.
- [ ] Define action encodings, both logging probability functions, and the observed-action propensity function.
- [ ] Define each deterministic policy and its true population value algebraically.
- [ ] Specify exact ordinary IPW and both DR score formulas; identify correct residual and prediction actions.
- [ ] Specify finite-sample RMSE/bias/SD/MCSE formulas, paired errors and optional bootstrap-theory diagnostics.
- [ ] State known-propensity identification assumptions and one-step synthetic-population limitations.

### B. Data contracts and schemas

- [ ] Specify generation and schema for simulated contexts `C1,C2,C3`, binary `A`, propensity `e(A|C)`, outcome `R`, and stable replication metadata.
- [ ] Specify independent train/eval roles and ensure dataset access rules prevent leakage.
- [ ] Define the exact 7-column full and 5-column reduced OLS designs and counterfactual design constructors.
- [ ] Define the required primary estimate schema from DEC-023, uniqueness constraints and optional linked run metadata.
- [ ] Define separate schemas for 27/54-row primary summaries, model MSE diagnostics, contrast summaries, figures and validation logs.

### C. Module/function responsibilities

- [ ] `simulation.py`: context, action/propensity and reward generator; truth functions.
- [ ] `policies.py`: fixed policy definitions and action-output validation.
- [ ] `estimators.py`: IPW/DR scores, explicit design matrices, OLS solve and counterfactual predictions.
- [ ] `metrics.py`: bias/SD/RMSE/MCSE, optional bootstrap, contrasts and nuisance-model diagnostics.
- [ ] `experiment.py`: condition/replication orchestrator, pairing rules, result collector and failure reporting.
- [ ] `run.py`: one reproducible CLI or documented entry point, config/seed selection and output writing.
- [ ] `tests/`: deterministic units, integrations, statistical checks and clean-run reproducibility tests.
- [ ] `README.md` and environment manifest: exact commands, design constraints, output interpretation and rerun guidance.

These are recommended **responsibility boundaries**, not an instructor-imposed module-name convention; equivalent documented organization is acceptable.

### D. Configuration and versioning

- [ ] Centralize the **frozen** numerical parameters and factor grid without allowing result-dependent edits.
- [ ] Implement explicit Level 1, Level 2 and Level 3 switches, with Level 1 always executing in a complete final run.
- [ ] Record `experiment_id`, `design_version`, run seed, stream-ID rules, git revision if used, dependencies, timestamp and condition grid.
- [ ] Specify deterministic serialization ordering and output-overwrite/collision policy so experiments cannot be mixed silently.
- [ ] Provide small smoke-test settings only as **test configurations**, never misrepresent them as final 1,000-replication results.

### E. Testable acceptance criteria

- [ ] Demonstrate hand-verified IPW/DR toy examples, analytic truths, policy outputs and counterfactual interaction terms.
- [ ] Show rank/conditioning and reward/propensity support validations; specify justified numerical thresholds.
- [ ] Demonstrate train/eval nonleakage and stable deterministic seeds across reruns.
- [ ] Require exact expected replication and estimate record counts and no missing/nonfinite primary output rows.
- [ ] Require MCSE-aware stochastic sanity checks; do **not** hard-code a claim that DR necessarily has smaller RMSE.
- [ ] Describe a diagnostic failure protocol, bug log, versioned reruns and which failures block final reporting.

### F. Deliverables and presentation/report handoff

- [ ] Produce the primary numerical table and the two core figures; conditionally the third logging figure if unequal logging is completed.
- [ ] Save all primary replication-level estimates, summaries, tested configurations and diagnostic artifacts.
- [ ] Separate optional diagnostics from primary RQ2 findings; label incomplete levels explicitly.
- [ ] Maintain a clear claims/limitations inventory (synthetic data; one-step; known propensities; no clinical or external validation).
- [ ] Document AI tools used, student review, model/environment versions and reproducible execution.
- [ ] Treat this as **technical planning material**; the student independently authors submitted report prose. Do not transform this checklist into prewritten report paragraphs.

### Phase 3 boundaries

`SPEC.md` must concretize interfaces, schema field types, seed derivation, numeric tolerances, file paths, tests and acceptance criteria. It must **not silently introduce** learned policies, new estimators, new outcome/logging distributions, or additional primary experiments. If a material contradiction emerges, document it as an amendment request rather than quietly changing the frozen design.

---

## 12. Timeline and delivery constraints

| Date | Authority | Milestone / consequence |
|---|---|---|
| **Nov 21, 2026** | Student decision | Phase 2 freeze and approval of this record. |
| **Nov 29, 2026** | Prior internal planning target, **adjustable** | Simulator and tests / first complete vertical slice; do not regard as a course deadline. |
| **Dec 3, 2026** | Phase 2 working target, **adjustable** | Validate and finish Level 1 balanced-logging experiment. |
| **Dec 5, 2026** | Prior internal planning target, **adjustable** | Level 3 unequal-logging extension only if Level 1 is valid and time permits; analysis/repository freeze target. |
| **Dec 9, 2026** | Instructor **provisional** statement | Presentation *should* occur; verify against the class homepage and adjust development priorities. |
| **Dec 15, 2026, 11:59 p.m. ET** | Available course guide | Final implementation, presentation, and student-authored report due. |

**Critical execution path:** fix data contracts and seeds → implement DGP and analytical truth → validate IPW/DR on toy cases → implement stable OLS/counterfactual predictions → run a small independent-data vertical slice → validate entire Level 1 simulation and outputs → summarize/plot/interpret → perform Level 2 diagnostics if feasible → Level 3 unequal logging if feasible → verify delivery format and finalize human-authored reporting. The 3/5/9 dates are planning aids, not additional methodological commitments.

---

## 13. Academic integrity, responsibility, and citation

- The course permits AI-supported brainstorming, information finding, code development/debugging, outlines, proofreading and instructor-permitted slide assistance, with **attribution as required**.
- The student must independently check mathematical claims, run and inspect code, interpret actual simulation outputs, and defend conclusions.
- **No AI-authored complete sentences/paragraphs/sections for the submitted term-project report.** Use AI for technical outlines, critique, code support and feedback on student-written prose.
- For group-assigned work, honor the course rule requiring the group's agreement before AI completes an individually assigned component.
- This file is a methodological **decision artifact**, not experimental evidence or text intended to be pasted into a graded report.
- No citations, datasets, results, code execution outcomes, or instructor approvals beyond those in the supplied records are invented here.

---

## 14. Phase 2 completion assessment and sign-off

**Assessment: READY for Phase 3 technical specification.**

**Why:** All critical scientific choices are fixed: sole RQ2, independent synthetic DGP, numerical reward mechanism, deterministic policies, analytical truths, known logging, positivity, correct IPW/DR formulas, independent nuisance training/evaluation, sample/replication grid, precision/accuracy metrics, validation safeguards, optional extension hierarchy, reporting scope, and scientific limitations. No unresolved methodological contradiction prevents drafting `SPEC.md`.

**What remains:** Administrative schedule verification, software/configuration defaults, explicit numerical tolerances, actual runtime measurements, and decisions about completing deferrable Level 2/3 analyses. These are **nonblocking** Phase 3 implementation or project-management details, not reasons to reopen the scientific interview.

**Freeze confirmation:** The student explicitly approved proceeding without additional methodological questions and requested `INTERVIEW_DECISIONS.md`. Any later scientific change must be recorded as an explicit, justified amendment; confirmed errors must be corrected and affected runs regenerated.

**Next authorized action:** Use this record as the primary input to Phase 3 **when separately requested**. Do not automatically create `SPEC.md`, `PLAN.md`, implementation code, or student-submission prose.
