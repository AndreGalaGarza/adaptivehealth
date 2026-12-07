# AdaptiveHealth presentation preparation

Private study aid, prepared with AI assistance. Explain the material in your own words and verify it yourself. This is not final-report text.

**One sentence:** We simulated randomized reminder data with known policy values and compared how accurately IPW and two doubly robust estimators recovered those values.

**30 seconds:** Imagine an app has randomly sent activity reminders and recorded what happened. We want to estimate the average activity that would result from a different fixed reminder rule, without deploying that rule. We created synthetic data where the answer is known, then repeatedly estimated it. Both doubly robust variants had about half the RMSE of ordinary IPW in these particular settings; this is a simulation finding, not proof of clinical benefit or a universal estimator ranking.

**Question and purpose:** How accurately can IPW and DR estimate values of three fixed mobile-health policies from randomized logs? Researchers often need to evaluate rules before investing in prospective studies. Each simulated row contains context, a random reminder decision, and next-hour activity; no actual participants or HeartSteps data were used. The full experiment has 1,000 independent training/evaluation pairs per sample size. Known randomization and useful outcome predictions produced lower observed DR RMSE here. This does not establish real-patient effectiveness, long-term outcomes, learned policies, or general superiority of DR.

## Slide-by-slide cues

The schedule totals **11:40**, leaving 20 seconds before the strict 12-minute limit; questions have a separate 3 minutes. Cumulative times include the title. Refer to physical slide numbers below.

### 1. AdaptiveHealth — 0:15, cumulative 0:15
Purpose: introduce the fixed-policy evaluation question. Say your name and course, then “This is a synthetic comparison of IPW and doubly robust policy-value estimators.” Point to the subtitle. Transition: “Why might we want an offline estimate?” Skip affiliation details if late. Avoid implying the policy was learned.

### 2. Can we judge a reminder policy without deploying it? — 0:55, cumulative 1:10
Purpose: motivate the research question. A policy is a rule mapping context to an action; offline evaluation reuses existing logged decisions. State the question, the three fixed rules, and that all data are synthetic. Point to scope and data boxes. Transition: “Here is what one simulated decision contains.” Skip the full list of accuracy measures if late. Randomized logs identify policy values here only under the stipulated consistency, randomization and overlap assumptions.

### 3. Synthetic data: independent one-step decisions — 1:15, cumulative 2:25
Purpose: describe data and simulator. Context C comprises recent activity C1, availability C2 and evening C3; action A is a reminder; reward R is next-hour minutes. The displayed mean μ specifies the conditional expected reward; the beta distribution adds bounded random variation. Point to the interaction A·C2: reminder effect depends on availability. The listed effects are simulator assumptions, not estimates in patients. Transition: “The randomization and target rules determine what we can evaluate.” If late, omit the beta variance formula. E means expectation; Var means variance.

### 4. Randomized logging and three fixed target policies — 1:00, cumulative 3:25
Purpose: distinguish logging from target rules and explain truth. A is 0/1 with probability 0.5 for each action. Point to the table: never 16, always 19, available 19.5 minutes. These are analytical population values, not estimated results. Availability increases the simulated reminder effect; avoiding unavailable contexts gives the highest stipulated value. π(C) is the target action, e(A|C) is the probability of the action actually observed. Transition: “How can random logs estimate these values?” Skip the four-cell arithmetic if late.

### 5. Estimators: weighting alone, or weighting plus an outcome model — 1:40, cumulative 5:05
Purpose: teach the central methods. Point to IPW: indicator 1{A=π(C)} is one for a match and zero otherwise; inverse propensity 1/0.5 is 2; divide by n, the entire evaluation sample. V̂ is the estimated average policy value, i indexes observations, Σ sums, R is reward. For DR, m̂(C,a) is a prediction trained separately: predict the target action's outcome for everyone and add a weighted observed residual R−m̂(C,A) on matches. Full OLS includes the two action interactions; reduced omits them. Known correct logging makes the expected correction cancel prediction error even for reduced OLS, under the design assumptions. Transition: “We repeat this on fresh datasets to measure accuracy.” If late, omit listing every regression term. Avoid saying both models must be correct, or that DR is always best.

### 6. Held-out evaluation, repeated 1,000 times per sample size — 1:10, cumulative 6:15
Purpose: explain design and metrics. Follow the diagram: train models on n independent decisions, evaluate nine combinations on a separate n decisions, compare with exact truth. Both n's are 500, 1,000, or 2,000; each setting has 1,000 independent pairs. Bias is average signed error, SD measures spread, RMSE measures typical error magnitude, MCSE measures simulation uncertainty in bias. Transition: “The primary metric is RMSE.” Skip the formula for MCSE if behind. Do not confuse 1,000 repetitions with the number of observations per dataset.

