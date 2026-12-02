# AdaptiveHealth

BIOSTAT 830 Final Project — Fall 2026

## Project Status

- Planning: Complete
- Implementation: T01 implemented; acceptance pending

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
- TEST-047 CLI-dependent portion deferred until CLI implementation.

## Current scope

Only package metadata, the environment lock, and T01 smoke and scope tests exist.
No simulation, estimator, or CLI code has been implemented yet.
