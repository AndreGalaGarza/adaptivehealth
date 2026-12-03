**Owner-authorized execution amendment — 2026-12-01 (controlling):** The owner confirms G1–G7 personal approval gates were internal planning choices and revokes their use as execution prerequisites, including mandatory signatures, independent human hand calculations, and approval questionnaires. Historical gate wording and records below are retained for traceability and are superseded to that extent. G1–G7 now name technical validation milestones only: their substantive deterministic, provenance, reproducibility and statistically justified checks remain required, with documented triage of stochastic anomalies. Agents may conduct and record technical reviews without claiming human approval. Tutored IPW/DR calculations retain their truthful attribution and automated fixture evidence. TEST-015 actual output-row exclusion remains due at T15; TEST-022 actual run-context failure logging remains due before the T17 saved smoke; both require independent technical verification at T18. No unexecuted check is passed. Optional T29–T35 remain out of scope absent explicit authorization. Preserve genuinely applicable course requirements, truthful AI attribution, and student authorship and interpretation of the final report. This amendment changes no scientific design or final scientific acceptance criterion. See `evidence/owner-execution-amendment-2026-12-01.md`.

# AdaptiveHealth — Phase 3 Technical Specification (`SPEC.md`)

## 1. Document status, version, and sources

| Field | Value |
|---|---|
| Document | `SPEC.md` — internal engineering/scientific specification; **not** final-report prose |
| Status | **Phase 3 specification; design frozen, implementation not begun** |
| Specification version | `1.0.0` |
| Frozen methodological design | `INTERVIEW_DECISIONS.md`, DEC-001–DEC-031, confirmed November 21, 2026 |
| Scientific task | RQ2: repeated-simulation accuracy of offline policy-value estimators |
| Implementation status | No code, results, or validation execution asserted by this document |
| Scope levels | **Level 1 mandatory**; **Level 2 supporting/deferrable**; **Level 3 unequal-logging extension/deferrable** |
| Change control | Defect correction: document, version, rerun affected outputs. Scientific redesign: explicit student amendment before implementation. |

**Source and authority map.** `INTERVIEW_DECISIONS.md` (Phase 2) controls selected methods, numerical scientific parameters, priorities, and exclusions. `FEEDBACK_INTEGRATION.md` (Phase 0) records the instructor's *actual* five answers and the distinction between clarification and advice; `PROJECT_DESCRIPTION.md` (Phase 1) is provisional context. `BIOSTAT 830 AdaptiveHealth Final Project Proposal.md` records the historically approved, broader RQ1/RQ2 proposal. `Syllabus - BIOSTAT 830 (AI Statistically Speaking).md` is an available **course guide distilled from the syllabus**, not an independently verified copy of the original syllabus; current Canvas/class-homepage details control if they differ.

- **Instructor clarification, not a methods mandate:** a working, reasonably documented code repository is sufficient; an app is not required (FB-001). AI-assisted coding/debugging and slides are permitted subject to student responsibility (FB-002/003).
- **Instructor recommendation adopted by the student:** prioritize RQ2 (FB-004/005 and DEC-001). This is not an instructor prohibition of RQ1.
- **Approved-proposal history:** independent simulated decision points, three contexts, binary randomized reminders, reward in next-hour activity minutes, simulator truth, IPW/DR, and repeated assessment. The original learned-policy/RQ1 commitment was expressly **deferred** in Phase 2 rather than silently deleted from project history.
- **Phase 2 student choices, not instructor-approved numerical requirements:** every DGP coefficient, beta concentration, three policies, two OLS designs, size/replication grid, logging extension, metrics and analysis priority (DEC-001–031).
- **Technical defaults proposed in this specification:** directory and file names, seed namespace, diagnostic numerical tolerances, schema format, Python/package choices, and exception taxonomy. These are engineering conventions, **not** newly selected scientific parameters.

**Pre-drafting consistency audit:** all three mandatory sources were examined completely; the original proposal and course guide were consulted. No blocking inconsistency was found. The original title's “Policy Learning” does **not** authorize a learning implementation, and the two-scenario design is not a mandate to run Level 3. Outstanding administrative confirmations are listed in §24.

## 2. Project objective and scientific scope

**Sole active research question (verbatim):** “How accurately do IPW and DR estimate policy values using simulated randomized intervention data?” (DEC-001, adopted FB-004/005.)

**Statistical task:** Estimate a *fixed population mean reward under each prespecified policy* from randomized, logged, one-step synthetic mobile-health decision records. Assess finite-sample estimator error across independently regenerated evaluation and nuisance-training datasets.

**Separate objects — do not conflate:**

| Object | Status/definition | Where represented |
|---|---|---|
| (1) Policy-learning performance | **Not studied**: no trained policy, selection/ranking rate, RQ1 experiment, or learned-policy training set | Exclusion in config, policies, tests and README |
| (2) True policy value | Population target `V(policy_id)` equal to exact **16, 19, or 19.5 minutes**, independent of a simulated evaluation dataset | Immutable analytical truth mapping; `truths.csv` / `true_value` |
| (3) Offline policy-value estimate | `estimate` calculated by `ipw`, `dr_full`, or `dr_reduced` using **one held-out evaluation sample** | Per-replication `estimates.csv` |
| (4) Estimator bias/variance/accuracy | Distribution of `estimate − true_value` **across B=1000 independent replications** for each condition and policy | `summaries.csv`, RMSE/bias figures |

Synthetic observations are *independent decisions*, not observations nested within users, a real HeartSteps dataset, real clinical measurements, or longitudinal trajectories. Reward is a continuous synthetic activity-minute variable, not evidence of clinical benefit. Target actions are “send reminder” (1) or “no reminder” (0).

**Scope ladder:** Level 1 is balanced logging and all mandatory correctness, reproducibility, numerical outputs and two figures. Level 2 adds theory/precision/model-fit/contrast diagnostics only **after** a valid Level 1. Level 3 adds a prespecified unequal-logging scenario only **after** Level 1; it never changes Level 1 parameters or estimators. If unexecuted, label outputs “core-only”; no blank pseudo-results.

## 3. Requirements and traceability register

Source keys: `DEC-###` = student-confirmed Phase 2 decision, `FB-###` = quoted instructor response, `PROP` = original approved proposal, `COURSE` = available syllabus-derived guide, `ENG` = *technical recommendation in this specification*. Priority `M` = mandatory for Level 1; `C` = conditional upon enabled Level 2/3; `O` = optional non-gating convenience. Verification is via exact test IDs defined in §19; a test may check several requirements.

| Requirement | Source | Priority | Description | Verification method | Acceptance criterion |
|---|---|---|---|---|---|
| REQ-001 | DEC-001; FB-004/005 | M | RQ2 only; no learned-policy training | TEST-001 | no policy fitter or RQ1 output |
| REQ-002 | DEC-003–006 | M | Exact independent context and beta-reward DGP | TEST-002–005 | parameter identities, ranges and distributional checks |
| REQ-003 | DEC-012; PROP | M | Balanced known 0.5/0.5 logging, recorded consistently | TEST-006/007 | exact propensities and stochastic assignment checks |
| REQ-004 | DEC-002 | M | Exactly three fixed deterministic target policies | TEST-008 | binary outputs and probability one-hot rows |
| REQ-005 | DEC-005/017 | M | Population analytical truths 16,19,19.5 | TEST-009 | algebraic values and contrasts exactly match |
| REQ-006 | DEC-007/024 | M | Two separately refitted OLS nuisance models with ordered design matrices | TEST-010–012 | shapes, rank, counterfactual predictions |
| REQ-007 | DEC-008/019 | M | Independent nuisance training and held-out evaluation | TEST-013/014 | lineage restrictions and reward perturbation invariance |
| REQ-008 | DEC-007/012/025 | M | Known propensities; only three primary estimators; no propensity fitting or DM | TEST-001/015 | permitted identifiers only |
| REQ-009 | DEC-020 | M | Ordinary non-normalized Horvitz–Thompson IPW | TEST-016/017 | hand calculations and weight denominator |
| REQ-010 | DEC-007 | M | DR-full and DR-reduced use exact augmentation formula | TEST-018/019 | toy scores and fitted-model path |
| REQ-011 | DEC-012/020 | M | Positivity and correct observed-action probability lookup | TEST-006/020 | all enumerated action/context cells |
| REQ-012 | DEC-006/024 | M | No clipping or forced range for nuisance predictions/estimates | TEST-021 | out-of-range test fixture preserved |
| REQ-013 | DEC-009/010 | M | Core `n_train=n_eval` in {500,1000,2000}, B=1000 per size | TEST-023/032 | 3000 replications; 27,000 primary rows |
| REQ-014 | DEC-019 | M | Same evaluation rows shared across all methods/policies within replication | TEST-024 | common evaluation lineage/pairing |
| REQ-015 | DEC-019/023 | M | Independent seed streams across conditions/replications/splits; replayable | TEST-025/026 | stable unique IDs and regeneration |
| REQ-016 | DEC-011 | M | Per-cell bias, empirical SD/variance, RMSE and MCSE of bias | TEST-027–029 | exact toy summaries and B denominators |
| REQ-017 | DEC-017/023 | M | Every estimate joins to exact policy-specific population truth | TEST-030 | unique join, no evaluation-sample truth substitution |
| REQ-018 | DEC-023; ENG | M | Typed validated results, primary summaries and experiment metadata | TEST-031/033 | schemas, keys, manifest and no missing values |
| REQ-019 | DEC-023 | M | Exactly 9 primary estimates/replication; no duplicate or omitted rows | TEST-032 | expected counts and unique composite keys |
| REQ-020 | DEC-015 | M | Main summary table and core RMSE + bias-with-MCSE figures | TEST-034 | 27 rows; required file existence/label data checks |
| REQ-021 | DEC-013/022 | M | Deterministic and statistically justified scientific checks with triage | TEST-035/036/048 | recorded results; anomalies investigated |
| REQ-022 | DEC-014/023 | M | Working modular script/CLI, deterministic writes, output isolation | TEST-033/047 | complete smoke run and manifests |
| REQ-023 | DEC-030; PROP | M | No real-world/longitudinal efficacy assertions; preserve caveats | TEST-039 | interpretation checklist in docs |
| REQ-024 | COURSE; FB-001/002/003 | M | Reasonably documented code and AI-use attribution; student owns conclusions/report | TEST-037/038 | required docs and authorship checks |
| REQ-025 | DEC-022/031 | M | Freeze design; log confirmed defects; never silently discard runs | TEST-036 | injected failure aborts and leaves an audit record |
| REQ-026 | ENG; DEC-014 | M | Central typed configuration, scientific constants locked in final mode | TEST-046 | strict validation, immutable run identity |
| REQ-027 | DEC-013/024 | M | Validate all shapes, finiteness, rank and numeric failure conditions | TEST-011/022 | malformed and singular cases fail loudly |
| REQ-028 | DEC-013/019 | M | Scientific RNG/statistical sanity checks, not per-dataset closeness | TEST-003/005/007/048 | prespecified uncertainty bands |
| REQ-029 | DEC-028 | M | Separate Level 1 from deferrable Level 2 and Level 3 | TEST-001/034/047 | core-only succeeds without optional artifacts |
| REQ-030 | DEC-012/016 | C | **Level 3:** unequal logging 0.2/0.8 by availability | TEST-040 | exact propensities and 54,000-row completed grid |
| REQ-031 | DEC-018 | C | **Level 2:** theoretical IPW variance/SD check | TEST-041 | independent moment identity, uncertainty-aware comparison |
| REQ-032 | DEC-021 | C | **Level 2:** 1000 paired replication bootstrap draws for RMSE MCSE | TEST-042 | complete-row resampling and deterministic draw reproduction |
| REQ-033 | DEC-026/027 | C | **Level 2:** observed-action and target-policy nuisance MSE | TEST-043 | correct true conditional mean and prediction path |
| REQ-034 | DEC-011/029 | C | **Level 2:** paired error comparisons and three policy contrasts | TEST-044 | correct orientations/truth and covariance retained |
| REQ-035 | DEC-001/025/031 | M | Never implement excluded algorithm families or UI | TEST-045 | exclusion checklist and import/CLI surface audit |
| REQ-036 | COURSE; FB-003 | M | Presentation, implementation, student-written report and verified logistics | TEST-049 | human deliverables checklist; `*` completion is a **submission** gate, not a software-test gate |

The test matrix in §19 exhaustively maps all mandatory IDs above. No optional Level 2/3 test is allowed to block an otherwise valid Level 1 **unless that feature was enabled and represented as completed**; enabled features must pass their own tests before being reported.

## 4. Mathematical notation and assumptions