### 7. DR had about half the RMSE of IPW in every setting — 1:20, cumulative 7:35
Purpose: show primary empirical finding. The plot illustrates only the available policy; horizontal axis is both training and evaluation n, vertical axis is RMSE in minutes, and lower is better. Blue IPW lies above both DR curves. Across all three policies and sizes, IPW/DR RMSE is 1.99–2.22; all are observed ratios, not confidence intervals. As both sizes quadruple, RMSE falls to 0.50–0.51 of its initial value. Transition: “Is this due to systematic bias or variability?” If late, give one ratio and point to the table for other policies. No causal claim about changing just training or just evaluation size.

### 8. Bias was small relative to variability in all 27 cells — 1:10, cumulative 8:45
Purpose: explain secondary results and uncertainty. The plot shows available-policy bias in minutes; bars are ±1 MCSE of simulated bias, not confidence intervals for a patient's outcome or a policy value. Across all 27 cells, largest absolute bias/MCSE is 2.27, and squared bias is at most 0.5% of MSE. This describes the run; it does not prove zero bias in every finite sample. Variability largely drives RMSE here. Transition: “The table shows the other policies and model variants.” If late, omit the squared-bias percentage. Do not call ±1 MCSE a 95% interval.

### 9. RMSE in minutes, by policy and estimator — 1:00, cumulative 9:45
Purpose: show all nine policy/estimator combinations. Point to always-send at n=500: IPW 1.010, full DR 0.475, reduced DR 0.483 minutes. Reduced DR RMSE is 1.1–2.7% above full DR across settings; outcome-model error can affect efficiency despite correct propensities. DR uses a separate training sample; the available cross-size comparison is not a designed equal-budget experiment. Transition: “How do we know the calculations are credible?” Skip the cross-size comparison when late. No uncertainty intervals for RMSE differences were calculated.

### 10. How the results were checked — 0:40, cumulative 10:25
Purpose: establish reliability. Point to complete counts, independently recomputed 27,000 estimates, and clean replay. Tests check formulas, independence and deliberately invalid inputs; stochastic screens found no flags. Largest independent relative estimate discrepancy was 6.1×10⁻¹⁵. Transition: “Now, what do these findings mean?” If behind, name only independent recomputation and replay. Passing checks is not proof that the simulator represents real people.

### 11. Discussion: what this does and does not show — 1:05, cumulative 11:30
Purpose: interpret and bound conclusions. In this setup, DR predictions substantially reduced error relative to IPW; this supports considering outcome models in future randomized-log evaluations. Synthetic effects and independent one-step records cannot establish clinical benefit, long-term effects or performance with wrong propensities. Point to the simultaneous growth of both sample sizes and lack of RMSE-difference intervals. Policy gaps are simulator-defined; actual estimated contrasts were not studied. Transition: “Thank you; I welcome questions.” Skip the numeric policy gaps if behind. Do not recommend deployment based on these results.

### 12. Thank you. Questions? — 0:10, cumulative 11:40
Purpose: invite questions; references and AI disclosure are on this slide. Leave it visible during the additional three-minute question period. If late, say only “Thank you.” The AI disclosure covers prior tools and Codex assistance; you remain responsible for the content.

## Concepts, examples and formulas

