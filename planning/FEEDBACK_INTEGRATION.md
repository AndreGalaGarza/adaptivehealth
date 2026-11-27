# AdaptiveHealth — Phase 0: Instructor Feedback Integration

**Status:** Completed source review, with explicit decisions deferred to Phase 2. **Prepared:** November 21, 2026. **Purpose:** Internal planning reference, not report-ready prose.

## 1. Sources reviewed

| Source | Authority | Availability and use |
|---|---|---|
| Instructor's email responses (supplied verbatim in conversation) | Highest authority for the five questions answered | Available; quoted below |
| Approved AdaptiveHealth proposal (`BIOSTAT 830 AdaptiveHealth Final Project Proposal.md`) | Authoritative original project commitments | Available |
| `Syllabus - BIOSTAT 830 (AI Statistically Speaking).md` | Course-level requirements; uploaded document is a structured course guide derived from the nine-page syllabus | Available; no separate rubric or final-project instructions posted, per student |
| `Fall 2026 Final Project Minimum Viable Products.md` | Prior AI recommendations, not course requirements | Available |
| `Fall 2026 Final Projects Plan Updated Nov 17.md` | Prior internal milestones and scheduling | Available |
| `Fall 2026 Final Projects and Deliverables.md` | Prior AI cross-project synthesis | Available |

**Provenance caveat:** The supplied syllabus file identifies itself as a *ChatGPT Project Guide* distilled from a nine-page course syllabus; it is not the original nine-page document. Its course-policy and deadline statements are treated as the available course guide, not independently checked against Canvas. No separate project rubric is available. The email includes the student's questions and the instructor's short answers; only the latter count as instructor feedback.

## 2. Executive summary

**Primary change:** The instructor twice recommended prioritizing RQ2, accuracy of IPW and doubly robust (DR) offline policy-value estimators. This is a recommendation to narrow the study, **not** a categorical ban on RQ1 or a formal amendment specifying exactly which policies to drop. The original two-question proposal remains the reference for what was proposed; the RQ2-centered design is now the preferred planning direction, pending a student choice about retaining a learned policy as an evaluation target.

A documented, functioning code repository suffices; no user-facing app is requested. AI-assisted code and slides are allowed, with student responsibility and citation obligations. The instructor said the presentation *should* be December 9 and directed the student to the class homepage for confirmation. The December 15, 11:59 PM deadline is supported by the course guide. The largest remaining design issue is how to compare IPW and DR fairly against true values without letting policy-training data leak into evaluation.

## 3. Instructor feedback register

| ID | Instructor's actual response | Topic / feedback type | Implication and certainty | Action |
|---|---|---|---|---|
| FB-001 | “Just reasonably well-documented, working code repo would be good enough.” | Software deliverable; **explicit clarification** | Explicitly says a functioning documented repository suffices in answer to app-versus-simulation question. It does not prescribe language, package structure, or test framework. | **PRESERVE** reproducible code; **REMOVE** app/UI requirement from planning. |
| FB-002 | “yes. the author takes full responsibility though.” | AI-assisted coding; **explicit approval with responsibility condition** | Permits AI help with coding/debugging; student must verify and own work. Course guide separately requires AI citation. | **PRESERVE** AI-assisted workflow with verification, citation, and human accountability. |
| FB-003 | “Yes. date of presentation please refer to class homepage's schedule - it should be dec 9.” | Slides and presentation; **explicit approval** of AI-assisted slides, **provisional scheduling clarification** | Slide assistance permitted. December 9 is *tentative* (“should be”) and must be checked on class homepage. Does not authorize AI-written report paragraphs. | **PRESERVE** slide assistance within course rules; **CLARIFY** actual presentation date, time, length, and submission. |
| FB-004 | “RQ2 if you only choose one.” | Research scope; **recommended methodological prioritization, conditional** | Instructor prefers RQ2 if one research question is retained. Does not expressly forbid two questions. | **MODIFY** primary objective toward RQ2; **CLARIFY** whether a learned policy remains as a secondary demonstration. |
| FB-005 | “Just focus on RQ2 if possible.” | Simplification; **recommended methodological change** | Reinforces RQ2-first scope; “if possible” is advisory rather than absolute. | **MODIFY** MVP to make estimator validity the main scientific result; **DEFER** comprehensive RQ1 policy-performance comparisons. |