| Symbol | Meaning and indexing |
|---|---|
| `s` | Logging scenario: `balanced` (mandatory) or `unequal` (Level 3) |
| `n` | Common `n_train=n_eval`, condition value in {500,1000,2000} |
| `b` | Replication index, **1,…,1000**, reset within each `(s,n)` |
| `i` | Observation index, **0,…,n−1**, within each independently generated split |
| `C_i=(C1_i,C2_i,C3_i)` | Context: recent activity in minutes, exercise opportunity, evening indicator |
| `A_i ∈ {0,1}` | Logged randomized action, 1 = reminder |
| `R_i ∈ (0,60)` | Simulated next-hour activity minutes; continuous bounded draw |
| `e_s(a|c)` | **Known** logging probability of action `a` conditional on context `c` |
| `e_i=e_s(A_i|C_i)` | Logged propensity for the **realized action**, not necessarily `e(1|C_i)` |
| `μ(c,a)` | True conditional reward mean `E[R|C=c,A=a]` |
| `τ(c)` | Synthetic contextual action effect `μ(c,1)−μ(c,0)` |
| `π_k(c)` | Fixed deterministic target action for `policy_id=k∈{never,always,available}` |
| `p_k(a|c)` | One-hot target-policy probability `1{a=π_k(c)}` |
| `m̂_{b,t}(c,a)` | Fitted OLS conditional mean, nuisance type `t∈{full,reduced}`, trained only on `train(s,n,b)` |
| `V_k` | Exact target-population policy value, invariant in `s,n,b` |
| `V̂_{s,n,b,j,k}` | Held-out estimate for estimator `j∈{ipw,dr_full,dr_reduced}` |
| `E_{s,n,b,j,k}` | Estimation error `V̂_{s,n,b,j,k}−V_k` |
| `B` | Independent replications per condition = 1000 in final experiment |

**Assumptions by construction:** (i) IID decision points within each split, independent across split/replication/condition streams; (ii) context components mutually independent; (iii) conditional randomization with **known and correctly logged** `e_s`, `A ⟂ (R(0),R(1)) | C` under the synthetic structural mechanism; (iv) consistency, single-version action, and no interference within this toy one-step world; (v) positivity for both actions; (vi) stable DGP and fixed target policies; (vii) independently fitted nuisance functions. No missing values, clustering, adherence, longitudinal histories or real-world transportability assumptions are modeled.

The `true_value` is **not** `mean_i μ(C_i,π(C_i))` on the evaluation sample. All reported `estimate`, `true_value`, bias, SD and RMSE are measured in **minutes**, except variance/MSE in **minutes²**; MCSEs of bias/RMSE are in minutes.

## 5. Data-generating process

**Independent context generator (DEC-004):**

\[
C_1\sim\operatorname{Uniform}(0,60),\quad C_2\sim\operatorname{Bernoulli}(0.5),\quad C_3\sim\operatorname{Bernoulli}(0.5),\quad C_1\perp C_2\perp C_3.
\]

`C1`: `float64`, minutes, mathematical range `[0,60]`; `C2,C3`: `int8`/integer-valued, values {0,1}; `C2=1` = available; `C3=1` = evening. No rounding, missingness, cross-component dependence, identity or repeated-measures index. RNG: per-split `numpy.random.Generator(PCG64(SeedSequence(...)))` with independent context stream (§18). Deterministic pure functions must calculate `μ` and beta shape parameters without consuming RNG state.

**True conditional mean (DEC-003/005):**

\[
\begin{aligned}
\mu(c,a)&=10+0.10c_1+4c_2+2c_3+a(-2+8c_2+2c_3),\\
\mu(c,0)&=10+0.10c_1+4c_2+2c_3,\\
\tau(c)&=-2+8c_2+2c_3.
\end{aligned}
\]

| `C2` | `C3` | `τ(c)` minutes |
|---:|---:|---:|
| 0 | 0 | −2 |
| 0 | 1 | 0 |
| 1 | 0 | +6 |
| 1 | 1 | +8 |

Across valid `c,a`, `8 ≤ μ(c,a) ≤ 30` minutes; at continuous endpoints this is the attainable *mean range*, not the reward support.

**Complete conditional reward distribution (DEC-006):** For each independently assigned action,

\[
q(c,a)=\mu(c,a)/60,\quad \alpha(c,a)=20q(c,a),\quad
\beta(c,a)=20[1-q(c,a)],\quad R\mid(c,a)\sim60\,\mathrm{Beta}(\alpha,\beta).
\]

\[
E[R\mid c,a]=\mu(c,a),\qquad
\operatorname{Var}(R\mid c,a)=\frac{\mu(c,a)[60-\mu(c,a)]}{21},\qquad
E[R^2\mid c,a]=\mu(c,a)^2+\frac{\mu(c,a)[60-\mu(c,a)]}{21}.
\]

Mathematical support is `0<R<60` with no point mass at zero or sixty. No clipping, rounding, truncation, zero inflation, or extra noise. Verify `0<q<1`, `alpha>0`, `beta>0`, finite draws and valid support. The simulated reward itself is **not** identical to `μ` and may differ substantially from its mean. The DGP's true mean **must** match `truth` and diagnostic functions bit-for-bit under the same formula, not a different unbounded latent mean.

**Observed record:** `O_i=(C_i,A_i,R_i,e_s(A_i|C_i))`, optionally storing `e1=e_s(1|C_i)` for auditing. Record metadata identifies split role, condition and replication; `sample_id` is a lineage label, **not** a participant identifier.

## 6. Logging policy and propensity mechanism

| Scenario | `e_s(1|c)` | `e_s(0|c)` | Priority |
|---|---|---|---|
| `balanced` | 0.5 | 0.5 | Level 1 **mandatory** |
| `unequal` | 0.2 if `c2=0`, else 0.8 | `1−e_s(1|c)` | Level 3 **conditional** |

Generate `A_i | C_i ~ Bernoulli(e_s(1|C_i))`; write `e1_i` and `e_logged_i = A_i*e1_i + (1−A_i)*(1−e1_i)` from the **same immutable probability vector used to draw A**, with no recomputation via estimated propensities. Verify all target-supported actions have probability ≥0.2 in the full two-scenario design (balanced =0.5), and all recorded denominators finite and >0.

In `unequal`, enumerated values: `C2=0,A=0 → e_logged=.8`; `C2=0,A=1 → .2`; `C2=1,A=0 → .2`; `C2=1,A=1 → .8`. The `available` target selects the action with logging probability .8 in both context groups; this **does not** imply every target has improved precision under imbalance. Use `e_logged`, **never a hard-coded 0.5 or unconditional `e1`**, in estimation. No propensity estimation, smoothing, winsorization, weight clipping or inverse odds weighting.

## 7. Target policies and optional policy learning

Policies are **fixed deterministic pure functions** of context; no fit state, RNG or evaluation reward dependence (DEC-001/002).

| `policy_id` | `π(c)` target action | `p(a|c)` | Version |
|---|---|---|---|
| `never` | `0` | `1{a=0}` | `policy_v1` |
| `always` | `1` | `1{a=1}` | `policy_v1` |
| `available` | `c2` | `1{a=c2}` | `policy_v1` |

Interface returns `actions: int[n]` and, if probabilities are requested, `probs: float64[n,2]` whose columns index `a=0` and `a=1`, with every row exactly one-hot and summing to 1. `π(c)` is independent of `c1,c3` except through `available`'s use of `c2` alone. The three policy IDs and their order are fixed for deterministic serialization. Preserve exact alignment with input rows.

**Excluded:** learned-policy regularized regression, tuning, train/validation split for policy optimization, learned policy objects, stochastic target exploration, contextual-bandit training, and performance of learned policy. The theoretical generic policy-probability interface exists only to make indexing/test semantics explicit; it is **not** authorization to add stochastic targets. Consequently there is **no** replication-specific learned policy value `V(π̂_b)` in this experiment.

## 8. Policy-value estimands

For an arbitrary fixed target probability function (notation only),

\[
V(\pi)=E_{C\sim P_C}\left[\sum_{a=0}^1 p_\pi(a\mid C)\mu(C,a)\right].
\]

For each *selected deterministic* `π_k`, `V_k=E_{C~P_C}[μ(C,π_k(C))]`, where `P_C` is exactly §5's population distribution, **not** the logged sample's empirical context distribution. The estimand does not depend on which logging policy provided data because both satisfy randomization/positivity and have the same context/reward generator.

**Identification within synthetic model:** conditional randomization, consistency, positivity and integrability yield `V(π)=E[ p_π(A|C)R / e_s(A|C)]`. No inference about actual intervention outcomes follows. The experiment compares methods for estimating the **same** population policy values in each `(s,n)` condition, not a sample-average causal effect or a policy-choice optimization problem.

## 9. True-value computation

**Mandatory: exact analytical expectations. No reference Monte Carlo.** Since `E[C1]=30`, `E[C2]=E[C3]=1/2`, `C2²=C2` and contexts are independent:

\[
\begin{aligned}
V_{\mathrm{never}}&=10+0.1(30)+4(0.5)+2(0.5)=\boxed{16},\\
V_{\mathrm{always}}&=16+E[-2+8C_2+2C_3]=16-2+4+1=\boxed{19},\\
V_{\mathrm{available}}&=16+E[C_2(-2+8C_2+2C_3)]\\
&=16-2(0.5)+8(0.5)+2(0.5)(0.5)=\boxed{19.5}.
\end{aligned}
\]

Also, exact prespecified pairwise truths are `always − never = 3`, `available − never = 3.5`, and `available − always = 0.5` minutes. Independent algebraic test: enumerate the four equally likely `(C2,C3)` values and integrate the **affine-in-`C1`** conditional mean as `[μ(0,c2,c3,a)+μ(60,c2,c3,a)]/2` for each target action. This must reproduce all three exact values to floating-point precision. This independent check is not used as a replacement production estimator or as a reward-model fit.

Implement `analytic_policy_value(policy_id) -> float` from closed forms and test against the independent 4-cell average. `truths.csv` contains precisely three rows per design version, with `truth_method=analytic_exact`, `reference_mcse=0` as **mathematical reference uncertainty**, not an assertion that simulated estimates are exact; software float representation is approximate. Do not generate a separate truth stream or spend runtime on a high-precision MC reference. If introducing a learned policy later, `V(π̂_b)` would require a **new approved design** and per-replication truth schema; it is not in this version.

## 10. IPW estimator

For `n=n_eval`, let `t_i=π(C_i)`, `d_i=1{A_i=t_i}`, and `w_i=d_i/e_s(A_i|C_i)`:

\[
\widehat V_{\mathrm{ipw}}(\pi)=\frac{1}{n}\sum_{i=1}^{n}w_iR_i.
\]

**Contract:** `eval` is an immutable `EvaluationBatch` of length `n`; `target_actions` is shape `(n,)` integer values {0,1}; `eval.e_logged` is shape `(n,)` strictly positive finite `float64`. Return one `float64` mean in minutes; optionally return per-row scores for unit tests only (not a fourth estimator). `w_i=0` for a nonmatch; on a match `w_i=1/e_logged_i` (2 under balanced logging, 1.25 or 5 under unequal). Divide by **all evaluation rows**, not only matches; do not divide by sum of weights. No normalization, trimming, estimated propensity, clipping, bootstrap SE or CI is part of this estimator. Importance-weighted sample means can be outside `[0,60]` and must remain untouched.

**Preconditions/errors:** `n>0`; identical row ordering, shapes and run/split identifiers; finite reward and propensity; verified policy; `0<e_logged≤1`. Reject empty arrays, wrong columns, mismatched shapes, wrong lineage, `NaN/Inf`, negative/non-binary actions or `e_logged=0` with typed errors. Do **not** silently drop invalid rows. An all-zero matching indicator produces exactly `0` under ordinary IPW; it is an allowed but improbable finite-sample event, **not** a reason to silently resample, coerce to `NaN` or switch estimators.

**Test invariants:** exact hand example including nonmatching actions; `w` matches enumerated unequal cases; constant reward with all samples matching behaves as the **unnormalized** formula; `estimate` finite if valid; identical inputs yield identical output; no clipping. See TEST-016/017/020/021.

## 11. Doubly robust estimator and nuisance model

For **either** fitted nuisance regression `t∈{full,reduced}`, define observed-action predictions `m̂_i^obs=m̂_t(C_i,A_i)` and target-action predictions `m̂_i^π=m̂_t(C_i,π(C_i))`:

\[
\widehat V_{\mathrm{dr},t}(\pi)=\frac{1}{n}\sum_{i=1}^{n}\left[m̂_i^\pi+\frac{1\{A_i=\pi(C_i)\}}{e_s(A_i\mid C_i)}(R_i-m̂_i^\mathrm{obs})\right].
\]

**One estimator formula, two fitted nuisance instances.** `dr_full` and `dr_reduced` differ **only in the OLS design**; never substitute true `μ` as fitted nuisance and never add oracle DR, direct method, propensity model or cross-fitted DR as a fourth primary estimator. The correct-known logging component gives unbiasedness of held-out DR **conditional on the independently trained nuisance function**, even when reduced OLS omits effect interactions. The reduced model is *deliberately misspecified*, not a failure of randomization; **no DR-vs-IPW variance ordering is guaranteed**.

### 11.1 Frozen nuisance design matrices (DEC-024)

| Type | Ordered `float64` design columns | `p` | Fitting |
|---|---|---:|---|
| `full` | `[intercept, C1, C2, C3, A, A*C2, A*C3]` | 7 | Train only, unpenalized OLS |
| `reduced` | `[intercept, C1, C2, C3, A]` | 5 | Train only, unpenalized OLS |

