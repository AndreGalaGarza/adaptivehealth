# Post-core checks — December 2, 2026

Technical checks by Claude Code (AI). No human review, signature or approval is claimed.
The frozen run's `validation.json` correctly lists these IDs as deferred and is unchanged.

| ID | What was done | Outcome |
|---|---|---|
| TEST-034 | `tests/test_figures.py` (synthetic fixture: series mapping, units, zero line, ±MCSE, 27-cell table, no logging comparison); both PNGs from the verified run inspected visually | passed (technical) |
| TEST-037 | README commands run in a fresh clone at `428e648`: `pip install -r requirements.lock`; `pytest -q` → 1495 passed; smoke; evidence (32 entries, none failed); `core_run` → `complete_core`; independent check → pass; figures; reproduced summaries equal the frozen ones. `python3.11 -m venv` failed on this host (ensurepip), so that clone used an existing interpreter's `venv`; `uv venv --python 3.11.9 --seed` plus install and `pip check` was verified separately | passed with the noted setup deviation |
| TEST-038 | `AI_USE_LOG.md` and slide disclosure prepared; no report prose written | **pending student** checklist and signature |
| TEST-039 | Limitations present in README, slide 10, figure footnotes, report checklist; deck scan rejects "adaptive policy", "learns a", "95% CI" | technical part passed; student claim review pending |
| TEST-049 | Course requirements read from `planning/ASSIGNMENT_INSTRUCTIONS.md`; class homepage not accessed | **pending student** |

Presentation checks (`presentation/render.sh`): 10 body slides; 2 tables and 3 figures;
39 table values equal `summaries.csv`; embedded plots byte-equal the verified PNGs; 12-page
PDF rendered by Microsoft PowerPoint; automated overflow/out-of-bounds report: 0 issues;
rendered slides inspected visually.

## Deviations from PLAN/SPEC layout

- Figures and the table live in `artifacts/<run>/` instead of `results/<run>/figures/`,
  because the run verifier rejects files not listed in the finalized run manifest.
- Figure code is in `src/adaptivehealth/figures.py` rather than `outputs.py`.
- Figure font sizes were increased after the first export; `figure_data.json` and the table
  were byte-identical, so plotted data did not change.
- The frozen run was produced at revision `31876a0`; later commits add the independent
  check, figures, documents and slides and change no simulation or estimator code.