**Completeness:** Five substantive responses identified and registered. The instructor did **not** explicitly approve every unmentioned DGP or estimation detail.

## 4. Proposal-versus-feedback comparison

Statuses: **CONFIRMED** explicit endorsement/clarification; **REVISED** feedback clearly supports change; **UNCHANGED** no comment (not approval); **UNRESOLVED** needs choice/verification; **OPTIONAL** nonessential suggestion; **CONFLICT** incompatible source claims.

| Topic | Original proposal | Instructor feedback | Status | Implications |
|---|---|---|---|---|
| RQ1 learned-versus-fixed/rule-based policy performance | Explicit RQ1 | RQ2 preferred if narrowing | **REVISED** | Deprioritize full RQ1 comparison; retain only if needed to support RQ2 or if time permits. |
| RQ2 IPW/DR accuracy | Explicit RQ2 | Twice prioritized | **CONFIRMED** | Primary research objective. |
| Contextual-bandit framing | Explicit | None | **UNCHANGED** | Can remain as setting, not necessarily centerpiece. |
| Three contexts: recent activity, exercise opportunity, time of day | Explicit | None | **UNCHANGED** | Distributions not specified. |
| Independent simulated decision points | Explicit | None | **UNCHANGED** | Do not imply longitudinal dependence or actual MRT inference. |
| Binary reminders and 0.5/0.5 assignment | Explicit | None | **UNCHANGED** | Positivity holds for both actions under stated randomization. |
| Heterogeneous reward mechanism | Explicit qualitative description | None | **UNCHANGED** | Functional form, noise, bounds unspecified. |
| Fixed and rule-based policies | Explicit | RQ2 focus | **UNRESOLVED** | Choose a small prespecified set for estimator comparison. |
| Regularized learned policy | Explicit | RQ2 focus | **UNRESOLVED** | Retain as optional target or defer, without confusing policy-learning and estimator accuracy. |
| Separate training/evaluation data | Explicit | None | **UNCHANGED** | Protect if any policy or nuisance model is fitted. |
| True policy values from simulator | Explicit | None | **UNCHANGED** | Essential benchmark for RQ2. |
| IPW and DR | Explicit | RQ2 prioritized | **CONFIRMED** | Core estimators. |
| Repeated simulation bias/variance | Explicit | RQ2 prioritized | **UNCHANGED** | Core evaluation; repetition count unspecified. |
| Working software | Proposal implies implementation | Repo sufficient | **CONFIRMED** | No UI requirement. |
| AI coding/slides | Not project methods | Allowed with responsibility | **CONFIRMED** | Cite tools and validate all outputs. |
| Presentation date | Not in proposal | “should be dec 9” | **UNRESOLVED** | Check homepage; prior plan's TBD is older uncertainty, not an incompatible instruction. |
| Final deadline | Not specified in proposal | No change | **UNCHANGED** | Course guide: Dec 15, 11:59 PM ET. |
| Report authorship | Proposal discloses prior AI assistance | No change to syllabus restriction | **UNCHANGED** | Student writes final report sentences/paragraphs. |

No direct **CONFLICT** between the instructor's statements and the original proposal: the two-question proposal is broader than the instructor's subsequent *recommendation*, not logically incompatible with it. The earlier AI MVP recommends both RQs and is superseded as a *priority recommendation*, not a binding requirement.

## 5. Methodological implications

The four distinct targets are: **(i)** policy-learning performance, **(ii)** true policy values under the known DGP, **(iii)** offline estimated values, and **(iv)** estimator bias/variance over repeated samples. RQ2 directly concerns (iii)–(iv), using (ii) as ground truth; (i) can be secondary.