For each `(scenario,n,b)` fit **both models anew** with `numpy.linalg.lstsq(X_train, R_train, rcond=None)` (or equivalently rank-aware stable QR/SVD). No explicit inverse of `XᵀX`, stochastic optimizer, regularization, hyperparameter tuning or cross-fitting. `intercept=1`; all covariates are used in their **native units**, no standardization, imputation or extra features. There is no RNG in a deterministic OLS fit. Record numerical rank, singular values/condition number, solver configuration and finite coefficients; rank deficiency is a **failure** requiring triage rather than an automatic ridge fit or altered train sample. `n≥500` in the final grid, which makes full rank overwhelmingly likely under these distributions but does not excuse the check.

**Counterfactual prediction contract:** Given immutable context matrix `(n,3)` and a supplied action vector `(n,)`, *construct* the entire design matrix from scratch in the identical column order, recomputing both `A*C2` and `A*C3`. Predict **both actions** for each evaluation context as `m_hat_by_action: float64[n,2]`, columns `A=0,1`. Define `m_hat_obs = m_hat_by_action[arange(n), eval.A]`; `m_hat_target = m_hat_by_action[arange(n), target_actions]`. No stale action-interaction columns, no reward-function oracle lookup, no clipping OLS predictions to the reward range. Check all predicted arrays are finite; separately **log** a count of predictions outside `[0,60]` if present, without changing them.

**Numerical rank and conditioning rules (ENG, not Phase 2 scientific parameters):** `p` is exactly 7 or 5; require `rank==p` according to the documented `lstsq` numerical rank rule; estimate `κ₂(X)=s_max/s_min`. Flag `κ₂(X)≥ε_float64^{-1/2}` (~6.7×10⁷) as a **conditioning warning requiring review**, even when full rank; any `s_min=0`, nonfinite `κ₂`, rank-deficiency or nonfinite coefficient blocks the run. This warning is based on loss of roughly half the available digits, **not** an assertion that an estimator is invalid whenever the warning appears. No automatic sample redraw, feature removal, solver swap or scientific-parameter change.

**Prediction/DR contracts:** fitted nuisance object includes `model_type`, `fit_split_id`, `fit_replication_key`, ordered feature names, `coef: float64[p]`, `rank`, `condition_number`, `model_version`. DR consumes that fitted object and an evaluation batch **with the same condition and replication, but different split role**; it verifies that nuisance lineage is `train` and evaluation lineage is `eval`. Reject model/split/condition mismatch, wrong number of coefficients, invalid action values or nonfinite predictions. DR output is one scalar estimate in minutes plus diagnostic optional arrays/scores. Refit exactly once per model per replication and reuse for all three policies.

### 11.2 Why separation is sufficient here

Conditionally on a fitted `m̂` independent of evaluation data, and on `C=c`, the logged-action expectation of the DR score is:

\[
\begin{aligned}
E[\psi_{\rm DR}\mid C=c,m̂]
&=m̂(c,\pi(c))+\sum_a e_s(a|c)\frac{1\{a=\pi(c)\}}{e_s(a|c)}[\mu(c,a)-m̂(c,a)]\\
&=\mu(c,\pi(c)).
\end{aligned}
\]

Thus `E_eval[V̂_DR | m̂]=V(π)` under the stated design. The estimator's conditional variance **does** depend on nuisance fit and sample size. Neither nuisance fitting nor treatment is inferred from evaluation rewards. Correctness of this formula does not imply DR's empirical SD or RMSE is smaller than IPW's in each finite grid cell.

## 12. Data partitioning and leakage prevention

**One replication:** two independently generated, identically sized *logged* datasets, `train(s,n,b)` and `eval(s,n,b)`. Both have contexts, randomized action, known propensity and reward, but the **role is enforced by types and provenance**. There is no policy-training split, test-set tuning, cross-fitting or independent Monte Carlo truth split.

```mermaid
flowchart TD
    CFG[Immutable config and independent seed keys] --> TR[Generate train logged observations]
    CFG --> EV[Generate eval logged observations]
    CFG --> TT[Analytic truth: fixed DGP + fixed policies]
    TR --> FIT[OLS full and reduced fits]
    FIT --> PRED[Prediction of both actions on eval contexts]
    EV --> PRED
    EV --> IPW[IPW evaluation]
    EV --> DR[DR evaluation]
    PRED --> DR
    POL[Three fixed pure policies] --> IPW
    POL --> DR
    POL --> TT
    IPW --> ROWS[9 primary estimate rows per replication]
    DR --> ROWS
    TT --> ROWS
    ROWS --> SUM[Summaries / figures / validation]
```

| Component | Allowed access | Explicitly forbidden |
|---|---|---|
| DGP | Config + its designated RNG streams; returns a role-specific batch | Using one generated batch in both roles or drawing global RNG |
| `fit_ols` | `TrainingBatch` with train rewards | `EvaluationBatch`, evaluation rewards, true-mean values as training labels |
| Policies | Context arrays only | Reward, estimated values, fitted OLS, training or evaluation outcomes |
| Nuisance prediction | Fitted `OLSModel` + evaluation **contexts/action indices only** | Evaluation rewards, refitting, true `μ` |
| IPW / DR | `EvaluationBatch`, fixed policy; DR also receives fitted nuisance predictions | Training outcomes, modifications to fit objects, result-driven tuning |
| Truth function | Frozen DGP coefficients/context distribution and policy ID | Any individual training/evaluation data row |
| Diagnostics (Level 2) | Eval contexts/actions + true `μ` **only after fitting** | Feeding oracle `μ` into OLS or DR nuisance |
| Aggregator | Valid primary estimate rows and analytical truths | Re-estimating truths from the same evaluation sample |

**Structural safeguards:** distinct `TrainingBatch`/`EvaluationBatch` wrapper dataclasses (or equivalently checked immutable role types); `fit_ols` refuses `role != 'train'`; prediction never takes reward column; `.fit_split_id` must match the current train provenance, `.evaluation_split_id` must differ; immutable policy registry; evaluator signatures exclude train data; generator derives non-overlapping stream keys; aggregator uses key-checked joins. Lineage checks protect software wiring; independent RNG streams protect stochastic independence. A malicious use of the same underlying memory is not proven independent by IDs alone—record RNG lineage and run perturbation tests.

**Required adversarial test:** fix train dataset and fit both models. Replace *all eval reward values* with different valid rewards; verify fitted coefficients, design columns and target predictions remain **exactly the same** while IPW/DR estimates change per their formulas. Replacing train rewards may change fitted coefficients, and must not change the fixed policy actions or analytical truths. Do not reuse evaluation observations for nuisance fitting, including after a failure. No shared evaluation **across** sizes/scenarios; sharing **within** a replication is mandatory for pairing.

## 13. Repeated-simulation design

| Level | Logging | `n_train` = `n_eval` | Replications `B` **per** `(s,n)` | Total primary rows |
|---|---|---|---:|---:|
| 1 (**mandatory**) | `balanced` | 500, 1000, 2000 | 1000 | `1×3×1000×3×3 = 27,000` |
| 3 (**conditional**) | `unequal` in addition to Level 1 | 500, 1000, 2000 | 1000 | **54,000 combined** |

One replication `(s,n,b)` is **one independent pair** of training and evaluation datasets, **two** OLS fits, **three** fixed policies, and **nine** primary estimates. Independent across `b`, scenarios, sizes and split roles; target policies and true values remain fixed for every replication. Within a replication **all nine** estimates use the identical evaluation records, retaining covariance. Training and evaluation each have `n` observations. Required core generates `2×(500+1000+2000)×1000 = 7,000,000` individual synthetic records across its three sizes (not retained by default); full two-scenario design generates 14,000,000.

**Orchestration order (pseudocode only; no implementation):**

```text
validate immutable config and frozen design version
for each requested logging scenario in approved order:
  for n in [500, 1000, 2000]:
    for b in [1..1000]:
      derive independent per-stage train/eval RNG keys
      generate TrainingBatch and EvaluationBatch
      validate DGP, e_logged and lineage
      fit full and reduced OLS only on TrainingBatch
      for each policy in [never, always, available]:
        evaluate target action on same EvaluationBatch
        compute IPW, DR-full, DR-reduced
        join each estimate to analytic V(policy)
        emit exactly nine keyed finite rows per replication
      record fit numerical diagnostics; optional model MSE records
    assert exactly 9000 rows for this condition
    summarize B=1000 independent paired replication vectors
    optional: bootstrap / theory / contrast statistics
write primary outputs and run manifest; run integrity validation
```

**Policy fitting frequency:** never. **Nuisance fitting frequency:** both OLS models once per replication (3000 fits/model for Level 1; 6000 fits/model for full design). **Truth computation frequency:** analytical truth lookup reusable for all conditions; no per-replication truth recalculation from simulated contexts. **Seed derivation:** §18 deterministic identifiers; no shared observations across conditions. **Failure policy:** fail closed if any primary row, fit or validation invariant fails; write failed condition/run metadata and diagnostics; never drop an outlier replication, silently redraw data, change seed to get a nicer estimate, or publish a partial condition as complete. On verified defect, fix/version, regenerate affected data and statistics from prescribed seeds. **Runtime:** 7M generated rows (Level 1); arrays and two small least-squares problems held one replication at a time, writing 27k tidy rows; run a smoke/pilot to measure real elapsed time/memory, not an invented speed guarantee. No need to save all raw records by default.

## 14. Statistical summaries and interpretation boundaries

For each fixed condition `(s,n)`, estimator `j`, policy `k`, and `b=1..B`:

\[
E_b=\widehat V_{s,n,b,j,k}-V_k,\quad
\bar E=B^{-1}\sum_b E_b,\quad
\overline{\widehat V}=B^{-1}\sum_b \widehat V_b.
\]

| Metric | Exact definition | Units / interpretation |
|---|---|---|
| `bias` | `mean(E_b)` | minutes; Monte Carlo estimate of estimator expectation error |
| `empirical_variance` | `sum_b (E_b−mean(E))²/(B−1)` | minutes²; variance of estimates over independent replications |
| `empirical_sd` | square root of empirical variance | minutes; **not** mean square error |
| `rmse` (**primary**) | `sqrt(mean_b E_b²)` with divisor **B** | minutes; root mean squared **estimation error** |
| `mcse_bias` | `empirical_sd / sqrt(B)` | minutes; Monte Carlo uncertainty of empirical bias |
| `mse` (derive, not required as primary output) | `mean(E_b²)` = `rmse²` | minutes²; squared error, not nuisance-prediction MSE |

Check the numerical identity `RMSE² = bias² + (B−1)/B * empirical_variance` to float tolerance. Use `ddof=1` only for empirical variance/SD and `ddof=0` for the mean squared error. Monte Carlo uncertainties arise from **replicated datasets**, not subjects' confidence intervals. RQ2's primary comparison is **RMSE**, with bias/SD/MCSE for transparency; no p-values, policy-choice superiority declarations or coverage claims are implied.

**Paired comparisons** (Level 2): within the same `(s,n,b,k)`, compare squared errors or paired RMSE using the replication vector. Define `D_b=E_{b,j}²−E_{b,j'}²` if reporting paired mean-squared-error differences; differences in RMSE must instead be calculated from the **two complete RMSE functionals**, with paired bootstrap uncertainty. Do not report a difference of unrelated marginal bootstrap samples. **Across** sample sizes or logging scenarios, groups are intentionally *independent/unpaired* (DEC-019), so do not use within-replication paired SEs across these conditions.

**Level 2 optional: bootstrap RMSE MCSE (DEC-021).** For each `(s,n)`, resample `B` **whole replication vectors** with replacement **1000 times**, deterministically seeded independently from DGP streams. Recalculate each `(j,k)` RMSE on each draw; `mcse_rmse = sample_sd(1000 bootstrap RMSEs)`. Reuse identical bootstrap row indices across all `j,k` for valid paired contrasts. A numerical cross-check, only if `Q̄>0`, is `sd(Q)/(2*sqrt(B*Q̄))`, `Q_b=E_b²` (delta approximation). Do not mistake this MCSE for observation-level inferential uncertainty or a nominal 95% CI.

**Level 2 optional: theory IPW SD (DEC-018).** For `Z=1{A=π(C)}R/e_s(A|C)` and `n_eval=n`:

\[
\operatorname{Var}(\widehat V_{\rm ipw})
=\frac{E_C\left[E(R^2\mid C,\pi(C))/e_s(\pi(C)\mid C)\right]-V_k^2}{n}.
\]

This is computable **without numerical MC**: for each of the 4 equally likely `(c2,c3)` cells and target action `a=π(c)`, write `μ(c,a)=k_{c2,c3,a}+0.1C1`; then `E_C1[μ]=k+3`, `E_C1[μ²]=k²+6k+12`, and

\[
E_{C1}[R^2\mid c_2,c_3,a]
=\frac{20(k^2+6k+12)+60(k+3)}{21}.
\]

Average these four second moments **after dividing each by its own** `e_s(π(c)|c)`, subtract `V_k²`, divide by `n`; take sqrt for theoretical SD. Check with independent deterministic polynomial/quadrature calculations before reporting. Theoretical comparison to observed across-B SD must allow sampling uncertainty (see §20). Theoretical DR-variance derivations are excluded.

**Level 2 optional: nuisance MSE (DEC-026/027).** `mse_mu_observed=(1/n)Σ[m̂(C_i,A_i)−μ(C_i,A_i)]²` **per fitted model**, using held-out contexts/logged actions. `mse_mu_policy=(1/n)Σ[m̂(C_i,π_k(C_i))−μ(C_i,π_k(C_i))]²` **per model × policy**. These are **squared errors against a known mean**, not against noisy `R_i` and not equal to policy-value RMSE. Diagnostic true `μ` must never enter nuisance fitting or DR calculation. If model predictions leave `[0,60]`, retain values and count warnings.

