# T14 independent audit and G2 review packet — 2026-12-01

## Student answers and assistance — 2026-12-01

The student supplied the following final corrected answers: Example 1 IPW `[12.5, 100, 0, 0]`, mean `28.125`, DR `[10.5, 52, 24, 20]`, mean `26.625`; Example 2 IPW `[0, 0, 150, 50]`, mean `50`, DR `[12, 8, 70, 44]`, mean `33.5`. They match the fixture below. The student stated that both exercises were completed with ChatGPT tutoring and corrective feedback, and that ChatGPT checked the corrected answers. Do not represent those exercises as unaided or infer a signature, independent human verification, or G2 approval from the answers alone.

The student approved the sequencing amendment in `evidence/G2-sequencing-proposal.md`, subject to preserving all scientific acceptance criteria and explicitly tracking unexecuted checks as deferred. The TEST-015 output-row and TEST-022 run-context-log portions remain deferred; TEST-035 and future TEST-045 surfaces remain later requirements. The amendment is not G2 approval.

T13 approval: Andre Gala-Garza explicitly approved T13 in conversation after providing `8 + (10 - 8) / 0.8 = 10.5`. G1/G3 and T11 approvals are recorded in the task ledger; T12 approval is recorded in `evidence/T12-codex.md`. Codex performed this technical audit. G2 student calculation and approval are **pending**. This is not a G2 pass or a complete simulation.

## Two independently worked examples

Repeat four valid unequal-logging rows equally often: C2 `[0,0,1,1]`, logged A `[0,1,0,1]`, rewards `[10,20,30,40]`, observed-action propensities `[.8,.2,.2,.8]`. A fitted-model fixture produces m0 `[8,8,20,20]` and m1 `[12,12,24,24]`; both full and reduced model paths are checked. These are test fixtures, not scientific estimates.

| target actions | IPW row contributions | IPW mean | DR row scores | DR mean |
|---|---|---:|---|---:|
| `[0,1,1,0]` | `[12.5,100,0,0]` | 28.125 | `[10.5,52,24,20]` | 26.625 |
| `[1,0,0,1]` | `[0,0,150,50]` | 50 | `[12,8,70,44]` | 33.5 |

For example target 2 row 3 is action 0 with e=1−.8=.2: `20 + (30−20)/.2 = 70`; row 4 is `24 + (40−24)/.8 = 44`. Mismatches have zero residual weight while retaining the target prediction. Both estimators divide by all four rows. `test_t13_hand_scores_and_out_of_range` checks both examples against both model paths; the original T12 tests separately check the first IPW mean and nonnormalized result. These calculations require independent human verification and signature for G2.

## Audit of code paths

- `build_design` constructs full `[1,C1,C2,C3,A,A*C2,A*C3]` and reduced `[1,C1,C2,C3,A]`; interactions are rebuilt for each action. `fit_ols` requires training data and uses `lstsq(..., rcond=None)`, checks rank and condition, and has no fallback. `predict_counterfactual` verifies train/eval identity, replication and stream lineage and reads no evaluation reward.
- `estimate_ipw` divides matching observed reward by the validated known observed-action probability and takes the mean across all rows. `estimate_dr` uses the target prediction plus the matching residual using the logged-action prediction and the same propensity. Both reject malformed data; no range cap appears. The DR entry point recomputes model predictions to reject inconsistent input and verifies fit lineage.
- Policies are fixed deterministic `never`, `always`, `available`, use context only and reject unknown identifiers. Configuration freezes three estimator IDs and two OLS model types; static exclusion tests inspect the present module/export surface. No propensity fitting, direct method, oracle nuisance, cross-fitting, self-normalization or clipping was found in the inspected estimator path.
- Under conditional randomization and positive known logging propensities, with the trained nuisance function independent of evaluation rows, the conditional expectation of the correction is the true target-action mean minus the target-action nuisance prediction. This does not imply DR always has lower variance.

## Test mapping and limitations

Full suite: `.venv/bin/python -m pytest -q > evidence/T14-pytest.log` — **exit 0, 1150 passed in 3.85s**. Full output is in the linked log. `git diff --check` — exit 0. Source hashes: estimators `6278c08b187162d0148d049957fbdfbab98eb0f926d7d3b0c35e8d812fe8154b`; estimator tests `4a037506b65239f32825b1579568afb35dc021a4354fd55cdddcac1e467cbad9`; independence tests `f9e48952d7e602f25cf34fcfe217896df77c6cc99f6433c426b51a9ecdb37cd1`; log `beb9c4e48f37eed9f749c81b6a04f7a49e565e82f8e847cf4421ee2a2a23dec0`.

- TEST-010: `test_design_equals_hand_written_matrix`, feature order and interactions. TEST-011: noiseless full/reduced recovery, singular and conditioning fixtures. Logged max prediction errors 5.400e-13 and 1.776e-14; ranks 7/7 and 5/5. Deliberate high-condition fixtures warn, not fail.
- TEST-012: `test_t11_counterfactual_hand_values_and_policy_indexing`. TEST-013: train/eval role, seed and replication tests plus `test_t11_reward_perturbation_and_lineage`. TEST-014: that test checks unchanged coefficients/predictions; `test_t13_fitted_policies_and_rejections` verifies exact IPW and DR changes under eval-reward perturbation.
- TEST-015: frozen config registry and unknown model/policy rejection plus scope tests run. **Output-row exclusion remains deferred:** replication output does not exist yet; no row count can be checked. TEST-016/017: `test_t12_hand_unequal_and_hajek`, balanced, zero-match, unequal action-zero checks. TEST-018/019: the two T13 tests cover both hand scores and both fitted models across policies.
- TEST-020: batch, IPW, and DR invalid-propensity/target checks. TEST-021: raw OLS values `[-10,80]`, IPW `147.5`, DR `-100`. TEST-022: shape, finiteness, singularity and typed errors tested; run-context logging in a future replication-level failure log is **deferred**, since the run layer is absent.
- TEST-035's mandatory validation.json and experiment-wide stochastic-screen accounting are **not available**; later experiment work must implement and run them. TEST-045 present static surface checks ran, but future CLI/output surfaces do not exist. Human TEST-038/049 remain later student-owned evidence, not automated passes.

T14 technical audit and available fixtures were executed; the deferred portions above are not represented as passes. G2's required two signed independent calculations and approval remain outstanding, and output-dependent checks must be completed when their modules exist. No mathematical failure was observed in the implemented paths. T15–T22 and scientific estimator interpretations remain blocked until G2 approval; do not infer completion of TEST-035 or the full output contract from the passing suite.
