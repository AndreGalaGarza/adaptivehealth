# T11 counterfactual predictions — technical evidence

Source: `planning/CLAUDE_PROMPTS.md`, heading `Claude Code Task T11 — Counterfactual predictions and nonleakage controls`; PLAN §6 T11; SPEC REQ-006, REQ-007, REQ-012 and TEST-012/013/014/021. Starting HEAD: f3597adc109b86740f6f009f67fd75d83ff704af. Managed status reported T04 and T10 execution PASS, review APPROVED, publication PUSHED; G1 and G3 approved. Implementation and technical review: Codex (authorized technical reviewer). This is AI-assisted code; student must verify and cite the AI technology as required by the course. No student statistical review is claimed.

Changes: `src/adaptivehealth/estimators.py` builds the two designs independently, indexes observed and three policy actions, checks fit/evaluation identity and deterministic stream lineage, and counts raw predictions outside [0,60]. `tests/test_ols_estimators.py` provides hand-valued counterfactual and out-of-range fixtures. `tests/test_independence.py` tests reward perturbation and invalid lineage. No inference refitting, evaluation reward use, clipping, or change to RNG or design is introduced.

- TEST-012 / REQ-006: mixed contexts (0,0,0), (12.5,1,0), (60,0,1), (30.25,1,1), (7,1,1), action columns 0 then 1. Full coefficients [10,.1,4,2,-2,8,2] yield [[10,8],[15.25,21.25],[18,18],[19.025,27.025],[16.7,24.7]]. Reduced [12,.1,4,2,3] yield [[12,15],[17.25,20.25],[20,23],[21.025,24.025],[18.7,21.7]]. Observed actions [1,1,0,1,0], policy actions never [0,0,0,0,0], always [1,1,1,1,1], available [0,1,0,1,1]. The available design's A*C3 equals C2*C3 for every row. Existing design tests check action-specific interaction reconstruction.
- TEST-013 / REQ-007: fit rejects eval; prediction rejects train, different replication, absent fit streams and mismatched base seed. Train/eval split IDs and spawn keys differ. Prediction compares experiment, design, scenario, replication, size, role, split and full seed descriptors.
- TEST-014 / REQ-007: for both models, fixed simulated train and eval b=1; replacing eval R by 60-R leaves coefficients, both action predictions, observed predictions and all three policy predictions exactly equal. The separate test fits the same train twice. Estimator score response is deferred to T12/T13 and the later audit T14, because score implementations do not yet exist.
- TEST-021 / REQ-012: each model with intercept -10 and action coefficient 90 produces [-10,80] for every one of 500 rows, count 1000; raw values are unchanged. Estimator value-range fixtures are deferred to T12/T13.

Commands and observed exit codes:
- `.venv/bin/python -m pytest -q tests/test_ols_estimators.py tests/test_independence.py`: 289 passed, exit 0.
- `.venv/bin/python -m pytest -q`: 1135 passed, exit 0.
- `git diff --check`: exit 0.

Student review packet: independently check the five hand rows, action substitution and available interaction, then inspect the reward perturbation test and the predictor's lineage checks. Mandatory statistical review of TEST-012/014 is pending; technical review does not replace student review. No known failing test; full estimator score assertions are deferred as above. Pre-existing README.md, TASK_STATUS.md and requirements.lock changes are unrelated and excluded from the T11 scope.
