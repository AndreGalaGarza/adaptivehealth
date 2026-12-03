"""T23 independent reference recomputation and replay comparison of a saved core run.

Deliberately imports nothing from ``adaptivehealth``: data are regenerated from the SPEC
§18.2 seed keys and the SPEC §§5-11 formulas, OLS is solved through the normal equations,
and summaries use the ``statistics``/``math`` standard library.

``python tools/independent_check.py RUN_DIR [--replay OTHER_RUN_DIR] --out report.json``
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import statistics
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np

SEED, SIZES, B = 8302026, (500, 1000, 2000), 1000
POLICIES, ESTIMATORS = ("never", "always", "available"), ("ipw", "dr_full", "dr_reduced")
ESTIMATE_RTOL = 1e-9
SUMMARY_RTOL = 1e-9


def mean_reward(c1, c2, c3, a):
    return 10 + 0.1 * c1 + 4 * c2 + 2 * c3 + a * (-2 + 8 * c2 + 2 * c3)


def exact_truths() -> dict[str, Fraction]:
    """Enumerate the four binary cells; C1 enters affinely, so substitute E[C1] = 30."""
    action = {"never": lambda c2: 0, "always": lambda c2: 1, "available": lambda c2: c2}
    return {
        name: sum(Fraction(1, 4) * (10 + Fraction(1, 10) * 30 + 4 * c2 + 2 * c3 + rule(c2) * (-2 + 8 * c2 + 2 * c3))
                  for c2 in (0, 1) for c3 in (0, 1))
        for name, rule in action.items()
    }


def batch(n: int, b: int, role: int):
    def rng(stage):
        key = (100, 0, n, b, role, stage)
        return np.random.Generator(np.random.PCG64(np.random.SeedSequence(entropy=SEED, spawn_key=key)))

    g = rng(0)
    c1 = g.uniform(0.0, 60.0, size=n)
    c2 = (g.random(n) < 0.5).astype(float)
    c3 = (g.random(n) < 0.5).astype(float)
    a = (rng(1).random(n) < 0.5).astype(float)
    m = mean_reward(c1, c2, c3, a)
    r = 60.0 * rng(2).beta(20.0 * m / 60.0, 20.0 * (1.0 - m / 60.0))
    return c1, c2, c3, a, r


def design(c1, c2, c3, a, full: bool):
    columns = [np.ones_like(c1), c1, c2, c3, a]
    if full:
        columns += [a * c2, a * c3]
    return np.column_stack(columns)


def replicate(n: int, b: int) -> dict[tuple[str, str], float]:
    train, evaluation = batch(n, b, 0), batch(n, b, 1)
    coefficients = {}
    for name, full in (("dr_full", True), ("dr_reduced", False)):
        x = design(*train[:4], full)
        coefficients[name] = np.linalg.solve(x.T @ x, x.T @ train[4])
    c1, c2, c3, a, r = evaluation
    targets = {"never": np.zeros(n), "always": np.ones(n), "available": c2}
    out = {}
    for policy, target in targets.items():
        weight = (a == target) / 0.5
        out[(policy, "ipw")] = math.fsum(weight * r) / n
        for name, full in (("dr_full", True), ("dr_reduced", False)):
            beta = coefficients[name]
            score = design(c1, c2, c3, target, full) @ beta + weight * (r - design(c1, c2, c3, a, full) @ beta)
            out[(policy, name)] = math.fsum(score) / n
    return out


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def relative(got: float, want: float) -> float:
    return abs(got - want) / max(1.0, abs(want))


def check_run(run: Path) -> tuple[dict, list[str]]:
    problems: list[str] = []
    truths = exact_truths()
    if {k: float(v) for k, v in truths.items()} != {"never": 16.0, "always": 19.0, "available": 19.5}:
        problems.append(f"exact truths {truths}")
    for row in read_csv(run / "truths.csv"):
        if float(row["true_value"]) != float(truths[row.get("policy", row.get("policy_id"))]):
            problems.append(f"truths.csv {row}")

    rows = read_csv(run / "estimates.csv")
    saved = {(int(r["n_eval"]), int(r["replication_id"]), r["policy"], r["estimator"]): r for r in rows}
    if len(rows) != 27000 or len(saved) != 27000:
        problems.append(f"estimate rows {len(rows)}, unique keys {len(saved)}")
    worst_estimate, compared = 0.0, 0
    errors: dict[tuple[int, str, str], list[float]] = defaultdict(list)
    for n in SIZES:
        for b in range(1, B + 1):
            for (policy, estimator), value in replicate(n, b).items():
                row = saved.get((n, b, policy, estimator))
                if row is None:
                    problems.append(f"missing row {(n, b, policy, estimator)}")
                    continue
                got, truth = float(row["estimate"]), float(truths[policy])
                worst_estimate = max(worst_estimate, relative(got, value))
                compared += 1
                if not math.isfinite(got) or float(row["true_value"]) != truth \
                        or float(row["error"]) != got - truth or relative(float(row["squared_error"]), (got - truth) ** 2) > 1e-12:
                    problems.append(f"row consistency {(n, b, policy, estimator)}")
                errors[(n, policy, estimator)].append(got - truth)
    if worst_estimate > ESTIMATE_RTOL:
        problems.append(f"independent estimate mismatch {worst_estimate}")

    summaries = read_csv(run / "summaries.csv")
    if len(summaries) != 27 or len({(s["n_eval"], s["policy"], s["estimator"]) for s in summaries}) != 27:
        problems.append(f"summary cells {len(summaries)}")
    worst_summary = 0.0
    for s in summaries:
        e = errors[(int(s["n_eval"]), s["policy"], s["estimator"])]
        sd = statistics.stdev(e)
        want = {"bias": statistics.fmean(e), "empirical_variance": statistics.variance(e), "empirical_sd": sd,
                "rmse": math.sqrt(statistics.fmean(x * x for x in e)), "mcse_bias": sd / math.sqrt(len(e))}
        if int(s["replications"]) != B or len(e) != B:
            problems.append(f"replications in {s['n_eval']}/{s['policy']}/{s['estimator']}")
        for name, value in want.items():
            worst_summary = max(worst_summary, relative(float(s[name]), value))
        identity = want["bias"] ** 2 + (B - 1) / B * want["empirical_variance"]
        if relative(float(s["rmse"]) ** 2, identity) > 1e-12:
            problems.append("RMSE identity")
    if worst_summary > SUMMARY_RTOL:
        problems.append(f"independent summary mismatch {worst_summary}")

    fits = read_csv(run / "diagnostics" / "fit_diagnostics.csv")
    keys = {(f["n_eval"], f["replication_id"], f["model_type"]) for f in fits}
    if len(fits) != 6000 or len(keys) != 6000 or any(int(f["rank"]) != (7 if f["model_type"] == "full" else 5) for f in fits):
        problems.append("fit diagnostics accounting/rank")
    return ({"replications_regenerated": len(SIZES) * B, "estimates_compared": compared,
             "max_relative_estimate_difference": worst_estimate, "summary_cells": len(summaries),
             "max_relative_summary_difference": worst_summary, "fit_rows": len(fits),
             "tolerance": {"estimate": ESTIMATE_RTOL, "summary": SUMMARY_RTOL}}, problems)


def compare_replay(run: Path, other: Path) -> tuple[dict, list[str]]:
    """Byte comparison of every primary table after substituting the run-specific experiment ID."""
    result, problems = {}, []
    for name in ("estimates.csv", "summaries.csv", "truths.csv", "diagnostics/fit_diagnostics.csv"):
        left = (run / name).read_bytes().replace(run.name.encode(), b"<id>")
        right = (other / name).read_bytes().replace(other.name.encode(), b"<id>")
        same = left == right
        result[name] = {"identical_modulo_experiment_id": same, "sha256_normalized": hashlib.sha256(left).hexdigest()}
        if not same:
            problems.append(f"replay differs: {name}")
    return result, problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("run")
    parser.add_argument("--replay")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    run = Path(args.run).resolve()
    report, problems = check_run(run)
    report = {"run": run.name, "independent_recomputation": report}
    if args.replay:
        report["replay_run"] = Path(args.replay).resolve().name
        report["replay"], more = compare_replay(run, Path(args.replay).resolve())
        problems += more
    report["problems"] = problems[:50]
    report["status"] = "fail" if problems else "pass"
    out = Path(args.out)
    out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, sort_keys=True))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