| Domain | Established in proposal | Explicit instructor change | Still to decide / Phase 2 verification |
|---|---|---|---|
| Data-generating process | Independent decisions, three contexts, binary action, probabilistic context/action-dependent reward | None | Context distributions, conditional mean, effect heterogeneity, reward noise, plausible activity-minute support, sample sizes. |
| Randomization/identification | Known 0.5 assignment for each action | None | Ensure logged propensities match actual generator; positivity and independent draws; causal reading limited to defined synthetic intervention mechanism. |
| Policy learning | Regularized conditional reward regression and fixed/rule/learned alternatives | RQ1 deprioritized | Whether learned policy is included; how to predefine policies; tuning only on training data. |
| True values | Simulator-known value of each target policy | None | Analytic integration vs independent large Monte Carlo reference; reference error must be negligible or quantified. |
| Offline evaluation | Separate evaluation data; IPW/DR | RQ2 primary | Exact estimands, policy action probabilities, whether comparison uses identical evaluation samples. |
| IPW/DR | Named estimators | None | Explicit formulas; known propensity vs estimated; nuisance model fit without evaluation leakage; numerical validation. |
| Repetitions | Bias and variance across datasets | None | Replication count, evaluation sample size, random-seed scheme, Monte Carlo uncertainty, reporting of bias/variance (and optionally MSE). |
| Interpretation | Simulated short-term activity, no real-user or long-term causal claims | None | Do not claim universal DR superiority, real-world efficacy, or long-term health effects. |

**INDEPENDENT METHODOLOGICAL CONCERNS (not instructor feedback):**

1. **DR correctness:** For a policy \(\pi\), known logging propensity \(e(a\mid c)\), and outcome regression \(\hat m(c,a)\), a standard evaluation-sample DR score is \(\sum_a\pi(a\mid C_i)\hat m(C_i,a)+\frac{\pi(A_i\mid C_i)}{e(A_i\mid C_i)}[R_i-\hat m(C_i,A_i)]\). IPW uses \(\frac{\pi(A_i\mid C_i)}{e(A_i\mid C_i)}R_i\). Average scores over evaluation observations. Define policy stochasticity consistently.
2. **Training leakage:** If \(\hat m\) or the target policy is fitted using evaluation outcomes without appropriate cross-fitting, the simple held-out estimator interpretation may fail. Separate policy-training, nuisance-training, and evaluation roles or justify a valid cross-fitting design.
3. **Changing estimand:** A learned policy varies across training replications. Distinguish bias conditional on a learned policy and its true value from comparison to a single fixed population target. Evaluate each learned policy against its *own* simulator truth.
4. **True-value precision:** A finite reference simulation is not literally exact. Use an analytic value when feasible, or document Monte Carlo error.
5. **DR interpretation:** With correctly known randomized propensities, both IPW and appropriately constructed DR can be unbiased even when the outcome model is imperfect, under the stated independent evaluation design. DR is not automatically lower-variance in every finite sample. Do not manufacture a finding favoring DR.
6. **Activity-minute plausibility:** A generic noisy reward equation can yield negative or >60-minute outcomes. Choose and validate an appropriate outcome mechanism; do not invent parameters until design decisions are made.
7. **Design limitation:** Independent decision points are not a longitudinal micro-randomized trial with within-person dependence or delayed effects. HeartSteps is inspiration, not a data source or an equivalence claim.

## 6. Revised MVP recommendations

| Component | Classification | Authority / rationale |
|---|---|---|
| One reproducible synthetic DGP | **PROTECT** | Original proposal; necessary for known truth. |
| Three context variables, with a simple documented distribution | **PROTECT** | Explicit proposal; numerical distribution still a decision. |
| Binary randomized action with known logging propensity | **PROTECT** | Explicit proposal; necessary for IPW/DR. |
| Small prespecified fixed/rule policy targets | **PROTECT** | Original proposal, reduced to sufficient targets for RQ2; number/rule needs choice. |
| Full comparative claim that learned policy outperforms baselines | **DEFER** | Instructor RQ2-first recommendation; not required to answer RQ2. |
| Regularized learned policy | **CLARIFY** | Original commitment, but can be secondary to RQ2; decision in Phase 2. |
| Independent policy training/evaluation | **PROTECT** | Explicit proposal; especially essential if learning retained. |
| Simulator-grounded true policy values | **PROTECT** | Central benchmark for RQ2. |
| IPW and DR estimators | **PROTECT** | Original proposal and instructor priority. |
| Repeated simulations, estimator bias and variance | **PROTECT** | Direct operationalization of RQ2. |
| Reproducible code, tests/checks, tables/figures, limitations | **PROTECT** | Instructor repo clarification, course reliability/reproducibility priorities; particular test tooling is recommendation. |
| User-facing app, deployment, deep RL, extra algorithms, broad sensitivity sweeps | **REMOVE** from MVP | Unsupported expansions; instructor says repo enough. |
| Extra policy comparisons or scenarios | **DEFER** | Can be added only after complete RQ2 analysis, not assumed mandatory. |