**Level 2 optional: policy contrasts (DEC-029).** Exactly three ordered pairs: `(always,never)=3`, `(available,never)=3.5`, `(available,always)=0.5` minutes. Per replication and estimator compute `V̂(k)−V̂(l)` using the shared eval; summarize against its exact contrast truth using the same `bias/SD/RMSE/MCSE_bias` formulas. No policy-ranking metric, winner classification, or new estimator family.

**Interpretation guardrails:** the design jointly increases nuisance **training** and evaluation sizes, so effects of `n_train` and `n_eval` cannot be separately identified. Contexts and activity-minute reward distribution are stipulated, not empirically calibrated. “Correct” versus “misspecified” OLS describes a linear conditional-mean feature set, not model-based clinical realism. The synthetic setting supports comparisons **under known randomization**, not general double robustness to propensity error. Do not assert DR always has smaller variance, that the availability policy is clinically optimal, that simulated differences apply to real patients, or that short-term minutes imply long-term health impact.

## 15. Software architecture

**Minimal repository (ENG conventions consistent with DEC-014):**

```text
adaptivehealth/
  SPEC.md                       # this design document
  README.md                     # execution, interpretation, reproducibility and AI attribution
  pyproject.toml                # explicitly pinned runtime/dev dependencies
  requirements.lock             # resolved full environment from the implementation environment
  config/
    design_v1.json              # frozen scientific config and scope switches
  src/adaptivehealth/
    __init__.py
    config.py                   # load/validate scientific config, schema and version
    simulation.py               # context, known action propensity, beta reward and analytic truth
    policies.py                 # three pure deterministic targets
    estimators.py               # full/reduced designs, OLS, prediction, IPW, DR
    experiment.py               # independent replication/condition orchestration
    metrics.py                  # summaries and conditional Level 2 diagnostics
    outputs.py                  # schemas, CSV/JSON, figures and atomic writes
    run.py                      # CLI entry point
  tests/
    test_dgp.py
    test_policies_logging.py
    test_ols_estimators.py
    test_independence.py
    test_metrics.py
    test_pipeline_reproducibility.py
  results/                      # created by runner, never committed as unexplained evidence
    <experiment_id>/
      run_manifest.json
      config_resolved.json
      truths.csv
      estimates.csv
      summaries.csv
      figures/
      diagnostics/             # run validation status; optional Level 2/3 artifacts
```

This is **architecture, not implemented software**. Responsibility boundaries may share small helper functions where doing so reduces duplication, but do not introduce orchestration frameworks, model registries, databases, APIs or dashboards. Python standard library, NumPy, pandas, Matplotlib and pytest are enough for the core; `scipy` is not required by any selected estimator. `numpy.linalg.lstsq` is the selected numerical primitive.

| Module | Purpose; inputs → outputs | Dependencies | Error cases and owned tests |
|---|---|---|---|
| `config.py` | JSON/spec, scope flags, seed → validated `ExperimentConfig`/identity | stdlib | invalid frozen values, unknown keys, bad level switch; TEST-001/046 |
| `simulation.py` | config, role, stream RNG, `n` → typed logged batch; pure `mu`, beta moments and truths | numpy, config | unsupported distributions, invalid beta shapes, nonfinite draws; TEST-002–007/009 |
| `policies.py` | `ContextArray`, policy ID → target action/prob arrays | numpy | unknown policy, incorrect shape/coding; TEST-008 |
| `estimators.py` | `TrainingBatch` → fit objects; context/action → OLS predictions; `EvaluationBatch`+predictions → IPW/DR | numpy, policies | rank/condition/model lineage, propensity, dimensions; TEST-010–022 |
| `experiment.py` | validated config and stream seeds → complete primary rows and diagnostics | config, simulation, policies, estimators | failed replication, mislabeled lineage, duplicate key; TEST-023–026/030/032/036 |
| `metrics.py` | primary rows+truth → 27/54 cell summaries; optional theory/bootstrap/model/contrast tables | numpy, pandas | missing replications, wrong pairing/denominators; TEST-027–029/041–044/048 |
| `outputs.py` | validated tables, config, diagnostics → atomically written CSV/JSON/PNG | pandas, matplotlib, stdlib | duplicate/partial output, missing metadata, plot mislabeling; TEST-031–034 |
| `run.py` | `--config --output-dir --seed [--smoke]` → one versioned run | all above | invalid CLI, overwrite attempt, incomplete core; TEST-033/047 |
| `tests/` | exact identities, stochastic calibration and end-to-end regression tests → machine-readable test/validation report | pytest + package | failing checks prevent claiming complete run; TEST-001–049 (where enabled) |

For generated numeric artifacts, only `outputs.py` may commit final files into a run directory. `run.py` records actual smoke vs final mode; a smoke run never passes the final completeness gate.

## 16. Data schemas

**Serialization contract:** UTF-8 CSV with header row for tabular artifacts, JSON UTF-8 for configs/manifests/validation records, PNG for figures; ISO-8601 timezone-aware timestamps in metadata. Machine-check field names, types, allowed values, shape, uniqueness, and missingness before save and after load. Use JSON `null` only for truly **optional diagnostics not run**; no missing/`NaN`/`Inf` in mandatory numerical data. Canonical CSV floating-point serialization with sufficient roundtrip precision (≥17 significant decimal digits, or an equivalent verified float64 roundtrip), deterministic sort order and stable file names. Ingestion must reject unknown version/schema. Exact source columns below are case-sensitive.

### 16.1 Simulated observations — in-memory, not routinely persisted

| Field | Type; valid range / units | Required? | Key/shape/validation |
|---|---|---|---|
| `experiment_id` | nonempty string | yes (batch metadata) | points to manifest |
| `design_version` | literal `design_v1` | yes (batch metadata) | frozen DGP/policies |
| `logging_scenario` | enum `balanced`,`unequal` | yes (batch metadata) | registered scenario |
| `n_train`,`n_eval` | positive int; equal, core permitted grid | yes (batch metadata) | run identity |
| `replication_id` | int 1…1000 | yes (batch metadata) | pair key |
| `split_role` | enum `train`,`eval` | yes (batch metadata) | `fit_ols` enforces `train` |
| `split_id` | stable unique string derived from condition/replication/role | yes | cannot coincide across roles |
| `row_id` | int 0…n−1 | yes | unique within `split_id` |
| `C1` | float64 in `[0,60]`; minutes | yes | finite, continuous sample |
| `C2`,`C3` | integer {0,1} | yes | finite; coded opportunity/evening |
| `A` | integer {0,1} | yes | generated Bernoulli |
| `e1` | float64 in `(0,1)` | yes | exact known `e_s(1|C)` |
| `e_logged` | float64 in `(0,1]` | yes | equals `A*e1+(1−A)*(1−e1)` |
| `R` | float64 in `(0,60)`; next-hour minutes | yes | finite; no missing values |

In-memory context matrix shape `(n,3)` corresponds to `[C1,C2,C3]` in this order; action, reward and propensity vectors all shape `(n,)`. Optional audit/raw samples **must** include split IDs, seeds and schema version and must not be treated as new independent experiment outputs. Training and evaluation sample IDs must be different even when their `row_id` values match.

### 16.2 Policy definition / fitted policy schema

Selected policy schema consists of `policy_id` enum (`never`,`always`,`available`), `policy_version='policy_v1'`, `kind='deterministic_fixed'`, and an immutable rule identifier/description. `PolicyActions` returns `int[n]`, `PolicyProbabilities` returns `float64[n,2]` ordered `[P(A=0),P(A=1)]`. These policy *definitions* are versioned JSON records, not trained objects. `fitted_policy` schema: **not applicable / prohibited** under DEC-001; no fields for coefficients, training provenance or tuning.

### 16.3 Fitted nuisance object and prediction bundle

| Field | Type / shape | Constraint |
|---|---|---|
| `model_type` | enum `full`,`reduced` | permitted models only |
| `model_version` | literal `ols_v1` | lock feature order |
| `fit_split_id` / `fit_replication_key` | nonempty strings | refers to `train` in current `(s,n,b)` |
| `feature_names` | ordered string list length 7 or 5 | exactly §11.1 columns |
| `coefficients` | finite float64 vector length `p` | immutable after fit |
| `numerical_rank` | int | `p` exactly |
| `condition_number` | finite float64 | warning if ≥ε⁻¹ᐟ² |
| `solver` | literal `numpy.linalg.lstsq` | record `rcond=None` semantics and library version |
| `m_hat_by_action` | finite float64 `(n_eval,2)` | columns `A=0,1`, computed from evaluation contexts *without* reward |
| `m_hat_observed` | finite float64 `(n_eval,)` | index by **actual** `A` |
| `m_hat_target` | finite float64 `(n_eval,)` | index by selected target action |
| `prediction_split_id` | evaluation split ID | must differ from fit split ID |

Prediction arrays are ephemeral and need not be saved per observation; fitted-model coefficients and diagnostics may be saved as compact audit records. Mismatched model type, version, split or shape is fatal. There is no oracle nuisance field.

### 16.4 Analytical truths — `truths.csv`

Key: `(design_version,policy)`. Required columns: `design_version:string`, `policy:string enum`, `policy_version:string`, `true_value:float64 minutes`, `truth_method:string='analytic_exact'`, `reference_mcse:float64=0`. Exactly three rows: 16, 19, 19.5. The same truth table joins to all scenarios/sizes/replications for a fixed design, **never** via a per-evaluation-sample truth. A configuration with modified DGP requires a new approved design version and truth table, not reuse of `design_v1`.

### 16.5 Primary replication-level estimates — `estimates.csv`

| Field | Type | Required rule |
|---|---|---|
| `experiment_id` | string | valid manifest ID |
| `design_version` | string | `design_v1` |
| `logging_scenario` | enum | `balanced` or `unequal` |
| `n_train`,`n_eval` | int | equal; 500/1000/2000 for final |
| `replication_id` | int | 1…1000 |
| `evaluation_split_id` | string | common across nine rows in a replication |
| `policy` | enum | `never`,`always`,`available` |
| `policy_version` | string | `policy_v1` |
| `estimator` | enum | `ipw`,`dr_full`,`dr_reduced` |
| `estimate` | finite float64 | minutes, **not clipped** |
| `true_value` | finite float64 | 16, 19 or 19.5 by policy |
| `error` | finite float64 | `estimate−true_value` |
| `squared_error` | finite float64 ≥0 | `error²`, minutes² |

Unique primary key: `(experiment_id,design_version,logging_scenario,n_train,n_eval,replication_id,policy,estimator)`. The linked manifest supplies the per-replication stream keys, train/eval IDs, model fit IDs and model versions. Each `(experiment_id,s,n,b)` has one `evaluation_split_id` and exactly nine rows. `estimate`, `true_value` and error may be outside physical reward range where mathematically appropriate; `true_value` must always be the exact lookup. No `NULL` entries.

### 16.6 Aggregated summaries — `summaries.csv`

Primary key: `(experiment_id,design_version,logging_scenario,n_train,n_eval,policy,estimator)`. Columns: primary key + `policy_version`, `true_value:float64`, `replications:int=1000`, `bias:float64`, `empirical_variance:float64≥0`, `empirical_sd:float64≥0`, `rmse:float64≥0`, `mcse_bias:float64≥0`; optional Level 2 `mcse_rmse:nullable float64≥0` **only when Level 2 was completed**, with `mcse_method` in supplementary metadata. Exact 27 core rows or 54 both-scenario rows. All metrics finite. Sort by `(logging_scenario,n_eval,policy,estimator)` in documented enum order, not accidental alphabetical sorting.

### 16.7 Supporting diagnostics — separate tables (Level 2/3)

- `diagnostics/fit_diagnostics.csv`: one row per fitted model per `(s,n,b)`; key + `model_type`, `fit_split_id`, `rank`, `condition_number`, `outside_reward_range_prediction_count`, optional OLS coefficient audit data in JSON. Full Level 1: **6000 fit-diagnostic rows** (two models × 3000 replications). The simple rank/finite diagnostics are *mandatory execution records*; secondary model-fit MSE is deferrable.
- `diagnostics/nuisance_mse.csv` (**Level 2**): per `(s,n,b,model_type,diagnostic_target)`, targets `observed` or `policy:never`, `policy:always`, `policy:available`; `mse_mu:float64≥0`, `n_eval`, lineage, fit version. Up to eight MSE rows per replication (2 models × 4 targets), separate from primary results.
- `diagnostics/paired_estimator_comparisons.csv` (**Level 2**): `(s,n,policy,estimator_left,estimator_right,metric)` plus paired difference, Monte Carlo uncertainty method, B. Use a fixed enumerated estimator-pair registry; avoid generating a new estimator family.
- `diagnostics/policy_contrasts.csv` (**Level 2**): `(s,n,b,estimator,policy_high,policy_low,contrast_true,contrast_estimate,contrast_error)` for three ordered pairs, and `diagnostics/policy_contrast_summaries.csv` one row per `(s,n,estimator,pair)` with bias/SD/RMSE/MCSE. Uniqueness and row counts enforced for enabled features.
- `diagnostics/theory_ipw.csv` (**Level 2**): `(s,n,policy,variance_theoretical,sd_theoretical,sd_empirical,diagnostic_status)`; no oracle DR alternative.
- `diagnostics/validation.json`: always created; machine-readable exact/stochastic test results, failing run keys, warnings, resolutions and optional feature status.

