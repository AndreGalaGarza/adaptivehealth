# T12 ordinary IPW — technical evidence and student review

Source: `planning/CLAUDE_PROMPTS.md`, heading `Claude Code Task T12 — Ordinary Horvitz–Thompson IPW`; PLAN §6 T12; SPEC §10, §§16–19, REQ-009/011/012 and TEST-016/017/020/021. Starting HEAD `fb709f5e66a9eed992841d345b5d3cb472ed130c`; T04, T06, T08 and T11 were PASS/APPROVED/PUSHED. Prior T12 invocation was interrupted without changed task files and reconciled, not passed. Codex implemented and technically reviewed T12; zero Claude inference for this implementation. Student statistical review remains pending; AI-assisted code requires student verification and course citation.

Changed files: `src/adaptivehealth/estimators.py` adds `estimate_ipw(eval: Any, target_actions: np.ndarray) -> float`; `tests/test_ols_estimators.py` adds hand, no-match, range and invalid-input tests; this file records evidence. The SPEC interface is `estimate_ipw(eval: EvaluationBatch, target_actions: Int[n]) -> float`. The implementation validates an EvaluationBatch and its aligned inputs, known propensities and binary target vector before division, computes `(A == target)*R/e_logged`, then takes the mean across all n rows; finite values are never clipped. No policy fitting, propensity estimation, normalization, or resampling.

TEST-016/017: a valid unequal evaluation fixture repeats the following four rows 125 times (n=500):

| C2 | logged A | target A | reward | e1 | e_logged | weight | contribution |
|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 10 | .2 | .8 | 1.25 | 12.5 |
| 0 | 1 | 1 | 20 | .2 | .2 | 5 | 100 |
| 1 | 0 | 1 | 30 | .8 | .2 | 0 | 0 |
| 1 | 1 | 0 | 40 | .8 | .8 | 0 | 0 |

Ordinary estimate is (12.5+100)/4 = 28.125. The distinct Hájek value would be 112.5/6.25 = 18, which is not used. The logged action-0 example uses 1-e1=.8, not e1=.2. When every row matches, the estimate is 78.125; target `1-A` gives exactly 0. Balanced all-match fixture returns twice the sample mean, verifying weight 2. Unequal all-match fixture covers 1.25 and 5. TEST-020 rejects zero, negative, >1, NaN and incorrect logged propensities, invalid/misaligned target actions, NaN rewards, and training batches before an estimate is returned. TEST-021: valid reward 59 and matching the two low-propensity cells gives (0+295+295+0)/4 = 147.5, preserved. A negative IPW estimate is impossible for the validated strictly positive reward and nonnegative weight contract; negative DR estimates belong to T13. T11's OLS out-of-range test remains in regression.

Commands, exit codes and output:
- `.venv/bin/python -m pytest -q tests/test_ols_estimators.py tests/test_independence.py tests/test_policies_logging.py`: exit 0, 396 passed in 0.99s.
- `.venv/bin/python -m pytest -q`: exit 0, 1146 passed in 3.09s.
- `git diff --check`: exit 0.

No numerical warnings or unresolved T12 technical failures observed. Student must independently check the four-row arithmetic, action-0 propensity and function signature, and review nonnormalization and no-clipping tests before approval. Later DR-specific negative estimates and score assertions are deferred to T13/T14; no later task is claimed complete. Existing README.md, TASK_STATUS.md and requirements.lock changes are excluded from T12.
