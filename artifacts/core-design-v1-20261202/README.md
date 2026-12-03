# Frozen core results: core-design-v1-20261202

Balanced Level 1, `design_v1`, base seed 8302026, produced at git revision
`31876a0c25ca99f5481843fa5b83e8cff6a987d8` (clean tree). Run status `complete_core`.
These are synthetic-simulation results, not clinical evidence.

| File | Content |
|---|---|
| `summaries.csv`, `truths.csv`, `config_resolved.json`, `run_manifest.json`, `validation.json` | verbatim copies from the run directory |
| `evidence-core-v1.json` | commands and exit codes for the supplied mandatory TEST IDs |
| `independent-check-v1.json` | independent recomputation of all 27,000 estimates and clean-clone replay |
| `figures/`, `summary_table.md`, `figure_data.json` | generated from the verified run by `adaptivehealth.figures` |
| `LARGE_FILES.sha256` | hashes of `estimates.csv` and `diagnostics/fit_diagnostics.csv`, which stay out of Git |

The full run directory is `results/core-design-v1-20261202/` (git-ignored, kept in local
filesystem backups). `run_manifest.json` lists hashes relative to that directory.
`validation.json` records TEST-034/037/038/039/049 as deferred because they are post-core
deliverable checks; see `evidence/post-core-checks.md` for what was done afterwards.
