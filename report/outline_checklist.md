# Report evidence packet and outline checklist

Topics, equations, facts and source paths only. It contains no report prose: the report,
its interpretation and conclusions are to be written by the student.

## Course constraints (`planning/ASSIGNMENT_INSTRUCTIONS.md`)

- Due December 15, 11:59 p.m.; one PDF per group to Canvas; no extensions.
- At most 10 pages (figures, tables and references not counted); at most 5 figures and
  tables; 12 pt, double spaced.
- Sections: Introduction, Methods, Results, Discussion. List individual contributions.
- Grading: question and aims 10%; analytic approach 20%; use of data 20%; class concepts
  and methods 30%; public health or scientific implications 10%; writing quality 10%.

## Introduction — topics to cover

- [ ] Mobile-health reminder decisions; why evaluate a policy from randomized logs
- [ ] RQ2 only; RQ1 (policy learning) deprioritized after instructor feedback
      (`planning/FEEDBACK_INTEGRATION.md`, FB-004/005)
- [ ] Synthetic one-step setting and why known truth is useful

## Methods — topics and sources

- [ ] DGP and bounded reward: `planning/SPEC.md` §5; table in `README.md`
- [ ] Logging and propensities: SPEC §6
- [ ] Policies and estimands: SPEC §§7–8; exact truth derivation: SPEC §9
- [ ] IPW: SPEC §10; DR and the 7- and 5-column OLS designs: SPEC §11
- [ ] Train/evaluation separation: SPEC §12
- [ ] Grid, replications, seeds: SPEC §§13, 18.2
- [ ] Bias, variance, SD, RMSE, MCSE definitions: SPEC §14
- [ ] Validation thresholds: SPEC §18.4
- [ ] Software versions: `artifacts/core-design-v1-20261202/run_manifest.json`
- [ ] Connection to class concepts (your choice and explanation)

Equations:

- V(π) = E[μ(C, π(C))]
- IPW: (1/n) Σ 1{Aᵢ=π(Cᵢ)}/e(Aᵢ|Cᵢ) · Rᵢ
- DR: (1/n) Σ [m̂(Cᵢ,π(Cᵢ)) + 1{Aᵢ=π(Cᵢ)}/e(Aᵢ|Cᵢ) · (Rᵢ − m̂(Cᵢ,Aᵢ))]
- Bias = mean(E_b); RMSE = √mean(E_b²); MCSE(bias) = SD(E_b)/√B

## Results — facts and sources (`A` = `artifacts/core-design-v1-20261202`)

| Fact | Value | Source |
|---|---|---|
| Truths: never, always, available | 16, 19, 19.5 | `A/truths.csv` |
| Replications / estimates / cells / fits | 3000 / 27,000 / 27 / 6,000 | `A/run_manifest.json` |
| Failed or dropped replications | 0 | `A/run_manifest.json`, `A/validation.json` |
| RMSE range across cells (min) | 0.19 to 1.01 | `A/summaries.csv` |
| IPW RMSE ÷ DR RMSE | 1.99 to 2.22 | `A/summaries.csv` |
| RMSE(n=2000) ÷ RMSE(n=500) | 0.50 to 0.51 | `A/summaries.csv` |
| DR reduced RMSE above DR full | 1.1% to 2.7% | `A/summaries.csv` |
| Largest absolute bias ÷ MCSE (screen 6) | 2.27 | `A/summaries.csv` |
| Largest squared bias share of MSE | 0.5% | `A/summaries.csv` |
| Stochastic screen flags | none | `A/validation.json` |
| Independent recomputation, max relative difference | 6.1e-15 | `A/independent-check-v1.json` |

Candidate figures and tables (at most 5): `A/figures/rmse_by_n.png`,
`A/figures/bias_with_mcse.png`, `A/summary_table.md` (27 cells), policy/truth table,
DGP table.

## Discussion — questions for you to answer in your own words

- [ ] What do the observed RMSE patterns mean for evaluating interventions offline?
- [ ] Why might the misspecified reduced model have cost so little here?
- [ ] How does DR's extra training data affect the comparison?
- [ ] What would change with estimated, wrong or unbalanced propensities?
- [ ] What are the public health implications, and where do they stop?

Limitations to address (SPEC §§14, 22): synthetic independent one-step decisions; known
balanced propensities; joint scaling of training and evaluation n; no RMSE uncertainty
intervals; no policy contrasts or ranking; optional Level 2/3 not run; no clinical claim.

## Claims to avoid

Learned or adaptive policy; universal DR superiority; separate effect of training size;
real-patient or long-term efficacy; "95% confidence interval" for the MCSE bars.

## Final claim check before submission

- [ ] Every number matches the CSV files above
- [ ] References verified by you
- [ ] AI-use statement included (`AI_USE_LOG.md`)
- [ ] Individual contributions listed
- [ ] Page, figure and format limits met