### 16.8 Experiment configuration and run manifest

`config/design_v1.json` and resolved `config_resolved.json` (schema in §18) include `schema_version`, `design_version`, `base_seed`, DGP coefficients and beta concentration, context generator spec, logging scenario registry, sample sizes, B, three policy IDs, estimator IDs, OLS feature names/solver, scope toggles, RNG mapping version, output schema version and safeguards; configuration validation disallows silent overrides of frozen parameters in final mode. `run_manifest.json` also includes unique `experiment_id`, run status (`complete_core`, `complete_core_plus_extensions`, `failed`, or `smoke_only`), executed levels/conditions, exact counts, git revision (or explicitly unavailable), package versions/BLAS info, UTC timestamp, file hashes, tested config, seed lineage version, validation status and any rerun/defect note. Use `config_sha256` of canonical scientific config and code revision to identify reruns; timestamp is metadata, not a randomness seed. Never merge result files from different experiment IDs or design versions.

## 17. Module/function contracts

**Proposed Python signatures are contracts/pseudocode only, not implementations.** `NDArray[T, shape]` is descriptive; types must be checked at runtime, as NumPy does not enforce shapes statically. Dataclasses are read-only/frozen where appropriate.

```text
class ConfigError(ValueError)
class SchemaError(ValueError)
class ProvenanceError(ValueError)
class PositivityError(ValueError)
class NumericalFitError(ArithmeticError)
class ExperimentIncompleteError(RuntimeError)
class OutputCollisionError(FileExistsError)

load_config(path: Path, *, mode: Literal['final','smoke'])
    -> ExperimentConfig
validate_config(config: ExperimentConfig) -> None
make_stream(config: ExperimentConfig, scenario: Scenario, n: int,
            replication_id: int, role: SplitRole, stage: RNGStage)
    -> numpy.random.Generator

mu(context: Float64[n,3], actions: Int[n]) -> Float64[n]
reward_moments(context: Float64[n,3], actions: Int[n])
    -> (mean: Float64[n], variance: Float64[n], alpha: Float64[n], beta: Float64[n])
logging_probabilities(context: Float64[n,3], scenario: Scenario)
    -> Float64[n,2]  # columns action 0, action 1
simulate_batch(config: ExperimentConfig, scenario: Scenario, n: int,
               replication_id: int, role: Literal['train','eval'])
    -> TrainingBatch | EvaluationBatch
analytic_policy_value(policy_id: PolicyId) -> float

policy_actions(policy_id: PolicyId, context: Float64[n,3]) -> Int[n]
policy_probabilities(policy_id: PolicyId, context: Float64[n,3])
    -> Float64[n,2]

build_design(context: Float64[n,3], actions: Int[n],
             model_type: Literal['full','reduced']) -> Float64[n,p]
fit_ols(train: TrainingBatch, model_type: ModelType) -> FittedOLS
predict_both_actions(model: FittedOLS, context: Float64[n,3],
                     evaluation_split_id: str) -> Float64[n,2]

estimate_ipw(eval: EvaluationBatch, target_actions: Int[n]) -> float
estimate_dr(eval: EvaluationBatch, target_actions: Int[n],
            model: FittedOLS, m_hat_by_action: Float64[n,2]) -> float

run_replication(config: ExperimentConfig, scenario: Scenario,
                n: int, replication_id: int) -> ReplicationOutput
run_experiment(config: ExperimentConfig, output_dir: Path) -> ExperimentOutput
summarize_estimates(estimates: EstimatesTable, truths: TruthTable)
    -> SummaryTable
optional_bootstrap_rmse(estimates: EstimatesTable,
                        bootstrap_rng: Generator, bootstrap_draws: Literal[1000])
    -> BootstrapSummaryTable
optional_theory_ipw_sd(scenario: Scenario, n: int, policy_id: PolicyId)
    -> float
optional_nuisance_mse(eval: EvaluationBatch, model: FittedOLS,
                      predictions: Float64[n,2]) -> NuisanceDiagnosticTable
optional_policy_contrasts(estimates: EstimatesTable) -> ContrastTables

validate_primary_output(estimates: EstimatesTable,
                        summary: SummaryTable, config: ExperimentConfig) -> None
write_run_outputs(run: ExperimentOutput, output_dir: Path) -> RunManifest
render_figures(summary: SummaryTable, *, level3_completed: bool)
    -> list[Path]
main(argv: Sequence[str] | None = None) -> int
```

**Data roles enforce permissions.** `fit_ols` accepts only `TrainingBatch` and inspects its immutable role. `predict_both_actions` accepts context, not rewards. `estimate_dr` receives a previously fitted OLS object and fixed evaluation batch; it checks model lineage belongs to the **same** `(s,n,b)` train split and not the evaluation split. `analytic_policy_value` accepts only a policy ID (the frozen design is implicit/validated), never logged data. `summarize_estimates` accepts only complete primary rows keyed to an analytical `TruthTable`; it does not access raw training/evaluation records. `optional_nuisance_mse` is a **postfit** diagnostic and may access true `μ` strictly for scoring.

**Contracts by error class:** `ConfigError`: unknown/modified frozen scientific constant, wrong scope switch or invalid seed; `SchemaError`: missing columns, invalid dtype/range/array shape, mismatched row order or unsupported policy/estimator; `ProvenanceError`: train/eval mix, mismatched run IDs, model from another replication, duplicated split lineage; `PositivityError`: missing/zero/out-of-range propensity; `NumericalFitError`: OLS rank deficiency, nonfinite coefficients/predictions or undefined estimates; `ExperimentIncompleteError`: missing replication/primary row, untriaged stochastic anomaly or unfinished enabled condition; `OutputCollisionError`: attempting to overwrite an existing finalized run ID. All errors include `(experiment_id,scenario,n,b,split_id)` where available; no silent coercion, omission, fallback estimator, or implicit resimulation.

**Model reuse:** `predict_both_actions(full, C_eval)` and `predict_both_actions(reduced, C_eval)` are computed once per replication and indexed by each policy; output arrays remain immutable while all three policies are evaluated. Return machine-readable results rather than printing unstructured numbers from lower-level functions. **No** `fit_policy`, `estimate_propensity`, `oracle_dr`, `direct_method`, `self_normalized_ipw`, `cross_fit` or `deploy` API may be added in design v1.

## 18. Configuration and reproducibility

### 18.1 Frozen scientific configuration (DEC-001–031)

| Field/key | Required value for `design_v1` | Mutability |
|---|---|---|
| `design_version` | `design_v1` | immutable without explicit scientific amendment |
| `question` | `RQ2_only` | immutable |
| `context.c1` | `uniform(0,60)` | immutable |
| `context.c2`, `context.c3` | independent `bernoulli(0.5)` | immutable |
| `reward.mean_coefficients` | `intercept=10,C1=.1,C2=4,C3=2,A=-2,A_C2=8,A_C3=2` | immutable |
| `reward.family`, `reward.scale`, `reward.kappa` | `scaled_beta`, 60, 20 | immutable |
| `logging.balanced` | `e1=.5` | mandatory and immutable |
| `logging.unequal` | `e1=.2` if `C2=0`, else `.8` | optional execution, formula immutable |
| `policies` | ordered `never,always,available` | immutable |
| `estimators` | ordered `ipw,dr_full,dr_reduced` | immutable |
| `ols.full_features` | `1,C1,C2,C3,A,A_C2,A_C3` | immutable |
| `ols.reduced_features` | `1,C1,C2,C3,A` | immutable |
| `sample_sizes` | `[500,1000,2000]` | immutable for final runs |
| `n_train_equals_n_eval` | `true` | immutable |
| `replications_per_condition` | `1000` | immutable for final runs |
| `level1_enabled` | `true` | mandatory final run |
| `level2_enabled` | boolean default `false` | optional (all enabled subfeatures must be recorded) |
| `level3_enabled` | boolean default `false` | optional, **adds**, never replaces balanced |
| `bootstrap_draws` | `1000` if RMSE bootstrap enabled | frozen selected method |
| `base_seed` | **8302026** (ENG reproducibility default, not scientific parameter) | configurable before launch, recorded and frozen per run |
| `rng_mapping_version` | `streams_v1` | immutable for replay; amendment if changed |

No scientific DGP, estimator or policy parameter may be exposed as a convenient CLI override in **final** mode. A `--smoke` flag may use smaller replication counts **only in an explicitly labeled test mode**, with completely different run identity and `status=smoke_only`; must never create files named/marked as complete 1000-replication results. Level 2 and 3 may be disabled *before* execution based on feasibility, not because the realized results are inconvenient. The config must reject a request to run `unequal` without `balanced` in a claimed complete experiment.

### 18.2 Exact reproducible random-stream derivation (ENG implementation detail)

- Default `base_seed`: integer `8302026`; `SeedSequence(entropy=base_seed, spawn_key=(namespace,scenario_code,n,b,role_code,stage_code))`, wrapped in `PCG64` then `Generator`. Integer indices are **literal deterministic integers**, not Python's randomized `hash` or order-dependent `.spawn()` calls.
- Codes: `scenario_code=0` for `balanced`, `1` for `unequal`; `role_code=0` for `train`, `1` for `eval`; `stage_code=0` contexts, `1` treatment assignment, `2` beta-reward draws; `namespace=100` for primary DGP. Each row group has three independent purpose-specific generators.
- For Level 2 bootstrap draw `d=1..1000`: use `SeedSequence(entropy=base_seed, spawn_key=(200,scenario_code,n,0,2,d))` with a separate namespace `200`. Replication-row indices are resampled as entire vector rows; the bootstrap namespace cannot equal a DGP namespace.
- `b` is **1-based** and `n` is the literal sample-size integer (rather than an index), so adding a new size in a different approved design does not alter existing stream IDs. Each split metadata stores the full `spawn_key`, `base_seed`, NumPy version and `PCG64` bit generator. The mapping is invariant to loop order, parallel scheduling and optional scenario inclusion.
- Context, treatment and reward stream generators are all created **from their own keys**, avoiding draw-order coupling if the internal DGP generation implementation is refactored. Train/eval are independent, and scenarios/sizes/replications have disjoint keys. Shared evaluation means **the same generated eval batch is passed into all estimators/policies**, not a shared seed between conditions.

**Canonical split IDs:** `design_v1:balanced:n0500:b0001:train` and matching `:eval`; primary key also includes `experiment_id`. A run with the same base seed and scientific config should replay identical simulated data in a **controlled identical software/BLAS environment**; `experiment_id` may still differ for separate replays. Compare canonical numerical content excluding run-specific metadata/timestamps rather than asserting timestamp bytes match.

### 18.3 Software environment, execution and provenance

**Proposed tested/pinned environment target (ENG, not selected statistical parameters):** CPython `3.11.9`; NumPy `2.1.3`; pandas `2.2.3`; Matplotlib `3.9.2`; pytest `8.3.4`. These are **implementation targets, not claims that installation or tests already succeeded**. Prior to running Level 1, install on the target platform, generate `requirements.lock` including transitive packages and hashes (or equivalent fully resolved pinned environment), record actual versions/BLAS information, and verify compatibility in a clean environment; if a platform incompatibility forces a package change, update the **environment manifest** with a tested patch/version and rerun validation, without changing the frozen scientific design. Standard `venv` + `pip` is sufficient; no environment orchestration framework required.

