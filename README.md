# AdaptiveHealth

BIOSTAT 830 final project, Fall 2026. Offline policy-value estimation (RQ2 only) in a
synthetic, one-step mobile-health simulation: how accurately do inverse-probability
weighting (IPW) and doubly robust (DR) estimators recover the known value of three fixed
activity-reminder policies? No policy is learned or optimized.

## Status

- Balanced-logging core (Level 1) complete and technically validated:
  run `core-design-v1-20261202`, frozen copies in `artifacts/core-design-v1-20261202/`.
- Optional Level 2 diagnostics and Level 3 unequal-logging results: not run, out of scope.
- Presentation materials: `presentation/`. The final report is written by the student and
  is not part of this repository.

## Design (frozen `design_v1`; full contract in `planning/SPEC.md`)

| Item | Definition |
|---|---|
| Context | C1 ~ Uniform(0, 60) recent activity; C2 ~ Bernoulli(0.5) availability; C3 ~ Bernoulli(0.5) evening |
| Action | A ∈ {0, 1}, reminder; logged with known P(A=1 given C) = 0.5 |
| Mean reward | μ = 10 + 0.1·C1 + 4·C2 + 2·C3 + A·(−2 + 8·C2 + 2·C3) |
| Reward | R = 60·Beta(20μ/60, 20(1−μ/60)); E[R]=μ, Var(R)=μ(60−μ)/21 |
| Policies and exact values | `never` 16, `always` 19, `available` (π=C2) 19.5 minutes |
| `ipw` | mean[1{A=π(C)}·R / e(A given C)] |
| `dr_full`, `dr_reduced` | mean[m̂(C,π(C)) + 1{A=π(C)}/e(A given C)·(R − m̂(C,A))] |
| Outcome models (OLS) | full: 1, C1, C2, C3, A, A·C2, A·C3; reduced: omits both interactions |
| Data roles | m̂ fitted on a training batch; all nine estimates on one independent evaluation batch |
| Grid | n_train = n_eval ∈ {500, 1000, 2000}, B = 1000 each |
| Seeds | base 8302026; `SeedSequence`/PCG64 keys in SPEC §18.2 |

Exact truths average the four (C2, C3) cells with E[C1] = 30; they are never simulated.

## Setup

Target: CPython 3.11.9. From the repository root:

```bash
python3.11 -m venv .venv      # or: uv venv --python 3.11.9 --seed .venv
.venv/bin/python -m pip install -r requirements.lock
.venv/bin/python -m pytest -q
```

On the development host, `python3.11` is a uv-managed build whose `venv` fails at
`ensurepip`; the `uv venv` form is the one verified there. The presentation is rebuilt with
`presentation/render.sh PNG_DIR`, which needs `presentation/requirements.txt` in a separate
environment and Microsoft PowerPoint reachable from WSL.

## Reproduce

Run from a clean committed tree. Output directories must not already exist; use new names.

```bash
export PYTHONPATH=src OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
# one-replication smoke (labelled smoke_only)
.venv/bin/python -m adaptivehealth.run --config config/design_v1.json --output-dir results/my-smoke --seed 8302026 --smoke
# execute the checks behind the mandatory TEST IDs (installs a temporary clean environment)
.venv/bin/python tools/core_evidence.py --out results/my-evidence.json
# full core: 3000 replications (about 40 s on the development machine)
.venv/bin/python -m adaptivehealth.core_run --output-dir results/my-core --evidence results/my-evidence.json
# independent recomputation (no project imports); add --replay OTHER_RUN to compare two runs
.venv/bin/python tools/independent_check.py results/my-core --out results/my-independent-check.json
# table and two figures from the verified run
.venv/bin/python -m adaptivehealth.figures results/my-core --out results/my-core-figures
```

`core_run` exits 0 only for a `complete_core` run; evidence must name the current commit.

To compare a rerun with the frozen results (experiment ID aside, tables should be identical
in the same software and BLAS environment), compare `summaries.csv` with
`artifacts/core-design-v1-20261202/summaries.csv`.

## Outputs

| Path in a run directory | Content (core row count) |
|---|---|
| `config_resolved.json`, `run_manifest.json` | design, seed lineage, environment, git revision, file hashes |
| `truths.csv` | 3 analytic values |
| `estimates.csv` | 27,000 replication-level estimates and errors |
| `summaries.csv` | 27 cells: bias, empirical variance and SD, RMSE (primary), MCSE of bias |
| `diagnostics/fit_diagnostics.csv` | 6,000 OLS fits: rank, condition number, out-of-range predictions |
| `diagnostics/validation.json` | TEST ID results, screens, flags |

`results/` is git-ignored. Small frozen copies, figures and hashes of the two large tables
are under `artifacts/`.

## Validation of the frozen run

- 3000/3000 replications, 27,000 estimates, 27 summaries, 6,000 fits; no failures.
- Seeded N = 100,000 context, assignment and reward screens and the final bias (6 MCSE) and
  IPW SD-scaling screens: no flags.
- Independent recomputation of all estimates: maximum relative difference 6.1e-15.
- Clean-clone, fresh-environment rerun: primary tables identical apart from the run ID.
- Environment: Linux (WSL) x86_64, CPython 3.11.9, NumPy 2.1.3, pandas 2.2.3,
  Matplotlib 3.9.2, pytest 8.3.4, scipy-openblas 0.3.27.

Identical output across other hardware or BLAS builds is not promised.

## Scope limits

- Synthetic independent one-step decisions. Not patient trajectories, not clinical evidence,
  no long-term or real-world efficacy claim.
- Propensities are known and balanced. Estimated or wrong propensities, confounding and
  unequal logging were not studied.
- n changes training and evaluation size together, so their effects cannot be separated.
- No uncertainty interval for RMSE or RMSE differences; no policy ranking or contrasts.
- No claim that DR is always better than IPW.
- The original proposal's learned-policy question (RQ1) was deprioritized following
  instructor feedback and is not implemented. The project name is historical.

## Defects, reruns and history

A failed replication stops a run, which is saved as `failed`; nothing is dropped or
reseeded. A fix needs a new commit, new evidence and a new run directory. One earlier test
source file (T15/T16) was lost and reconstructed; see `evidence/T15-T16-source-recovery.md`.
Development history is in `TASK_STATUS.md` and `evidence/`.

## AI assistance and authorship

AI tools contributed to planning, code, tests, verification and slide drafting; see
`AI_USE_LOG.md`. The student is responsible for the content and writes the final report.

## Planning documents

[Project description](planning/PROJECT_DESCRIPTION.md) ·
[Interview decisions](planning/INTERVIEW_DECISIONS.md) ·
[Specification](planning/SPEC.md) · [Plan](planning/PLAN.md) ·
[Prompts](planning/CLAUDE_PROMPTS.md) · [Course instructions](planning/ASSIGNMENT_INSTRUCTIONS.md)