- **Contextual decisions:** a rule uses information available at a decision time. Context C is information before the action, action A is what was done, and reward R is the later outcome. A target policy π maps each possible C to a desired action; the logging policy is the mechanism that actually selected A in the data.
- **Randomization and propensity:** random assignment makes action known by chance within each context. The propensity e(a|C) is the probability of action a given C. Use the observed-action propensity e(A|C): if A=0 it is 1−P(A=1|C). Here both are 0.5.
- **Counterfactual outcome:** the outcome that would have occurred under an action, including one not observed. We only see the outcome of the action taken. Under the simulator's consistency and randomized assignment, observed conditional means identify the target-action means. Positivity/overlap means every target action has positive logging probability in relevant contexts; here it is 0.5.
- **Policy value and truth:** V(π)=E[μ(C,π(C))], the expected reward over the simulator's context distribution if the rule is followed. μ is the conditional expected reward. Averaging μ over independent C2 and C3 and E(C1)=30 gives never 16. Always adds −2+8(0.5)+2(0.5)=3, giving 19. Available adds 0.5×(6+2×0.5)=3.5, giving 19.5. These are analytic truths, not sample estimates.
- **IPW:** mean over all n of 1{A=π(C)}R/e(A|C). Inverse weighting compensates for observing the policy's action only some of the time. Example, purely illustrative: four evaluation records, rewards 10, 20, 30, 40; only the first and third match, each with e=0.5. IPW=(2×10+0+2×30+0)/4=20. It is not divided by the sum of weights.
- **DR:** mean of m̂(C,π(C)) + 1{A=π(C)}[R−m̂(C,A)]/e(A|C). Outcome regression estimates the reward mean from training data. For the same four illustrative records, suppose target predictions are 12, 18, 25, 35, and predictions for observed actions in the two matching records are 12 and 25. The four scores are 12+2(10−12)=8, 18, 25+2(30−25)=35, 35; the DR estimate is (8+18+35+35)/4=24. This toy calculation is not a project result.
- **Correct specification and misspecification:** the full OLS design includes the true conditional-mean terms. The reduced version omits action-by-availability and action-by-time interactions, so it cannot generally express that mean. Residual correction adjusts prediction errors on matching rows.
- **Double robustness:** under standard identification and regularity conditions, DR can be consistent if either the propensity model or the outcome mean is correct; additional conditions matter when both are estimated. In this experiment, propensities are known and the independent training set makes m̂ fixed when averaging evaluation data. Conditional on C, the weighted residual's expectation is μ(C,π(C))−m̂(C,π(C)), cancelling prediction error. This explains unbiasedness even with reduced OLS; the remaining variance depends on prediction quality. The experiment did not test incorrect propensities.
- **Independence and leakage:** nuisance models use separate training records; policy values use evaluation records. This allows the conditional argument above and prevents evaluation outcomes from training the model. Leakage means evaluation information wrongly influences fitting or selection, potentially distorting assessment.
- **Monte Carlo:** simulation generates many independent datasets under a specified world. A replication is one complete training/evaluation pair; sample size is the number of observations within each dataset. Error is estimate minus true value; bias is mean error; empirical variance is the sample variance of errors, and SD its square root. RMSE is the square root of mean squared error; it combines bias and spread. MCSE(bias)=SD/√1000 describes uncertainty from only 1,000 simulations, not uncertainty for an individual policy estimate. With sample variance denominator B−1, empirical RMSE² = bias² +(B−1)/B × empirical variance. Finite-sample patterns can deviate from theoretical expectations by chance.

## Reading the verified results

All values derive from `artifacts/core-design-v1-20261202/summaries.csv`; the primary run is `core-design-v1-20261202`. On slide 7, lower RMSE indicates closer typical estimates to the true value. For available at n=500, IPW is 1.0074 minutes, DR-full 0.4545 and DR-reduced 0.4600; at n=2000 they are 0.5102, 0.2294 and 0.2326. Every policy/size has lower DR RMSE than IPW in this run. The reduction plausibly reflects weighting residuals instead of entire rewards, but the exact magnitude depends on this simulator. No RMSE interval or paired difference test was computed.

Slide 8's available n=500 biases are +0.0321, +0.0247, +0.0231 minutes for IPW, full and reduced; MCSEs are 0.0319, 0.0144 and 0.0145. At n=2000 they are −0.0121, +0.0089, +0.0071, with MCSEs 0.0161, 0.0073, 0.0074. Modest deviations can arise from simulation variability; small bias alone does not imply small RMSE. Across all settings the maximum standardized absolute bias is 2.27 and the prespecified six-MCSE screen passes, which does not prove exact zero. On slide 9, full and reduced are close in this world; a plausible explanation is that residual noise dominates the omitted-interaction prediction error, but that mechanism was not directly tested. Comparing n=500 DR with n=2000 IPW uses different data budgets and does not isolate training effects.

## Anticipated questions

