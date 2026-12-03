"""Repeated-simulation summary metrics (T20; SPEC §§14, 16.6).

Aggregates complete, uniquely keyed ``EstimateRecord`` rows joined one-to-one to the
analytic three-row truth table into one ``SummaryRecord`` per
``(experiment, design, scenario, n_train, n_eval, policy, estimator)`` cell.

With ``E_b = estimate_b - V_policy`` over ``b = 1..B``:

* ``bias = mean(E)``
* ``empirical_variance = sum((E - bias)^2) / (B - 1)``   (ddof = 1)
* ``empirical_sd = sqrt(empirical_variance)``
* ``rmse = sqrt(sum(E^2) / B)``                           (denominator B)
* ``mcse_bias = empirical_sd / sqrt(B)``

so that ``rmse^2 = bias^2 + (B - 1) / B * empirical_variance``. Cells are never pooled
across scenarios, sample sizes, policies, estimators or experiments. Nothing is dropped,
redrawn, clipped or imputed: any partial or malformed input raises ``SchemaError``.
No bootstrap or interval is computed here.
"""

from __future__ import annotations

import math
from collections import defaultdict
from dataclasses import dataclass
from typing import Any, Iterable

import numpy as np

from adaptivehealth.config import ESTIMATOR_IDS, POLICY_IDS
from adaptivehealth.experiment import EstimateRecord
from adaptivehealth.policies import POLICY_VERSION
from adaptivehealth.simulation import (
    DESIGN_VERSION,
    SchemaError,
    TruthRecord,
    validate_truth_table,
)

FINAL_REPLICATIONS = 1000
FINAL_SIZES: tuple[int, ...] = (500, 1000, 2000)
SCENARIO_ORDER: tuple[str, ...] = ("balanced", "unequal")

__all__ = ["FINAL_REPLICATIONS", "SummaryRecord", "summarize_estimates"]


@dataclass(frozen=True)
class SummaryRecord:
    """One ``summaries.csv`` row (SPEC §16.6); units are minutes (variance minutes²)."""

    experiment_id: str
    design_version: str
    logging_scenario: str
    n_train: int
    n_eval: int
    policy: str
    policy_version: str
    estimator: str
    true_value: float
    replications: int
    bias: float
    empirical_variance: float
    empirical_sd: float
    rmse: float
    mcse_bias: float


def _is_int(x: Any) -> bool:
    return isinstance(x, (int, np.integer)) and not isinstance(x, (bool, np.bool_))


def _is_finite_float(x: Any) -> bool:
    return (
        isinstance(x, (float, np.floating))
        and not isinstance(x, (bool, np.bool_))
        and math.isfinite(x)
    )


def _check_record(r: Any) -> None:
    if type(r) is not EstimateRecord:
        raise SchemaError(f"estimates: expected EstimateRecord, got {type(r).__name__}")
    if r.design_version != DESIGN_VERSION or r.policy_version != POLICY_VERSION:
        raise SchemaError(f"estimates: wrong design/policy version: {r}")
    if r.logging_scenario not in SCENARIO_ORDER:
        raise SchemaError(f"estimates: unknown logging_scenario {r.logging_scenario!r}")
    if r.policy not in POLICY_IDS or r.estimator not in ESTIMATOR_IDS:
        raise SchemaError(f"estimates: unknown policy/estimator: {r}")
    if not (_is_int(r.n_train) and _is_int(r.n_eval) and _is_int(r.replication_id)):
        raise SchemaError(f"estimates: non-integer n or replication_id: {r}")
    if r.n_train != r.n_eval or r.n_train <= 0 or r.replication_id < 1:
        raise SchemaError(f"estimates: n_train must equal n_eval > 0 and replication_id >= 1: {r}")
    for value in (r.estimate, r.true_value, r.error, r.squared_error):
        if not _is_finite_float(value):
            raise SchemaError(f"estimates: non-finite or non-float numeric field: {r}")