**Change explicitly motivated by instructor:** Make RQ2 the principal research question and minimize RQ1 scope. **Independent technical recommendation:** Use prespecified target policies first, clean sample separation, and exact/validated estimator formulas to produce a defensible RQ2 result before attempting learned-policy extensions.

## 7. Unresolved methodological questions

### Critical

1. **Which policies constitute the RQ2 targets?** Why: estimand and required code depend on policy definitions. Missing: instructor gave no specific target policy set. Reasonable: two fixed policies plus one simple context rule; or add one separately learned policy. **Instructor clarification:** optional if keeping RQ2 central; seek it if worried about departing from approved policy-learning commitment. **Phase 2:** yes.
2. **How are true policy values computed and verified?** Why: estimator bias has no valid benchmark otherwise. Missing: DGP functional form/context distribution. Alternatives: analytic expectation, independent high-precision Monte Carlo, or both. **Instructor clarification:** no, unless design materially departs from proposal. **Phase 2:** yes.
3. **How will learned-policy and nuisance-model fitting avoid evaluation leakage?** Why: otherwise estimator comparisons may be biased by design. Missing: precise data partitions/model-fitting plan. Alternatives: independent train/nuisance/evaluation samples or documented cross-fitting. **Instructor clarification:** no. **Phase 2:** yes.
4. **What is the DGP, including valid reward range and heterogeneous effects?** Why: determines ground truth and realism. Missing: distributions, mean and noise mechanisms. Alternatives: bounded outcome model or carefully validated truncated model. **Instructor clarification:** no. **Phase 2:** yes.

### Important

5. **Should RQ1 appear only as background or as a secondary descriptive comparison?** Missing: student scope decision; alternatives RQ2-only or small RQ1 supplement. Instructor already prefers RQ2; another email is not strictly needed. **Phase 2:** yes.
6. **Which sample sizes and replication budget are computationally feasible?** Missing: no numerical commitments. Alternatives: one main sample-size configuration with enough replications for stable Monte Carlo summaries; optional limited size comparison. **Instructor clarification:** no. **Phase 2:** yes.
7. **Will DR use known true logging propensities and an estimated reward nuisance model?** Missing: implementation details. Preferred: use known 0.5 propensity to isolate outcome-regression effects; alternative estimated propensities only if a distinct scientific reason arises. **Instructor clarification:** no. **Phase 2:** yes.
8. **How will variability be summarized?** Missing: variance definition, replication uncertainty, conditional-vs-unconditional target. Alternatives: empirical bias/variance plus Monte Carlo SE and MSE as secondary. **Instructor clarification:** no. **Phase 2:** yes.
9. **What presentation date and format are actually assigned?** Missing: class homepage confirmation. Instructor said *should* be Dec 9. **Instructor/class-homepage verification:** yes. **Phase 2:** administrative follow-up, not a technical grilling question.

### Minor

10. Repository naming/layout, Python environment manager, plotting library, figure styling, test framework, and documentation format can be chosen using straightforward defaults in later phases.

## 8. Implications for the five subsequent phases

