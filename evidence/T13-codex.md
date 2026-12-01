# T13 DR implementation — technical evidence and student approval

Student calculation received in conversation: `8 + (10 - 8) / 0.8 = 10.5`. Student approval received: “I, Andre Gala-Garza, have manually verified and explicitly approve T13.” This is the student's T13 attestation; it does not approve G2. Later T14 tests added assertions, so the earlier test-file hash below identifies the T13 test state, not the current T14 state.

Student review: Andre Gala-Garza stated in conversation that he manually verified and explicitly approved T13. He independently supplied `8 + (10 - 8) / 0.8 = 10.5` for the matching action-zero DR score. This is the student's attestation, not a G2 approval.

Source: PLAN §6 T13; SPEC §§11, 16–19; `planning/CLAUDE_PROMPTS.md` T13. Working tree based on `08317901140c6ff8dee25d1aaff02541f9ac8d29`. Implementation by Codex; no Claude Code invocation. The student's T12 approval was received in conversation; see T12 evidence. Student Andre Gala-Garza calculated `8 + (10 - 8) / 0.8 = 10.5` in conversation and subsequently stated: “I, Andre Gala-Garza, have manually verified and explicitly approve T13.” No G2 approval is claimed.

`estimate_dr` requires a valid evaluation batch, fitted full/reduced OLS model, binary target vector and finite `(n,2)` predictions. It verifies model/evaluation lineage through `predict_counterfactual`, and rejects predictions differing from those recomputed from that model and evaluation rows. The direct term indexes the target action, and the residual indexes the logged action; scores are averaged across all evaluation rows. It adds no oracle, propensity estimation, normalization or clipping. Recomputing predictions for validation costs extra computation; integration should retain this check unless a provenance-bearing prediction interface replaces it.

TEST-018: on unequal logging with four repeated rows, target `[0,1,1,0]`, A `[0,1,0,1]`, R `[10,20,30,40]`, e `[.8,.2,.2,.8]`, model coefficients producing `(m0,m1)` of `(8,12),(8,12),(20,24),(20,24)`, the DR scores are `[10.5,52,24,20]`; their mean is `26.625` for both full and reduced models. TEST-021 retains `-100` on all mismatches. TEST-019 fits both models on independently simulated train data and audits all three policy scores on the matching evaluation set; reward perturbation response, wrong replication, invalid model and mismatched/nonfinite/truncated predictions are tested. Existing tests reject invalid propensities, policies and model types. Full TEST-015 registry/output checks remain dependent on later experiment output; no rows are yet emitted.

Commands:
- `.venv/bin/python -m pytest -q tests/test_ols_estimators.py tests/test_independence.py tests/test_scope_exclusions.py` — exit 0, 306 passed.
- `.venv/bin/python -m pytest -q > /tmp/adaptivehealth-t13-pytest.log` — exit 0, 1150 passed in 2.55s. Log SHA256 `54b5ea322b47964dd50eb728967b8834e3f7ea3c15440606bc883b70c3edf6c8` (temporary log, not a durable artifact).
- `git diff --check` — exit 0.

Tested SHA256: `src/adaptivehealth/estimators.py` `6278c08b187162d0148d049957fbdfbab98eb0f926d7d3b0c35e8d812fe8154b`; `tests/test_ols_estimators.py` `12d851a3079700ea7700beea4cb40ed232d578141ec4f6ef9e3ecb3edfb6a803`. T14 must independently audit the formulas, exclusions, malformed inputs and provenance; TEST-035 validation artifact and human TEST-038/049 are later work. No scientific design, RNG, or dependencies were changed. The student calculation and T13 approval are recorded above. Subsequent T14 test additions are recorded separately.