**CLI interface contract (future implementation only):** `python -m adaptivehealth.run --config config/design_v1.json --output-dir results/<experiment_id> --seed 8302026` with optional `--smoke` and documented Level 2/3 flags in the config. No network, cloud account, database or patient data access required. Suggested controlled reproducibility variables: one BLAS/OpenMP thread (`OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, where applicable) and no nondeterministic parallel reduction. Output writer uses temp files followed by atomic rename, stable UTF-8 CSV sort, explicit float precision, sorted-key JSON and file SHA-256 hashes; refuse overwrite of a completed `experiment_id`. Store git SHA or `unavailable`, working-tree status, UTC timestamp, Python/NumPy/pandas versions, platform/BLAS details, seed mapping, exact level flags, condition grid, test status, and any correction log. No promise of bitwise identical floats across different BLAS architectures; compare with documented tight numerical tolerances there.

### 18.4 Numerical and statistical validation thresholds

**All thresholds below are engineering validation defaults, not invented DGP/experiment choices.** For deterministic scalar formula tests use `abs(x−expected) ≤ 64·ε64·max(1,|x|,|expected|)` where `ε64≈2.22×10⁻¹⁶`. For sums of **n** quantities, use a scale-aware standard NumPy allclose criterion with `rtol=1e-12, atol=1e-12` for independent NumPy-vs-hand-computed toy expressions, and document the exact fixture; tests should not demand bitwise equality across algebraically equivalent reductions. For zero/one probabilities and integer indicators, require **exact** equality to their frozen defined values (with float64 representation of 0.2 and 0.8 compared by the same computation or tight scalar tolerance). For OLS coefficient recovery from full-rank noiseless fixtures, require `max_abs(Xβ̂−Xβ_truth)≤1e−10*max(1,max_abs(Xβ_truth))`; check coefficient errors separately when the fixture is well conditioned.

**Randomized diagnostic thresholds are explicitly *probabilistic* (not absolute accuracy targets):**

- Use a predeclared `N=100000` independently seeded **validation-only** draws (not part of 1000 final replications) for context and reward checks. `|mean(C1)−30| ≤ 6·sqrt(300/N)`; for each binary context `|mean(Ck)−0.5| ≤ 6·sqrt(0.25/N)`. Pairwise sample correlations for independent context variables have approximate standard error `1/sqrt(N)`; screen `|r| ≤ 6/sqrt(N)` and inspect deviations. `Uniform(0,60)` variance is `60²/12=300`.
- For assignment check conditional groups and overall: `Z_A = sum_i(A_i−e1_i)/sqrt(sum_i e1_i(1−e1_i))`, with `abs(Z_A)≤6` under independent Bernoulli draws. Include separate `C2=0` and `C2=1` groups for the unequal scenario; no hard-coded observed action fraction matching an **exact** probability.
- For rewards, on validation-only draws use `Z_R = sum_i(R_i−μ_i)/sqrt(sum_i Var(R_i|C_i,A_i))`; screen `abs(Z_R)≤6`. Check conditional second moments with `U_i=(R_i−μ_i)²−Var(R_i|C_i,A_i)` and `|mean(U)| ≤ 6·sd(U)/sqrt(N)` where `sd(U)` is the validation sample SD; require a nonzero estimated SD. These are stochastic screenings, not exact moment equality requirements for one dataset.
- For each 1000-replication final summary, screen `|bias| ≤ 6·mcse_bias`; exceeding it is an **anomaly requiring investigation**, not automatic evidence of a bug nor permission to change seeds. For IPW across independent sample sizes, screen approximately constant `T_n=sqrt(n)·empirical_sd_ipw(n)` using `|T_n−T_m| ≤ 6·sqrt(T_n²/[2(B−1)]+T_m²/[2(B−1)])` as a normal-approximation screening bound; do **not** require strict monotonic SD or RMSE in realized data.
- For optional theory IPW check use the independent closed-form second-moment identity; empirical SD comparison is a screening diagnostic with approximate `MCSE(SD)≈SD_theory/sqrt(2(B−1))`, not a deterministic equality. Unexpected flags are triaged against fourth moments, paired errors, seed lineage and replication count, with no automatic selective omission.

The six-standard-error screening rule is conservative under the stated independence/finite-moment assumptions; it has a low expected false-flag rate for approximately normal standardized sample aggregates. It does not provide a clinical coverage guarantee. Where multiple checks are screened, log all flagged tests, not only those supporting a preferred method. Hard failures: invalid schema, formula/rank/positivity/seed/lineage violations, missing primary rows, nonfinite values or a confirmed math/implementation defect. Stochastic out-of-band checks trigger **documented review**; unresolved material anomalies block claims of fully validated scientific results.

## 19. Automated test matrix

**Execution convention:** All tests use deterministic fixtures/seeds. Statistical-screening tests report expected probabilistic tolerance and the random stream used. `M` tests must pass (or have a recorded, resolved stochastic-review disposition) before Level 1 is declared complete; `C` tests must pass before corresponding conditional outputs may be represented as completed. For tests requiring a full B=1000 run, run a *smoke fixture first* and separately validate final row counts/metrics against the real final outputs. The acceptance criteria here are prospective; **no test is claimed to have run yet**.

### 19.1 Unit: DGP, logging, policies and truth

| Test ID | Requirement ID | Category | Setup | Expected behavior | Failure detected | Acceptance criterion |
|---|---|---|---|---|---|---|
| **TEST-001** | REQ-001, REQ-008, REQ-029 | Unit / scope | Inspect policy/estimator registry and final-mode config; invoke forbidden names | Only three fixed policies and three estimator IDs; no policy fit/DM/propensity model | Scope creep or false RQ1 claim | Exact registry enums and rejection of any other identifier |
| **TEST-002** | REQ-002 | Unit / exact DGP | Hand-set contexts/action covering boundaries, `C2,C3∈{0,1}` | `μ=10+.1C1+4C2+2C3+A(-2+8C2+2C3)` and `τ∈{-2,0,6,8}` | Coefficient/encoding sign error | Exact scalar analytic identities within §18 float tolerance; mean bound 8–30 |
| **TEST-003** | REQ-002, REQ-028 | Stochastic DGP | Independent diagnostic `N=100000` context samples | Uniform mean/variance, Bernoulli rates, zero cross-correlations in expectation; correct ranges | Wrong marginal or dependent context generation | §18 six-SE screens for means/correlations; support/encoding exact; flag any violation |
| **TEST-004** | REQ-002 | Unit / reward | Fixed contexts/actions, calculate alpha/beta/variance/second moment | Positive beta shapes, `E[R]=μ`, `Var(R)=μ(60−μ)/21` | Wrong beta parameterization or scale | Algebraic identities within §18 float tolerance; shapes >0, finite |
| **TEST-005** | REQ-002, REQ-028 | Stochastic reward | Validation-only `N=100000` logged rows across all context/action groups | Bounded continuous rewards with correct mean and variance | Beta draw scale, noise or variance defect | All `0<R<60`, finite; `abs(Z_R)≤6` and second-moment six-SE diagnostic; flags triaged |
| **TEST-006** | REQ-003, REQ-011 | Unit / logging | Enumerate `C2=0,1` and `A=0,1` for both scenarios | Balanced `e_logged=.5`; unequal `.8,.2,.2,.8` in specified cell order | Using `e1` for action 0, wrong conditional propensities | All exact enumerated values (with float precision), positive support, logged denominator matches action |
| **TEST-007** | REQ-003, REQ-028 | Stochastic logging | `N=100000` validation-only assignments for each scenario; group by `C2` | Rates consistent with Bernoulli `e1` and both action outcomes present | Wrong randomizer, swapped availability rule, context corruption | Overall and grouped `abs(Z_A)≤6`, per-group valid counts and exact recorded-e identity |
| **TEST-008** | REQ-004 | Unit / policy | Mixed contexts, permuted row order and edge values | `never=0`, `always=1`, `available=C2`; one-hot `[p0,p1]` | Swapped actions, row misalignment, non-binary output | Exact action and one-hot equality; every probability row sums to exactly 1 |
| **TEST-009** | REQ-005 | Unit / truth | Independently enumerate 4 binary-context cells and integrate affine C1 | Truths 16,19,19.5; pairwise differences 3,3.5,.5 | Wrong population truth or policy algebra | Exact values within §18 scalar tolerance; invariance across `s,n,b` |

### 19.2 Unit: regression, weights, formulas and invalid inputs

| Test ID | Requirement ID | Category | Setup | Expected behavior | Failure detected | Acceptance criterion |
|---|---|---|---|---|---|---|
| **TEST-010** | REQ-006 | Unit / design | Small table with known `C1,C2,C3,A`; build full/reduced matrices | Exactly 7/5 ordered features; intercept 1; interactions computed rowwise | Missing intercept, feature reorder, missing action interactions | Exact matrix equality to hand-written expected matrices |
| **TEST-011** | REQ-006, REQ-027 | Numerical / OLS | Full-rank noiseless `Xβ` fixture, and separate rank-deficient fixture | Stable coefficient/prediction recovery, rank diagnostic; singular case rejected | Incorrect solver, explicit inverse, hidden ridge, singular fallback | Recovery within §18 fixture tolerance, rank==p on good case, `NumericalFitError` on bad case |
| **TEST-012** | REQ-006 | Unit / counterfactual | Mixed contexts; for every `π` and each action substitute `A` | Recompute `A*C2` and `A*C3`; `available` produces `C2*C3` term | Stale observed-action interactions | Exact design rows and `m_hat_by_action` indexing; no access to eval reward |
| **TEST-013** | REQ-007 | Integration / lineage | Build different `TrainingBatch`, `EvaluationBatch` for same replication; attempt `fit_ols(eval)` | Fit accepts train only; split IDs and roles enforced | Nuisance fit using held-out outcomes | Evaluation type rejected with `ProvenanceError`; distinct nonoverlapping split IDs |
| **TEST-014** | REQ-007 | Integration / leakage | Fit both OLS models on fixed train; perturb eval rewards and rerun evaluation | Coefficients/predictions unchanged; estimates respond by exact score differences | Reward leakage through fitter or predictor | Exact fitted coefficients and predictions unchanged; hand-verified estimator response |
| **TEST-015** | REQ-008 | Unit / exclusion | Attempt estimated propensity input, cross-fit, DM, oracle nuisance, extra target IDs | Unsupported operations rejected and no extra rows emitted | Hidden changes to selected estimators | Three and only three estimator IDs, two fitted OLS types, no forbidden APIs |
| **TEST-016** | REQ-009 | Unit / IPW | Tiny evaluation fixture with match/nonmatch and rewards; hand-evaluate sample mean | `mean(I/e_logged * R)` with denominator **n** | Wrong indicator or normalization denominator | Agreement with hand arithmetic to §18 float tolerance |
| **TEST-017** | REQ-009 | Unit / unequal weights | Hand fixture with action-0/1 and differing `C2` | Nonmatch weight zero; match weights 1.25 or 5; balanced match 2 | Wrong propensity lookup, accidental normalized IPW | Exact vector match; output may differ from normalized/Hájek result |
| **TEST-018** | REQ-010 | Unit / DR | Tiny table with explicit target and observed nuisance predictions and residuals | `mean(m_hat_target + I/e * (R−m_hat_observed))` | Wrong residual action, sign, augmentation or normalization | Hand-computed scores and final estimate within §18 tolerance |
| **TEST-019** | REQ-010 | Integration / DR models | Fit both OLS on independent train, predict both actions on eval, run all policies | Same evaluation/weight path, different nuisance design only | Oracle substitution, evaluation fit, DR-reduced omitted interactions in scorer | Per-policy DR values match direct score audit; provenance and model types recorded |
| **TEST-020** | REQ-011 | Numerical / propensity | Inject zero/negative/>1/NaN propensity, wrong `e_logged`, invalid target action | Reject malformed input before division | Silent bad weights, invalid target support | Typed `PositivityError`/`SchemaError`, no estimate or partial result saved |
| **TEST-021** | REQ-012 | Unit / no clipping | Construct valid estimator fixtures yielding value estimate >60 or <0, and OLS predictions outside `[0,60]` | Preserve raw finite computed quantities | Silent truncation of OLS predictions/value estimates | Equality to unmodified formula; optional out-of-range warning count only |
| **TEST-022** | REQ-027 | Numerical / dimensions | Empty/misaligned context/action/reward; NaN, Inf; wrong OLS column/shape; singular fit | Fail loudly with typed errors; no row dropping | Broadcasting, nonfinite propagation, silent reindexing | All invalid cases rejected, with run/replication context in log |

### 19.3 Integration: experiment flow, summaries, truth alignment, output

| Test ID | Requirement ID | Category | Setup | Expected behavior | Failure detected | Acceptance criterion |
|---|---|---|---|---|---|---|
| **TEST-023** | REQ-013 | Integration / grid | Validate final-mode config and count replication plan before simulation | Three sample-size conditions, train=eval, B=1000 each | Incorrect sample-size grid or off-by-one repeats | Exact `n∈{500,1000,2000}`; b=1…1000; no partial final plan |
| **TEST-024** | REQ-014 | Integration / pairing | Execute one complete seeded replication | Nine estimates reference a single eval split and identical row ordering | Regenerating evaluation data for one estimator or policy | Exactly 1 evaluation split ID, 3 policy × 3 estimator rows |
| **TEST-025** | REQ-015 | Repro / stream map | Enumerate keys for all roles/stages/conditions/b; reorder planned loop | No key collisions; stream IDs independent of iteration order | Shared train/eval or cross-condition RNG, fragile sequential spawn | Exact uniqueness of tuples and deterministic mapping equality after reordering |
| **TEST-026** | REQ-015 | Repro / stochastic replay | Generate selected splits twice from same key, once with different base seed | Same-key data identical in controlled env; different-key draws differ in fixture | Hidden global RNG, ignored seed | Exact byte/numeric replay for same env; different-seed sample arrays not identical |
| **TEST-027** | REQ-016 | Unit / summaries | Hand-crafted 3-replication errors including positive, negative, zero | Bias, variance with B−1, RMSE with B, and MCSE_bias formulas | Wrong denominator or SD/RMSE conflation | Numeric equality to independent hand calculations within §18 tolerance |
| **TEST-028** | REQ-016 | Unit / identities | Construct nonzero-bias replicate estimates with known truth | `rmse² = bias²+(B−1)/B*variance` | Wrong centering or squared-error definition | Numerical identity to §18 tolerance, all units positive where applicable |
| **TEST-029** | REQ-016 | Unit / Monte Carlo SE | Deterministic errors with known sample SD and B | `mcse_bias=sd/sqrt(B)`; B is count of independent replications, not eval rows | Mixing per-observation vs across-replication SE | Hand-calc equality; B=1000 in final outputs |
| **TEST-030** | REQ-017 | Integration / truth join | Scramble row order; insert conflicting policy truth; permute policy IDs | Every estimate joins unique analytic truth by design/policy; conflicts rejected | Misaligned policy values or use of sampled truth | One-to-one join; all three values exactly 16/19/19.5 per key; injected conflict fails |
| **TEST-031** | REQ-018 | Schema / I/O | Roundtrip all primary tables; corrupt missing field, type, duplicate, `NaN` and version | Valid data reloads unaltered; malformed data rejected | Float truncation, schema drift, duplicated keys | Exact schema and key validation; float64 roundtrip or documented tolerance |
| **TEST-032** | REQ-013, REQ-019 | Integration / counts | Run count assertions at replication, condition, full-core, both-level cases | 9/replication, 9000/size-scenario, 27,000 core or 54,000 full; summaries 27/54 | Dropped/extra estimator, missing replications, duplicate rows | Exact counts, every primary composite key unique, no invalid numeric |
| **TEST-033** | REQ-018, REQ-022 | I/O / metadata | Save two separately identified valid runs; attempt overwrite and mixed-run merge | Config, seeds, versions, hashes, schema and status preserved; collision refused | Silent overwrite or inter-run contamination | Required manifest fields non-null; files hash-match; collision/mixed run rejected |
| **TEST-034** | REQ-020, REQ-029 | Integration / figures | Generate plots from fixed synthetic summary *fixture* for core-only and full modes | Core RMSE and bias-with-MCSE figures exist; third plot only if Level 3 complete | Fabricated extension result, swapped series/axis, missing labels | PNGs created; mapped data/legend/units/levels match table; absent conditional figure in core-only |
| **TEST-035** | REQ-021 | Scientific validation | Run exact checks and seeded stochastic-screen suite | Every outcome recorded with pass/fail/review status and seed | Hidden test omission or visual-only validation | All mandatory test IDs present in `validation.json`; unresolved hard failures prevent `complete_core` |
| **TEST-036** | REQ-021, REQ-025 | Failure protocol | Inject malformed propensity or fit failure at a known replication after earlier successes | Condition marked failed; no fabricated complete output or selective omission | Dropping bad replication, changing seed quietly, partial run labeled complete | Failure provenance logged and final status `failed`; rerun needs versioned fix record |
| **TEST-037** | REQ-024 | Documentation | Inspect repository and README during completion | Setup, commands, exact DGP, analytical truth, output definitions, limits and reproduction steps | Undocumented/unreproducible delivered code | Required README checklist complete; documented command run verified |
| **TEST-038** | REQ-024 | Integrity / manual verification | Inspect AI-use and authorship records for submission package | AI tools cited; submitted term-project prose student-written | Unattributed AI use or AI-authored report | Student-signed checklist and appropriate AI-use disclosure; no AI-written submission prose |
| **TEST-039** | REQ-023 | Interpretation / review | Review README, figure captions/labels and report outline topics | State simulated one-step limits, known propensities, no RQ1, no universal DR claim | False clinical/external-validity claim | Required limitation checklist present and reviewed before submission |

### 19.4 Conditional tests, exclusions, config and final controls

| Test ID | Requirement ID | Category | Setup | Expected behavior | Failure detected | Acceptance criterion |
|---|---|---|---|---|---|---|
| **TEST-040** | REQ-030 | Conditional / unequal logging | Enable Level 3, enumerate logging cases, execute count audit | `e1=.2/.8` by C2 and stored `e_logged` correct; both scenarios complete | Wrong unequal propensity or unpaired scenario/accounting | TEST-006/007 pass for unequal; **54,000** primary rows and **54** summaries if labeled complete |
| **TEST-041** | REQ-031 | Conditional / IPW theory | Compare independently coded four-cell polynomial moment and direct quadrature fixture; contrast with across-B SD | Theoretical formula nonnegative and finite, scales 1/n | Missing reward variance, wrong 1/e weighting, incorrect moment algebra | Deterministic methods agree to §18 precision; empirical-vs-theory discrepancy logged with uncertainty screen |
| **TEST-042** | REQ-032 | Conditional / bootstrap | Construct paired B-row vector fixture; 1000 seeded whole-row draws | Every resample index references one **complete** estimator/policy vector; reproducible MCSE_RMSE | Observation bootstrap, independent estimator resampling, pairing lost | Exact resampled-index logs and deterministic MCSE replay; optional delta check nonbinding |
| **TEST-043** | REQ-033 | Conditional / nuisance MSE | Hand-score full/reduced observed/target predictions against known `μ`; use changed evaluation reward | MSE against `μ` unaffected by reward perturbation; target indexing correct | Noisy outcome MSE mislabeled, missed counterfactual reassembly | Exact hand MSE; 2 observed + 6 target diagnostic records per replication if complete |
| **TEST-044** | REQ-034 | Conditional / contrasts | One seeded paired replication fixture, all three pair orders and estimator pairs | Contrasts from same replication; true Δ values 3,3.5,.5 | Reversed sign, marginal rather than paired errors | Exact per-row subtraction and metrics recomputed with paired vector; no ranking metric |
| **TEST-045** | REQ-035 | Scope / static check | Inspect modules, CLI subcommands and exported outputs | No RQ1, learned policy, DM, estimated propensity, self-normalized IPW, UI or RL APIs | Rejected alternatives resurrected | Static export/API registry and documentation exclusion check clean |
| **TEST-046** | REQ-026 | Config / validation | Mutate each frozen scientific parameter or unknown key; request smoke in final mode | Scientific mutation rejected; smoke distinctly labeled | Silent drift from frozen design | `ConfigError` on changes; only predeclared ENG/scope fields configurable; immutable design version |
| **TEST-047** | REQ-022, REQ-029 | Integration / CLI | Clean-environment smoke run; validate output directory, then final-mode plan/run | Working entrypoint, valid provenance and artifact creation; core-only valid | Notebook-only pipeline, missing dependency or half-written outputs | Smoke validates schema/tests with `smoke_only`; final passes actual B=1000 and count gates |
| **TEST-048** | REQ-021, REQ-028 | Statistical sanity | Use B=1000 final replication errors by policy/estimator/condition | Bias compatible with known-propensity unbiasedness; IPW sqrt(n) SD scaling statistically plausible | RNG dependence, formula drift, systematic statistical defect | Apply §18 **six-MCSE** bias screen and independent-size IPW SD scaling screen; flagged anomalies triaged, not hidden |
| **TEST-049** | REQ-036 | Course-deliverable / human check | Before submission, check class homepage and final package | Confirm presentation slot, deliverable format, AI disclosure, student-authored report and repository | Missed administrative requirements | Signed/dated checklist of verified source, deadline and completed deliverables; not a claim of automatic course compliance |

**Gating rule:** Tests requiring exact mathematical equality or schema/provenance are hard gates. For stochastic checks, acceptance is **passing the preregistered screen OR an explicitly documented and scientifically justified review resolution**. A stochastic outlier is not automatically a bug; a confirmed bug is never excused as randomness. No single dataset is required to have an IPW or DR estimate close to truth. No test may assert `RMSE(DR) < RMSE(IPW)` or `SD(DR) < SD(IPW)` as a universal invariant.

## 20. Scientifically meaningful acceptance criteria

The following are **scientific go/no-go criteria**, not target effect sizes or invented experimental findings.

1. **Estimand fidelity (M):** `truths.csv` is exactly `[16,19,19.5]` by policy; every primary estimate uses that target. All three truth identities and policy contrast orientations pass independently verified algebra (TEST-008/009/030).
2. **Simulation fidelity (M):** reward conditional mean/variance formulas match the beta DGP; data support and recorded action probabilities are valid; deterministic checks pass; prespecified seeded distributional checks are inside bounds **or transparently triaged** (TEST-002–007).
3. **Estimator fidelity (M):** hand-calculated unnormalized IPW and two DR scores agree with implementations to numerical tolerance, including unequal action-propensity indexing test fixtures; no clipping, normalization, estimated propensities or oracle nuisance substitution (TEST-015–021).
4. **Evaluation independence (M):** distinct train/eval roles, independent stream IDs and reward-perturbation test demonstrate fitted model/policy outputs cannot depend on evaluation outcomes (TEST-013/014/024–026).
5. **Full replication accounting (M):** 3000 complete balanced-logging replications, each 9 finite primary estimate rows, exactly 27,000 rows/27 summary cells, and no duplicate or missing key; no failures quietly excluded (TEST-023/032/036).
6. **Statistical summaries (M):** empirical bias, SD, variance, RMSE and MCSE_bias use §14 definitions; decomposition identity holds, with B=1000 for final metrics. The RMSE-vs-n and bias-with-MCSE figures have auditably matching data (TEST-027–029/034).
7. **Scientific sanity (M):** unbiasedness-screen results and IPW scale checks are recorded for each eligible cell, with flags interpreted by MCSE-aware review. If a material anomaly remains unresolved, project status is **not scientifically validated**, even if scripts exit normally (TEST-035/048).
8. **Reproducibility (M):** same exact final config, code/env, and seed re-create semantically identical numeric outputs; different stream IDs generate independent realizations; manifest supports exact reconstruction of a replication from its lineage; test and file hashes are stored (TEST-025/026/031/033/047).
9. **Scope honesty (M):** repo excludes RQ1/learned policy, DM, propensity fitting, cross-fitting, long-term and clinical claims; if Level 3 is not run, outputs report `core-only`, not empty/fake unequal results (TEST-001/039/045/046).
10. **Optional levels (C):** when a Level 2 diagnostic or Level 3 scenario is represented as completed, pass its exact test and retain its separate outputs (TEST-040–044). Their absence does **not** invalidate a fully verified Level 1 core.
11. **Responsibility/delivery (M for course submission):** working documented code; report and scientific judgments authored and verified by the student; AI use attributed; presentation timing/format and final submission verified from authoritative course site (TEST-037/038/049).

**Priority ordering:** mathematical and provenance correctness → valid complete core → true-vs-estimated analysis → Level 2 explanatory diagnostics → Level 3 extension. Because increasing `n` simultaneously increases training and evaluation sample sizes, the study is **not** allowed to claim identification of the separate sources of RMSE change. No adjustment to the frozen DGP, policies, sample sizes, replication count or estimators is permitted on the basis of a desired RMSE ranking.

## 21. Expected outputs and course deliverables

**These are required future program artifacts, not files or research findings already produced.** Every generated numeric table/graphic must be created from actually executed, validated simulations and labeled with scenario, size, policy, estimator and units. The specification is a planning document; **it is not a report draft**.

| Artifact | Level | Expected content and naming | Acceptance |
|---|---|---|---|
| `results/<id>/config_resolved.json` | 1 | Full immutable scientific design + execution flags and seed | Matches `design_v1`, fingerprint and run manifest |
| `results/<id>/run_manifest.json` | 1 | Experiment, design/code/env/seed identities, condition counts, hashes, completion/validation status | All required fields populated; no collision/partial complete claim |
| `results/<id>/truths.csv` | 1 | Three analytically known policy values | Exactly `16,19,19.5`, keys unique |
| `results/<id>/estimates.csv` | 1 | All replication-level estimates/truth/errors | 27,000 finite rows core, 54,000 if Level 3 complete |
| `results/<id>/summaries.csv` | 1 | Bias, empirical variance, empirical SD, RMSE, MCSE_bias, B, true value | 27 rows core or 54 full; exact §14 calculations |
| `figures/rmse_by_n.png` | 1 | RMSE (minutes) vs evaluation sample size, readable separation by policy/estimator; balanced core | Plotted points exactly match summary, clear axes/legend |
| `figures/bias_with_mcse.png` | 1 | Empirical bias (minutes) with **Monte Carlo SE** (e.g. ±1 MCSE) by policy/estimator/size | Zero reference line, explicitly labeled uncertainty type, points match table |
| `diagnostics/fit_diagnostics.csv` | 1 | Per-replication OLS rank/condition and fit provenance for two models | 6000 core fitted-model records, no silent rank defects |
| `diagnostics/validation.json` | 1 | Tests, anomaly triage, numerical and distributional checks, software/seed metadata | All mandatory checks accounted for, failures classified |
| `figures/logging_comparison.png` | 3 | Balanced versus unequal RMSE/overlap comparison by policy/estimator; only if *entire Level 3 executed* | Never produced for `core-only`; two scenario label and all 54 summary cells accounted for |
| `diagnostics/theory_ipw.csv` | 2 | Analytical IPW SD vs empirical SD and screening status | Independent calculation check and correct units |
| `diagnostics/nuisance_mse.csv` | 2 | Observed-action and target-policy `μ` prediction MSEs, by full/reduced model | All enabled targets and model types with correct evaluation lineage |
| `diagnostics/paired_estimator_comparisons.csv` | 2 | Paired error-squared or RMSE comparison summaries where enabled | Within-replication comparison, no independent-bootstrap misuse |
| `diagnostics/policy_contrasts*.csv` | 2 | Three paired policy-value differences and their accuracy summaries | Correct contrasts 3/3.5/.5, no ranking/selection accuracy |
| `requirements.lock`, `pyproject.toml`, `README.md`, `SPEC.md` | 1 | Working environment and code/documentation records | Reproducibility instructions independently exercised |
| Test logs / test report | 1 | Actual pytest results and scientific diagnostics, with exact environment and seeds | All Level 1 hard gates pass and anomalous screens triaged |
| Presentation material | Course | Student-verified description of design, actual tables/figures, validation and limitations | Current class-homepage requirements verified; AI slide assistance disclosed as required |
| Student-authored final report | Course | Student's original explanatory prose using verified outputs, equations, limitations, citations and AI-use statement | **Not generated by this specification**; independently authored, checked and submitted by student |

**Minimum report/presentation outline topics (not prose to copy):** motivation and synthetic one-step setting → RQ2 and fixed population estimands → DGP with exact conditional mean/beta variance → randomized logging → three policies and truths → held-out OLS nuisance fits and estimator equations → replication design → RMSE and bias/SD/MCSE tables/figures → scientific validation and unexpected-result diagnostics → simulation and external-validity limitations → reproducible commands, software/seed record and AI attribution. The student must independently formulate interpretation and conclusions from **observed**, not imagined, outputs.

**Figure validity:** A line decreasing with `n` is a visualization of simulated RMSE, not evidence that training sample size alone caused the reduction. Error bars on bias plot are `mcse_bias` (precision of simulated bias), **not** confidence intervals for individual policy values; do not label them “95% CI”. If Level 2 bootstrap RMSE MCSE is added, label it separately and retain the full numeric summary. No required figure is a clinical benefit plot.

## 22. Scope exclusions

**Must not implement without an explicit, versioned scientific scope amendment:** RQ1/policy-learning training or tuning; stochastic or additional target policies; learned or dynamically optimized contextual bandits; deep reinforcement learning/MDP trajectories; further bandit estimator families; direct-method/oracle DR/normalized or clipped IPW; propensity estimation, misspecification or cross-fitting; observational confounding analysis; longitudinal MRT and repeated user effects; adherence, missingness or fairness experiments; expanded context/reward distributions; new sample-size sweep or altered B; formal coverage or clinical-effect intervals; policy ranking or selection accuracy; broad sensitivity studies and hyperparameter grids; live mobile reminder delivery, patient data, clinical deployment, dashboard/UI or web service. Level 2 and Level 3 are **already approved deferrable options**, not back doors for additional estimator or policy families.

**Non-goals:** no real HeartSteps data, no causal claim external to the specified synthetic randomized experiment, no population-health or long-term efficacy claim, no external validation of a real intervention, and no app. The original approved proposal's learned-policy work is recorded as historical/deferred in the README and project history but is **not** a `TODO` or feature request for Claude Code in this phase.

**Bug corrections vs scientific amendments:** Fix a verified sign, propensity, distribution, action-index, seed or schema bug; log the defective version and rerun affected conditions. Do not change DGP coefficients, reward family, target policy definitions, primary estimator variants, sample-size grid or replication budget because outcomes are surprising, inconvenient or unfavorable. A scientific-method change needs a separately authorized, dated design amendment and new `design_version`.

## 23. Academic-integrity requirements

- BIOSTAT 830, per the available course guide, permits AI brainstorming, research support, outlines, code drafting/debugging and grammar/style checks; instructor feedback also permits AI-assisted slides, with **student responsibility**. Any AI technology used in submitted work must be **cited as required**. Do not claim all methods/numbers are independently instructor-approved; DGP values were student-selected in Phase 2.
- The final submitted project **report sentences, paragraphs and sections must be independently written by the student**. This technical spec, interface pseudocode, mathematical definitions, figure requests and report *outline topics* are internal planning material, not text for submission as a report. No fabricated citations, real data, experimental results, claims or instructor approvals.
- Claude Code's role during later phases, if authorized, is bounded to implementation/debugging of this spec and generating computational outputs; it must not generate final report paragraphs or invent conclusions. The student must inspect code, verify tests, review figures and interpret actual results independently.
- README or submission disclosure must identify relevant AI tools and their roles; maintain an AI assistance/provenance log (tool, date/version if available, type of contribution, student verification). Do not present unexecuted tests or hypothetical numerical results as completed.
- Before submission, personally verify current Canvas/class-homepage instructions, any group-work permission if applicable, required attribution, and the accuracy of all claims. Distinguish the technically complete repository from the student's separate required presentation and report.

## 24. Unresolved issues and assumptions

**No blocking Phase 3 methodological decisions remain.** Items below are either administrative confirmations or engineering decisions that can be implemented under the specified contracts; none authorizes revisiting the frozen statistical design. Source status inherited from Phase 2 OPEN-01–OPEN-11.

| Issue | Status at SPEC v1.0.0 | Resolution / owner | Blocks Phase 4? |
|---|---|---|---|
| OPEN-01: presentation date/time/duration | Instructor said it **should be Dec 9, 2026**; not independently checked on class homepage | Student verifies current schedule and logistics | No; **blocks final presentation handoff until checked** |
| OPEN-02: Python environment and package versions | Proposed in §18.3; installation and compatibility untested | Implementer creates tested pinned lock, student approves reproducibility | No |
| OPEN-03: base RNG seed and stable mapping | Proposed deterministic `8302026` and `streams_v1` in §18.2 | Implementer follows schema and replay tests | No |
| OPEN-04: numerical/statistical thresholds | Set as **engineering screening defaults** in §18.4; empirical behavior not yet observed | Validate before full run; deviations triaged, not retroactively tuned to results | No |
| OPEN-05: secondary output formats/paths | CSV/JSON/PNG schemas fixed in §§15–16/21 | Implementer creates and schema-tests conditional records | No |
| OPEN-06: actual runtime/memory | No code or timings yet; 7M core rows/14M full planned | Benchmark vertical-slice smoke run, prioritize Level 1 | No, but a schedule risk |
| OPEN-07: completion of Level 2/3 | Both explicitly **deferrable**; final scope status must reflect actual execution | Student decides execution on feasibility grounds before interpreting results | No |
| OPEN-08: theoretical IPW integration implementation | §14 closed-form 4-cell polynomial computation proposed (alternative independently checked quadrature allowed) | Level 2 implementer validates, no impact on core | No |
| OPEN-09: original title says “Policy Learning” | Historical title preserved; no learned policy in current design | README/slide scope label must emphasize RQ2-only; cosmetic title adjustment optional | No |
| OPEN-10: report format, presentation slide count, submission method | Not verifiable from supplied sources | Student checks course homepage/Canvas; record authoritative instructions | No for code; **required before submission** |
| OPEN-11: internal implementation milestones | Nov 29 / Dec 3 / Dec 5 are adjustable planning targets, not course requirements | Student sets implementation timeline in later phase | No |

**Administrative baseline:** Course guide says final implementation, presentation and report are due **December 15, 2026, at 11:59 p.m. Eastern**. Instructor's December 9 presentation indication is provisional. Do not attribute December 3 or December 5 internal milestones to the instructor. The uploaded “syllabus” is a structured derived guide; verify course-site updates.

**Modeling assumptions (chosen, not missing):** independent contexts/decisions, synthetic randomization and positivity, continuous scaled-beta outcomes, fixed policies and analytical population truths, independent two-split OLS fitting and evaluation, no missing outcomes/user clustering/longitudinal causal process. The two OLS models have no regularization hyperparameter; the reduced model is intentionally wrong about treatment-effect interactions. Known propensity remains correct in both logging scenarios.

**Potential surprises that do not justify amendments:** non-monotonic finite-sample RMSE, a particular DR estimate with worse error than IPW, empirical bias briefly larger than a few MCSEs, or OLS predictions outside the physical support. Each receives the relevant documented diagnostic instead of clipping, dropping, reselecting seeds or silently redesigning the experiment.

## 25. Phase 3 completion checklist

### 25.1 Statistical and architectural completion

- [x] Three required sources read; original proposal and available course guide consulted; source authority differentiated (§1).
- [x] RQ2-only scope and no learned policy explicitly preserved (DEC-001/002; §§2/7/22).
- [x] Exact context distributions, mean, heterogeneity, beta outcome support and moments written without new scientific parameters (DEC-003–006; §§4–5).
- [x] Known balanced logging mandatory, optional unequal logging, positivity and recorded observed-action propensity formalized (DEC-012; §6).
- [x] Three policy probabilities and analytical population truths, with independent algebra checks and correct policy-specific matching, specified (DEC-002/005/017; §§7–9).
- [x] Ordinary unnormalized IPW; DR-full and DR-reduced; no other primary estimators, fully specified (DEC-007/020/025; §§10–11).
- [x] Independent train/evaluation splits, full/reduced OLS column order and counterfactual design recomputation, leakage-preventing interfaces, specified (DEC-008/024; §§11–12/17).
- [x] Exact `n_train=n_eval`, B grid, pairing, nuisance refit frequency, stream derivation and failure policy specified (DEC-009/010/019/022; §§13/18).
- [x] RMSE (primary), bias, empirical SD/variance, MCSE_bias, optional bootstrap RMSE MCSE and policy contrasts separated (DEC-011/021/029; §14).
- [x] Level 2 theoretical IPW, observed-action/policy-specific model MSE, optional diagnostics and priority hierarchy specified (DEC-018/026/027/028; §§14/16/20).
- [x] Modular Python architecture, signatures, types, schemas, reproducibility metadata and output names recorded (DEC-014/023; §§15–18/21).
- [x] Requirements `REQ-001…036`, tests `TEST-001…049`, mandatory-to-test mapping and objective acceptance criteria recorded (§§3/19/20).
- [x] Explicit instructor/course commitments, broader approved proposal history, honest limitations and AI-authorship boundaries retained (DEC-015/016/030/031; §§1/21–24).
- [x] Scope exclusions carried forward without an invented fourth estimator, learned policy or app (DEC-001/025/031; §22).
- [x] Internal audit confirms **no unresolved critical statistical/methodological contradiction**; OPEN-01/10 remain administrative (§24).

### 25.2 Decision coverage crosswalk (DEC-001–031)

| Phase 2 decisions | Exact implementing specification sections | Audit result |
|---|---|---|
| DEC-001 / DEC-002: RQ2, fixed targets | §§2,7,22 | Preserved; no learning |
| DEC-003 / DEC-004 / DEC-005 / DEC-006: mean, context, truths, beta noise | §§4–5,9 | All numerical values and moments preserved |
| DEC-007 / DEC-008: three estimators; independent nuisance fit | §§10–12 | Preserved; not cross-fit |
| DEC-009 / DEC-010: sample/replication grid | §13 | `n=500/1000/2000`, B=1000 preserved |
| DEC-011: accuracy summaries | §14 | Bias/SD/RMSE/MCSE and paired comparison preserved |
| DEC-012: two logging scenarios | §6 | Balanced required, unequal conditional |
| DEC-013: validation | §§18–20 | Exact, statistical, integration and reproducibility checks |
| DEC-014: modular code and CLI | §§15/17/18 | Lightweight Python with no UI |
| DEC-015: primary reporting | §§14/21 | RMSE, bias, conditional logging graphic |
| DEC-016: scope tiering | §§2/13/21 | Level 1 mandatory, Levels 2/3 conditional |
| DEC-017: fixed population estimand | §§8–9 | Exact truth, no evaluation-sample reference |
| DEC-018: theoretical IPW SD | §§14/19 | Level 2 formula and test |
| DEC-019: independent streams, shared eval | §§12/13/18 | Cross-condition unpaired; within-replication paired |
| DEC-020: ordinary IPW | §10 | Unnormalized Horvitz–Thompson |
| DEC-021: RMSE bootstrap MCSE | §§14/18/19 | Conditional B=1000 whole-row bootstrap |
| DEC-022: unexpected results | §§13/18–20/22 | Fail/triage and versioned rerun protocol |
| DEC-023: retention and traceability | §§16/21 | All replication results + manifest |
| DEC-024: explicit stable OLS | §§11/17 | 7/5 columns; `lstsq` |
| DEC-025: no DM estimators | §§3/10/22 | Excluded |
| DEC-026 / DEC-027: two nuisance MSE targets | §§14/16 | Conditional observed-action and policy-specific diagnostics |
| DEC-028: analysis priority | §§2/20 | Scope ladder enforced |
| DEC-029: policy contrasts | §§9/14 | Exact three paired contrasts, secondary only |
| DEC-030: clinical framing/caveats | §§2/14/21/23 | Synthetic short-term only |
| DEC-031: freeze | §§1/18/22/24 | Amendments only by explicit authorization |

### 25.3 Execution/hand-off checklist — **not completed in Phase 3**

- [ ] Implement code matching the approved interfaces in a later separately authorized phase.
- [ ] Create a working pinned Python environment and verify BLAS/runtime behavior.
- [ ] Execute automated hard tests and seeded stochastic sanity checks; record actual outcomes.
- [ ] Execute a smoke replication and benchmark runtime/memory without changing final scientific settings.
- [ ] Complete 3000 Level 1 replications, 27,000 primary rows, 27 summary cells, two accurate figures and full metadata.
- [ ] Investigate any anomalies and rerun verified defects with a versioned correction log.
- [ ] Decide and transparently record whether Level 2 and/or Level 3 were completed.
- [ ] Verify presentation date/format and final-project submission instructions on the class homepage.
- [ ] Student independently reviews results, writes report and interpretation, confirms AI citations.

**Phase 3 exit criterion:** The specification is complete and internally consistent enough to inform **Phase 4 planning**, but no implementation, test execution, numerical finding, presentation confirmation or final research narrative is claimed. **READY FOR PHASE 4** — subject only to ordinary engineering validation and nonblocking course-administration checks. **Do not begin Phase 4 automatically.**
