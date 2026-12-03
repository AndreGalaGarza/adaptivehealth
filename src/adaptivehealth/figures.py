"""Core summary table and the two Level 1 figures from a verified run (T24; SPEC §21).

``python -m adaptivehealth.figures RUN_DIR --out OUT_DIR``. The saved run is re-verified
(hashes, schema, ``complete_core``) before anything is drawn; every plotted number is a
``summaries.csv`` value. A finalized run directory is never modified, and no logging
comparison figure exists because the core run has only balanced logging.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any, Mapping, Sequence

import matplotlib

matplotlib.use("Agg")

from matplotlib.figure import Figure  # noqa: E402

from adaptivehealth.config import ESTIMATOR_IDS  # noqa: E402
from adaptivehealth.outputs import read_run_outputs  # noqa: E402
from adaptivehealth.policies import POLICY_IDS  # noqa: E402
from adaptivehealth.simulation import OutputCollisionError, SchemaError  # noqa: E402

SIZES: tuple[int, ...] = (500, 1000, 2000)
ESTIMATOR_LABELS = {"ipw": "IPW", "dr_full": "DR, full OLS", "dr_reduced": "DR, reduced OLS"}
POLICY_LABELS = {"never": "Never send (true value 16)", "always": "Always send (true value 19)",
                 "available": "Send if available (true value 19.5)"}
STYLE = {
    "ipw": {"color": "#257de0", "marker": "o", "linestyle": "-", "markersize": 8},
    "dr_full": {"color": "#f47230", "marker": "s", "linestyle": "-", "markersize": 9},
    "dr_reduced": {"color": "#00b894", "marker": "D", "linestyle": "--", "markersize": 5.5},
}
INK, MUTED, GRID = "#191919", "#666666", "#e4e4e4"
TABLE_COLUMNS = ("n_eval", "policy", "estimator", "true_value", "bias", "mcse_bias", "empirical_sd", "rmse")


def _cells(summaries: Sequence[Mapping[str, Any]]) -> dict[tuple[str, str, int], Mapping[str, Any]]:
    cells = {(s["policy"], s["estimator"], int(s["n_eval"])): s for s in summaries}
    expected = {(p, e, n) for p in POLICY_IDS for e in ESTIMATOR_IDS for n in SIZES}
    if len(summaries) != len(expected) or set(cells) != expected or {s["logging_scenario"] for s in summaries} != {"balanced"}:
        raise SchemaError("figures: need exactly the 27 balanced core summary cells")
    return cells


def _canvas(title: str, ylabel: str, footnote: str) -> tuple[Figure, list[Any]]:
    figure = Figure(figsize=(12.0, 4.85), dpi=200)
    axes = list(figure.subplots(1, len(POLICY_IDS), sharey=True))
    for axis, policy in zip(axes, POLICY_IDS):
        axis.set_title(POLICY_LABELS[policy], fontsize=15, color=INK)
        axis.set_xlabel("n (training = evaluation)", fontsize=14, color=INK)
        axis.grid(axis="y", color=GRID, linewidth=0.8)
        axis.set_axisbelow(True)
        axis.tick_params(labelsize=13, colors=MUTED, length=0)
        for side in ("top", "right", "left"):
            axis.spines[side].set_visible(False)
        axis.spines["bottom"].set_color(MUTED)
    axes[0].set_ylabel(ylabel, fontsize=14, color=INK)
    figure.suptitle(title, fontsize=16, color=INK, x=0.012, ha="left")
    figure.text(0.012, 0.018, footnote, fontsize=11, color=MUTED, ha="left")
    figure.subplots_adjust(left=0.08, right=0.99, top=0.79, bottom=0.23, wspace=0.08)
    return figure, axes


def _legend(figure: Figure, axes: list[Any]) -> None:
    handles, labels = axes[0].get_legend_handles_labels()
    figure.legend(handles, labels, loc="upper right", ncol=3, frameon=False, fontsize=13,
                  bbox_to_anchor=(0.995, 1.005))


def rmse_figure(summaries: Sequence[Mapping[str, Any]]) -> Figure:
    cells = _cells(summaries)
    figure, axes = _canvas(
        "RMSE of policy-value estimates", "RMSE (minutes)",
        "1000 replications per point; synthetic one-step data, balanced logging. n changes training and "
        "evaluation size together. The two DR series nearly coincide.")
    for axis, policy in zip(axes, POLICY_IDS):
        for estimator in ESTIMATOR_IDS:
            axis.plot(range(len(SIZES)), [cells[(policy, estimator, n)]["rmse"] for n in SIZES],
                      label=ESTIMATOR_LABELS[estimator], linewidth=2, markeredgecolor="white",
                      markeredgewidth=0.8, **STYLE[estimator])
        axis.set_xticks(range(len(SIZES)), [str(n) for n in SIZES])
        axis.set_xlim(-0.25, len(SIZES) - 0.75)
    axes[0].set_ylim(bottom=0)
    _legend(figure, axes)
    return figure


def bias_figure(summaries: Sequence[Mapping[str, Any]]) -> Figure:
    cells = _cells(summaries)
    figure, axes = _canvas(
        "Empirical bias with Monte Carlo standard error", "Bias (minutes)",
        "Bars are ±1 MCSE of the simulated bias (SD / √1000); they are not confidence intervals for a "
        "policy value or a participant.")
    offsets = {"ipw": -0.2, "dr_full": 0.0, "dr_reduced": 0.2}
    for axis, policy in zip(axes, POLICY_IDS):
        axis.axhline(0.0, color=INK, linewidth=1.0, label="_zero")
        for estimator in ESTIMATOR_IDS:
            style = {**STYLE[estimator], "linestyle": "none"}
            axis.errorbar([i + offsets[estimator] for i in range(len(SIZES))],
                          [cells[(policy, estimator, n)]["bias"] for n in SIZES],
                          yerr=[cells[(policy, estimator, n)]["mcse_bias"] for n in SIZES],
                          label=ESTIMATOR_LABELS[estimator], elinewidth=2, capsize=3, **style)
        axis.set_xticks(range(len(SIZES)), [str(n) for n in SIZES])
        axis.set_xlim(-0.5, len(SIZES) - 0.5)
    limit = 1.15 * max(abs(s["bias"]) + s["mcse_bias"] for s in summaries)
    axes[0].set_ylim(-limit, limit)
    _legend(figure, axes)
    return figure


def ordered_rows(summaries: Sequence[Mapping[str, Any]]) -> list[Mapping[str, Any]]:
    cells = _cells(summaries)
    return [cells[(p, e, n)] for n in SIZES for p in POLICY_IDS for e in ESTIMATOR_IDS]


def markdown_table(experiment_id: str, summaries: Sequence[Mapping[str, Any]]) -> str:
    lines = [f"# Core summary table — {experiment_id}", "",
             "Balanced logging, B = 1000 replications per n. Units: minutes. Rounded to 4 decimals; "
             "`summaries.csv` holds full precision.", "",
             "| n | policy | estimator | true value | bias | MCSE(bias) | empirical SD | RMSE |",
             "|---|---|---|---|---|---|---|---|"]
    for s in ordered_rows(summaries):
        lines.append(f"| {s['n_eval']} | {s['policy']} | {s['estimator']} | {s['true_value']:g} | "
                     f"{s['bias']:+.4f} | {s['mcse_bias']:.4f} | {s['empirical_sd']:.4f} | {s['rmse']:.4f} |")
    return "\n".join(lines) + "\n"


def build(run_dir: Path, out_dir: Path) -> list[Path]:
    run, out = Path(run_dir), Path(out_dir)
    if os.path.lexists(out):
        raise OutputCollisionError(f"{out} already exists; figures are never overwritten")
    loaded = read_run_outputs(run, expected_experiment_id=run.name)
    if loaded["manifest"]["run_status"] != "complete_core":
        raise SchemaError(f"figures: run status {loaded['manifest']['run_status']!r} is not complete_core")
    frame = loaded["summaries"]
    summaries = frame.to_dict("records") if hasattr(frame, "to_dict") else [dict(s) for s in frame]
    experiment_id = loaded["manifest"]["experiment_id"]
    (out / "figures").mkdir(parents=True)
    written = []
    for name, maker in (("rmse_by_n.png", rmse_figure), ("bias_with_mcse.png", bias_figure)):
        path = out / "figures" / name
        maker(summaries).savefig(path, metadata={"Software": None})
        written.append(path)
    table = out / "summary_table.md"
    table.write_text(markdown_table(experiment_id, summaries), encoding="utf-8")
    data = out / "figure_data.json"
    data.write_text(json.dumps({
        "experiment_id": experiment_id,
        "summaries_sha256": loaded["manifest"]["files"]["summaries.csv"]["sha256"],
        "points": [{k: s[k] for k in TABLE_COLUMNS} for s in ordered_rows(summaries)],
    }, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return [*written, table, data]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m adaptivehealth.figures", description=__doc__.splitlines()[0])
    parser.add_argument("run_dir")
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    for path in build(Path(args.run_dir), Path(args.out)):
        print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