- **Phase 1 — Project description:** Make RQ2 the primary scientific contribution; preserve the original proposal as historical scope; state learned-policy comparison as unresolved/secondary rather than a promised primary outcome.
- **Phase 2 — Grilling interview:** Resolve the critical design choices above, including target policies, truth calculation, DGP, separation, and replication strategy. Do not ask again about answered instructor permissions.
- **Phase 3 — Technical specification:** Specify estimands, stochastic/deterministic policy interface, DGP distributions, estimator formulas, nuisance training, reproducibility contracts, and statistical validation.
- **Phase 4 — Implementation plan:** Prioritize one verified DGP → true values → IPW/DR on independent data → repeated-run bias/variance; add learned-policy functionality only after core is sound or if Phase 2 explicitly retains it.
- **Phase 5 — Implementation and quality enforcement:** Test numerical correctness, propensities, independence, replication accounting, clean-run reproducibility, truthful result interpretation, and human-authored report/AI citation.

## 9. Schedule and deliverable implications

| Milestone | Status | Consequence |
|---|---|---|
| Nov 29: first complete policy/estimator experiment | **INTERNAL** (Nov 17 execution plan) | Prioritize one end-to-end RQ2 run, not a UI or algorithm expansion. |
| Dec 5: AdaptiveHealth experiment freeze | **INTERNAL** | Freeze DGP/policies and produce repeatable estimates; may be adjusted if validity work demands it. |
| Dec 9: in-class presentation | **PROVISIONAL INSTRUCTOR GUIDANCE** | Verify homepage, duration, and slide submission; prepare results before this date if confirmed. |
| Dec 15, 11:59 PM ET: implementation, presentation, report | **COURSE GUIDE DEADLINE** | Hard final delivery target; do not assume presentation occurs that day. |

**Schedule risks:** Presentation likely precedes final submission by six days; a Dec 5 freeze leaves only a few days for numerical verification and presentation. Other course commitments peak in early December. An unexpectedly complex learned-policy comparison would threaten the RQ2 core. Submission format, report length, slide count, and presentation duration are not established in supplied primary guidance.

## 10. Academic-integrity constraints

The course guide permits brainstorming, information gathering, code drafts, outlines, and grammar/style checking, and requires citation of AI technologies used. The instructor expressly permits AI-assisted code/debugging and slide assistance, with student responsibility. **Do not place AI-written sentences, paragraphs, or papers in the final term-project report.** Student must independently verify code, interpret actual results, write report prose, and be able to defend all methods and findings. This planning document is internal; it is not a submission-ready report. No experimental findings are asserted here.

## 11. Decision-control register

| Class | Decision / boundary |
|---|---|
| **Binding** | The original proposal defines RQ1 and RQ2; course requires implementation/presentation/report, AI attribution and student authorship; final due Dec 15, 11:59 PM ET. |
| **Instructor-confirmed** | A functioning, reasonably documented code repo suffices; AI coding/slides permitted with accountability. |
| **Strong provisional recommendation** | Prioritize RQ2 and avoid a full RQ1-focused experiment. |
| **Unresolved** | Target policy set; retain learned policy? DGP; true-value calculation; estimator/nuisance design; replications; actual presentation slot/format. |
| **Prohibited scope expansion absent new evidence** | Deep RL, extra bandit algorithms, real-patient deployment, full mobile app, broad sensitivity campaigns. |

## 12. Phase 0 completion checklist

- [x] Actual instructor responses examined; all five substantive comments registered.
- [x] Original proposal and all three planning guides reviewed.
- [x] Available BIOSTAT 830 course guide reviewed; no separate rubric posted per student.
- [x] Instructor instructions separated from original proposal and prior AI recommendations.
- [x] RQ1 and RQ2 preserved as originally stated; RQ2 priority documented.
- [x] Statistical validity concerns explicitly labeled as independent concerns.
- [x] No unprovided parameter values or results invented.
- [x] Scope, schedule, academic-integrity rules, and unresolved decisions recorded.
- [ ] Presentation slot verified against class homepage.
- [ ] Phase 2 decisions resolved (not required to complete Phase 0).

**Phase 0 source comparison: COMPLETE.** **Ready for Phase 1: YES**, with unresolved design choices intentionally reserved for Phase 2. No implementation has been undertaken.
