# G2 preparation — incomplete, awaiting student and DR implementation

Update: T12 student approval has since been received, and T13 has been implemented and tested; see `evidence/T12-codex.md` and `evidence/T13-codex.md`. T13 student calculation and review, T14, and G2 remain pending. The original preliminary observations below record the earlier state and must not be read as current status.

Prepared 2026-12-01 against source commit `08317901140c6ff8dee25d1aaff02541f9ac8d29`. This is a preliminary worksheet, not a T14 or G2 pass. The ledger's latest snapshot predates the committed T12 implementation. `evidence/T12-codex.md` records the implementation and explicitly says the mandatory student arithmetic and signature review is pending. T13's source prompt requires prerequisite student approvals; T13 and hence T14/G2 are blocked until that review is recorded. The user has requested that mandatory human attestations be preserved. G1 and G3 approvals are recorded in the ledger; T11 execution review is recorded there as approved.

## Independent arithmetic for review

For each row use known observed-action propensity e, predictions m0 and m1, logged action A, and reward R. The two target vectors below are illustrative row-level fixtures, not claims about a particular registered policy. Values are hand calculations, not results from a DR implementation. Four rows may be repeated equally often to form a valid 500-row fixture.

| row | C2 | A | R | e(A\|C) | m0 | m1 | target 1 | target 2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 0 | 10 | 0.8 | 8 | 12 | 0 | 1 |
| 2 | 0 | 1 | 20 | 0.2 | 15 | 14 | 1 | 0 |
| 3 | 1 | 0 | 30 | 0.2 | 20 | 25 | 1 | 0 |
| 4 | 1 | 1 | 40 | 0.8 | 30 | 35 | 0 | 1 |

- Target 1: IPW scores `[12.5, 100, 0, 0]`, mean `28.125`. DR scores `[8 + 1.25*(10-8), 14 + 5*(20-14), 25, 30] = [10.5, 44, 25, 30]`, mean `27.375`.
- Target 2: IPW scores `[0, 0, 150, 50]`, mean `50`. DR scores `[12, 15, 20 + 5*(30-20), 35 + 1.25*(40-35)] = [12, 15, 70, 41.25]`, mean `37.0625`.
- Both use all four rows as denominator. In row 1 the action-zero propensity is `1 - 0.2 = 0.8`; in row 3 it is `1 - 0.8 = 0.2`. Mismatches retain the DR target prediction but have zero residual contribution. These DR calculations remain untested against code until T13.

Conditional on an independently trained fixed nuisance function, correct known positive propensities and conditional randomization make the expected residual correction equal the target-action mean minus its nuisance prediction. This does not establish a universal variance advantage over IPW.

## Current verification and gaps

`.venv/bin/python -m pytest -q` exited 0: **1146 passed in 3.9s** on the commit above (only unrelated README, ledger and untracked lockfile were present before this preparation). Tests reported full/reduced noiseless ranks 7/7 and 5/5, maximum prediction errors 5.400e-13 and 1.776e-14. Existing tests cover design, fitting, lineage, prediction perturbation, IPW arithmetic and invalid inputs; passing the suite does not cover the missing DR scorer.

Source inspection: `fit_ols` requires a training batch and fits train rewards; `predict_counterfactual` validates train/eval replication and seed lineage, rebuilds both action designs and does not read evaluation rewards; `estimate_ipw` validates known propensities and averages unnormalized row scores. These observations are preliminary, not the required completed adversarial audit.

- TEST-014 estimator response to evaluation reward changes: DR portion NOT RUN; IPW/DR combined exact-score response requires T14.
- TEST-015 three-estimator registry/exclusions and TEST-018/019 DR scoring and both fitted paths: NOT COMPLETE; no `estimate_dr` exists.
- TEST-010–013, 016–017, 020–022 have relevant existing tests; a formal per-ID G2 mapping and complete audit remain required. TEST-021 DR negative/out-of-range case is NOT RUN.
- TEST-035 validation output is a later experiment artifact; NOT RUN. TEST-045 existing static checks ran within the suite; full G2 surface audit remains pending. TEST-038/049 require later student evidence and are not automated passes.
- Student must review and sign T12 arithmetic/signature; after T13, reproduce a DR score, and independently verify two IPW/DR calculations for G2. Gate approval remains pending. T15 and later gated execution must not advance before G2.