- **Why synthetic?** Exact policy values are available for measuring estimation error; the tradeoff is uncertain real-world relevance.
- **Why evaluation, not learning?** Instructor feedback prioritized RQ2; all rules were fixed before simulation. No learning experiment was run.
- **Logging versus target policy?** Logging generated the observed random actions; a target policy specifies the alternative action of interest.
- **Why known truth?** The conditional reward mean and context distribution were specified, so their expectation under each rule is analytic.
- **Why IPW with randomized actions?** Randomization identifies the estimand, but a context-dependent policy selects different actions in different contexts. IPW reweights matching observations to estimate its overall mean; other valid estimators are possible.
- **Why inverse weights?** A matching action sampled half the time represents twice as many similar decisions in expectation.
- **What makes DR doubly robust?** Either correctly specified nuisance component can provide consistency under appropriate assumptions; only the known-correct propensity branch was examined here.
- **Why misspecify? Why is reduced unbiased?** To examine resilience and efficiency; known propensities make the expected residual correction cancel prediction error with independent training.
- **Is DR always better?** No. Both DR variants had lower empirical RMSE here; different models, data, and overlap can change that.
- **What if propensity is wrong?** Correct outcome regression may still protect DR under its assumptions; with both components wrong, bias can result. This scenario was not tested.
- **Why independent samples?** It avoids outcome leakage and makes the nuisance function fixed relative to evaluation randomness. Cross-fitting is a possible future design, not studied here.
- **Why these sample sizes and 1,000 replications?** They are prespecified design choices spanning increasing n and providing a practical simulation precision; 1,000 is not proof of a particular RMSE precision.
- **Bias versus RMSE?** Bias is signed average error, while RMSE measures overall typical magnitude, including variance.
- **MCSE?** The estimated standard error of the simulation's bias estimate across repetitions, not a patient-level standard error.
- **What did you observe?** DR RMSE was roughly half IPW in all nine policy/size combinations; reduced and full DR were close; uncertainty on their RMSE differences was not estimated.
- **Are comparisons fair in data use?** DR additionally uses n independent training observations; no designed equal-total-budget comparison was made.
- **Did sample size effects come from training or evaluation?** Both changed together, so we cannot identify their separate effects.
- **Why is available truth higher?** The assumed reminder effect is much larger when available; this is built into the simulator.
- **What could public-health researchers use?** The study motivates evaluating fixed rules with known randomized propensities and careful outcome models before prospective testing; it does not support clinical deployment.
- **Generalize to real patients?** Not without real-world validation, longitudinal dependence, adherence, missingness and realistic logging.
- **Future work?** Potentially study estimated or unequal propensities, longitudinal trajectories, and uncertainty for paired RMSE differences. These are hypothetical extensions, not results from this project.
- **What did AI do?** Prior AI tools assisted planning, coding, checking and slides; OpenAI Codex prepared this final deck revision and guide. The presenter must verify and own the material.

## Rehearsal

1. Read the one-sentence overview and explain the truth calculations and the two toy estimates without looking.
2. Give a complete timed talk with slide transitions; mark elapsed times at slides 5, 8 and 11.
3. Review propensity, residual correction, MCSE and why reduced DR can remain unbiased; explain each aloud without memorizing a paragraph.
4. Repeat with a timer, targeting 11:40; use your own words and point to the figure axes before interpreting them.
5. Spend three minutes answering a random selection of the questions above aloud.
6. Before presenting: review the deck, confirm presenter names and references, check sharing and offline PDF, test display and audio, confirm assigned time/order, keep this guide nearby, and use a timer.

If behind, omit the beta variance on slide 3, exhaustive term lists on slide 5, the cross-size comparison on slide 9, and the detailed validation list on slide 10. Preserve the question, synthetic data, target policies and truths, both estimators, actual RMSE/bias results, and limitations. Stop at 12 minutes even if details remain.

## Quick reference

- **Question:** How accurately do IPW and DR estimate fixed policy values from simulated randomized intervention data?
- **Truth:** never 16; always 19; available 19.5 activity minutes.
- **Estimators:** ordinary IPW; DR-full (correct conditional mean); DR-reduced (omitted interactions).
- **Design:** independent train and evaluation batches each n=500, 1,000, 2,000; 1,000 pairs per n; 0.5 known logging; 27,000 estimates.
- **Observed:** IPW/DR RMSE 1.99–2.22; reduced/full DR RMSE 1.011–1.027; largest |bias|/MCSE 2.27. No uncertainty intervals for RMSE differences.
- **Limit:** synthetic, one-step, known propensities; no evidence of patient benefit.
- **Implication:** outcome-assisted evaluation can be useful for randomized logs, but needs realistic validation.
- **Definitions:** bias = mean error; SD = spread; RMSE = root mean squared error; MCSE = uncertainty of simulation's bias estimate; propensity = action probability.
- **Timing:** title 0:15; content slides 1–10 end at 1:10, 2:25, 3:25, 5:05, 6:15, 7:35, 8:45, 9:45, 10:25, 11:30; thank-you ends 11:40; Q&A +3:00.