def summarize_estimates(
    estimates: Iterable[EstimateRecord],
    truths: Iterable[TruthRecord],
    *,
    final: bool = False,
) -> tuple[SummaryRecord, ...]:
    """Summarise a complete estimates table against the analytic truth table.

    Requirements (violations raise ``SchemaError``):

    * truths validate as exactly the three analytic rows (``validate_truth_table``);
    * every estimate row is well formed, finite, uses the exact truth for its policy and
      has ``error == estimate - truth`` and ``squared_error == error**2``;
    * primary keys are unique;
    * within each ``(experiment, design, scenario, n)`` run, replication ids are exactly
      ``1..B`` and each replication has all nine policy x estimator rows with one
      common ``evaluation_split_id``; ``B >= 2``;
    * ``B`` is identical across all runs summarised together;
    * ``final=True`` additionally requires ``B == 1000``, sizes exactly 500/1000/2000
      per scenario, and either the balanced scenario alone or both scenarios (27/54 rows).

    Returns rows sorted by ``(scenario, n, policy, estimator)`` in enum order.
    """
    truth_by_policy = validate_truth_table(
        tuple(truths) if not isinstance(truths, (tuple, list)) else truths
    )
    rows = list(estimates)
    if not rows:
        raise SchemaError("estimates: empty table")
    if any(type(r) is not EstimateRecord for r in rows):
        raise SchemaError("estimates: expected EstimateRecord rows")
    if len({r.experiment_id for r in rows}) != 1:
        raise SchemaError("estimates: mixed experiment IDs are not permitted")

    seen: set[tuple[Any, ...]] = set()
    errors: dict[tuple[Any, ...], dict[int, float]] = defaultdict(dict)
    splits: dict[tuple[Any, ...], str] = {}
    for r in rows:
        _check_record(r)
        if r.key in seen:
            raise SchemaError(f"estimates: duplicate primary key {r.key}")
        seen.add(r.key)
        truth = truth_by_policy[r.policy]
        if r.true_value != truth:
            raise SchemaError(f"estimates: true_value {r.true_value!r} is not the exact truth {truth!r} for {r.policy!r}")
        err = r.estimate - truth
        if r.error != err or r.squared_error != r.error**2:
            raise SchemaError(f"estimates: inconsistent error fields: {r}")
        run = (r.experiment_id, r.design_version, r.logging_scenario, r.n_eval)
        rep = (*run, r.replication_id)
        if splits.setdefault(rep, r.evaluation_split_id) != r.evaluation_split_id:
            raise SchemaError(f"estimates: evaluation_split_id differs within replication {rep}")
        errors[(*run, r.policy, r.estimator)][r.replication_id] = err

    runs = {k[:4] for k in errors}
    cells_per_run = len(POLICY_IDS) * len(ESTIMATOR_IDS)
    counts: set[int] = set()
    for run in runs:
        cells = [(run, p, e) for p in POLICY_IDS for e in ESTIMATOR_IDS]
        if any((*run, p, e) not in errors for _, p, e in cells):
            raise SchemaError(f"estimates: run {run} lacks one or more of the {cells_per_run} cells")
        ids = [set(errors[(*run, p, e)]) for _, p, e in cells]
        b = len(ids[0])
        if b < 2 or any(s != ids[0] for s in ids) or ids[0] != set(range(1, b + 1)):
            raise SchemaError(
                f"estimates: run {run} is partial or its replication ids are not exactly 1..B (B>=2)"
            )
        counts.add(b)
    if len(counts) != 1:
        raise SchemaError(f"estimates: unequal replication counts across runs: {sorted(counts)}")
    B = counts.pop()

    if final:
        if B != FINAL_REPLICATIONS:
            raise SchemaError(f"final mode requires B={FINAL_REPLICATIONS}, got {B}")
        by_scenario: dict[tuple[str, str, str], set[int]] = defaultdict(set)
        for exp, des, scen, n in runs:
            by_scenario[(exp, des, scen)].add(n)
        if any(sizes != set(FINAL_SIZES) for sizes in by_scenario.values()):
            raise SchemaError(f"final mode requires sizes exactly {FINAL_SIZES} per scenario")
        scenarios_by_exp: dict[tuple[str, str], set[str]] = defaultdict(set)
        for exp, des, scen in by_scenario:
            scenarios_by_exp[(exp, des)].add(scen)
        if any(s not in ({"balanced"}, set(SCENARIO_ORDER)) for s in scenarios_by_exp.values()):
            raise SchemaError("final mode requires balanced alone or both scenarios per experiment")

    def sort_key(k: tuple[Any, ...]) -> tuple[Any, ...]:
        exp, des, scen, n, pol, est = k
        return (exp, des, SCENARIO_ORDER.index(scen), n, POLICY_IDS.index(pol), ESTIMATOR_IDS.index(est))

    out: list[SummaryRecord] = []
    for key in sorted(errors, key=sort_key):
        exp, des, scen, n, pol, est = key
        e = np.array([errors[key][b] for b in range(1, B + 1)], dtype=np.float64)
        bias = float(np.mean(e))
        variance = float(np.sum((e - bias) ** 2) / (B - 1))
        sd = math.sqrt(variance)
        rmse = math.sqrt(float(np.sum(e**2)) / B)
        mcse = sd / math.sqrt(B)
        if not all(math.isfinite(v) for v in (bias, variance, sd, rmse, mcse)):
            raise SchemaError(f"summaries: non-finite metric in cell {key}")
        out.append(
            SummaryRecord(
                experiment_id=exp,
                design_version=des,
                logging_scenario=scen,
                n_train=n,
                n_eval=n,
                policy=pol,
                policy_version=POLICY_VERSION,
                estimator=est,
                true_value=truth_by_policy[pol],
                replications=B,
                bias=bias,
                empirical_variance=variance,
                empirical_sd=sd,
                rmse=rmse,
                mcse_bias=mcse,
            )
        )
    return tuple(out)
