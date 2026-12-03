# AdaptiveHealth

BIOSTAT 830 Final Project — Fall 2026

## Project Status

- Planning: Complete
- Implementation: T15–T18 single-replication pipeline and integration checks implemented; G2/G4 decisions pending.

## Project Execution Pack

The planning directory contains the following documents:

- [Project Description](planning/PROJECT_DESCRIPTION.md)
- [Interview Decisions](planning/INTERVIEW_DECISIONS.md)
- [Technical Specification](planning/SPEC.md)
- [Implementation Plan](planning/PLAN.md)
- [Claude Code Prompts](planning/CLAUDE_PROMPTS.md)

The technical specification defines the authoritative technical
requirements, while the implementation plan and Claude Code prompts
guide incremental development.

## Setup

Target: CPython 3.11.9 (SPEC §18.3). Commands (run from the repository root):

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
.venv/bin/python -m pip install -e ".[dev]"   # optional: editable install
.venv/bin/python -m pytest -q
```

`requirements.lock` holds exact version pins for the full resolved environment.
The test suite imports the package from `src/` via `pythonpath` in `pyproject.toml`,
so pytest runs without an editable install.

Generated outputs (`results/`, bulk `*.parquet`/`*.npz`/`*.h5`) are git-ignored.

## Environment record

- Clean-environment verification: PASS, November 30, 2026.
- Platform: Linux x86_64 (WSL).
- CPython: 3.11.9; pip: 26.3.
- NumPy: 2.1.3; pandas: 2.2.3.
- Matplotlib: 3.9.2; pytest: 8.3.4.
- BLAS/LAPACK: scipy-openblas 0.3.27.
- All 16 dependency pins reproduced exactly.
- pip check: no broken requirements.
- Package import: successful, version 0.1.0.
- Independent pytest: 7 passed.
- Verification commands: uv venv --python 3.11.9 --seed
  in a temporary directory, followed by python -m pip install
  -r requirements.lock, python -m pip check, pip freeze
  comparison, numpy.show_config(), package import and
  python -m pytest -q.
- Full local evidence: .venv/T01-verification.log.
- At T01, the TEST-047 CLI-dependent portion was deferred; subsequent smoke evidence is recorded in `TASK_STATUS.md`.

## Current scope

The frozen DGP, policies, estimators, one-replication pipeline, persistence, and smoke CLI are implemented. The full replication grid and scientific results remain outstanding. The saved smoke is a pipeline check, not a validated study result.

To run one smoke replication from the repository root, choose a new output directory and run:

```bash
PYTHONPATH=src .venv/bin/python -m adaptivehealth.run --config config/design_v1.json --output-dir results/my-smoke --seed 8302026 --smoke
```

The output directory must not already exist. The smoke is labeled `smoke_only`; it cannot certify the full study.
