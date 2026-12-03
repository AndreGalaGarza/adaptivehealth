"""One-replication scientific execution path (T15, SPEC §§15-17).

:func:`run_replication` runs exactly one ``(scenario, n, b)``: it simulates one train
batch and one evaluation batch from their own ``streams_v1`` streams, fits the full and
reduced OLS nuisance models once each on the train batch, predicts both actions once per
model on the evaluation batch, and evaluates the three fixed policies with ``ipw``,
``dr_full`` and ``dr_reduced`` on that one evaluation batch. It returns nine estimate
records (with exact analytic truth, error and squared error) and two fit-diagnostic
records. There is no outer replication loop, persistence, estimator selection or
optional diagnostic here. Nothing is clipped, redrawn or dropped.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np

from adaptivehealth.config import ESTIMATOR_IDS, POLICY_IDS, ConfigError, ExperimentConfig, split_id
from adaptivehealth.estimators import (
    MODEL_TYPES,
    estimate_dr,
    estimate_ipw,
    fit_ols,
    predict_counterfactual,
)
from adaptivehealth.policies import POLICY_VERSION, policy_actions
from adaptivehealth.simulation import (
    ExperimentIncompleteError,
    NumericalFitError,
    OutputCollisionError,
    PositivityError,
    ProvenanceError,
    SchemaError,
    join_truth,
    simulate_batch,
    truth_table,
    validate_split_pair,
)

# Each estimator ID maps to the nuisance model it uses (None: no model).
ESTIMATOR_MODEL: dict[str, str | None] = {
    "ipw": None,
    "dr_full": "full",
    "dr_reduced": "reduced",
}
ROWS_PER_REPLICATION = len(POLICY_IDS) * len(ESTIMATOR_IDS)  # 9
ESTIMATE_KEY_FIELDS: tuple[str, ...] = (
    "experiment_id",
    "design_version",
    "logging_scenario",
    "n_train",
    "n_eval",
    "replication_id",
    "policy",
    "estimator",
)


@dataclass(frozen=True)
class EstimateRecord:
    """One ``estimates.csv`` row (SPEC §16.5)."""

    experiment_id: str
    design_version: str
    logging_scenario: str
    n_train: int
    n_eval: int
    replication_id: int
    evaluation_split_id: str
    policy: str
    policy_version: str
    estimator: str
    estimate: float
    true_value: float
    error: float
    squared_error: float

    @property
    def key(self) -> tuple[Any, ...]:
        return tuple(getattr(self, name) for name in ESTIMATE_KEY_FIELDS)


@dataclass(frozen=True)
class FitDiagnosticRecord:
    """One ``diagnostics/fit_diagnostics.csv`` row (SPEC §16.7, mandatory part)."""

    experiment_id: str
    design_version: str
    logging_scenario: str
    n_train: int
    n_eval: int
    replication_id: int
    model_type: str
    model_version: str
    fit_split_id: str
    evaluation_split_id: str
    rank: int
    condition_number: float
    conditioning_warning: bool
    outside_reward_range_prediction_count: int


@dataclass(frozen=True)
class ReplicationResult:
    """Output of one replication: nine estimate rows and two fit audits."""

    estimates: tuple[EstimateRecord, ...]
    fit_diagnostics: tuple[FitDiagnosticRecord, ...]
    train_split_id: str
    evaluation_split_id: str


PROJECT_ERRORS: tuple[type[Exception], ...] = (
    ConfigError,
    SchemaError,
    ProvenanceError,
    PositivityError,
    NumericalFitError,
    ExperimentIncompleteError,
    OutputCollisionError,
)


@dataclass(frozen=True)
class ReplicationFailure:
    """Typed record of one failed ``(scenario, n, b)`` replication (TEST-022).

    ``error_context`` holds whatever run identity the raised error itself carried
    (experiment, scenario, n, b, split); the top-level identity fields are those of the
    replication the runner was executing. Nothing is retried, redrawn or reseeded.
    """

    experiment_id: str
    design_version: str
    logging_scenario: str
    n_train: int
    n_eval: int
    replication_id: int
    error_type: str
    project_error: bool
    message: str
    error_context: dict[str, Any]


def record_failure(
    error: BaseException,
    config: ExperimentConfig,
    *,
    experiment_id: str,
    scenario: str,
    n: int,
    replication_id: int,
) -> ReplicationFailure:
    """Convert a raised error into a typed, JSON-safe :class:`ReplicationFailure`."""
    raw = getattr(error, "context", None)
    context: dict[str, Any] = {}
    if isinstance(raw, dict):
        for key, value in raw.items():
            context[str(key)] = value if value is None or type(value) in (str, int) else str(value)
    return ReplicationFailure(
        experiment_id=experiment_id,
        design_version=config.design_version,
        logging_scenario=scenario,
        n_train=n,
        n_eval=n,
        replication_id=replication_id,
        error_type=type(error).__name__,
        project_error=isinstance(error, PROJECT_ERRORS),
        message=str(error) or type(error).__name__,
        error_context=context,
    )


def validate_estimate_rows(rows: Any) -> None:
    """Require exactly the nine approved ``(policy, estimator)`` rows of one replication.

    TEST-015 / TEST-032 / TEST-024: any extra, missing, duplicated or unapproved
    estimator or policy ID (for example a direct-method, cross-fit or oracle row),
    more than one replication key or evaluation split ID, or a nonfinite or
    inconsistent value is rejected; nothing is dropped or repaired.
    """
    if not isinstance(rows, (tuple, list)) or not all(
        type(r) is EstimateRecord for r in rows
    ):
        raise SchemaError("estimate rows: must be a sequence of EstimateRecord")
    found = [(r.policy, r.estimator) for r in rows]
    unapproved = sorted(
        {str(p) for p, e in found if p not in POLICY_IDS}
        | {str(e) for _, e in found if e not in ESTIMATOR_IDS}
    )
    if unapproved:
        raise SchemaError(f"estimate rows: unapproved policy/estimator IDs {unapproved}")
    if len(rows) != ROWS_PER_REPLICATION or len(set(found)) != len(found):
        raise ExperimentIncompleteError(
            f"estimate rows: need exactly {ROWS_PER_REPLICATION} unique "
            f"(policy, estimator) cells, got {len(rows)} rows / {len(set(found))} cells"
        )
    expected = {(p, e) for p in POLICY_IDS for e in ESTIMATOR_IDS}
    if set(found) != expected:  # defensive: counts and IDs already match
        raise ExperimentIncompleteError("estimate rows: policy x estimator cells differ")
    if len({r.key for r in rows}) != len(rows):
        raise SchemaError("estimate rows: duplicate primary key")
    if len({r.key[:-2] for r in rows}) != 1:
        raise ProvenanceError("estimate rows: more than one replication key")
    if len({r.evaluation_split_id for r in rows}) != 1:
        raise ProvenanceError("estimate rows: more than one evaluation_split_id")
    truths = dict(zip(POLICY_IDS, join_truth(list(POLICY_IDS), truth_table())))
    for r in rows:
        values = (r.estimate, r.true_value, r.error, r.squared_error)
        if not all(type(v) is float and math.isfinite(v) for v in values):
            raise NumericalFitError("estimate rows: values must be finite floats")
        if r.true_value != truths[r.policy] or r.policy_version != POLICY_VERSION:
            raise SchemaError(f"estimate rows: truth/version mismatch for {r.policy!r}")
        if r.error != r.estimate - r.true_value or r.squared_error != r.error**2:
            raise SchemaError("estimate rows: error fields are inconsistent")


def run_replication(
    config: ExperimentConfig, scenario: str, n: int, replication_id: int, *, experiment_id: str
) -> ReplicationResult:
    """Execute one ``(scenario, n, b)`` slice and return nine estimates and two fit audits.

    The ``(scenario, n, b)`` must be in the configured plan (otherwise ``ConfigError``).
    Any typed error from simulation, fitting or estimation propagates unchanged: a
    failed replication is neither retried, redrawn nor partially returned.
    """
    train = simulate_batch(config, scenario, n, replication_id, "train", experiment_id=experiment_id)
    evaluation = simulate_batch(config, scenario, n, replication_id, "eval", experiment_id=experiment_id)
    validate_split_pair(train, evaluation)

    fits = {model_type: fit_ols(train, model_type) for model_type in MODEL_TYPES}
    predictions = {m: predict_counterfactual(fits[m], evaluation) for m in MODEL_TYPES}
    targets = {p: policy_actions(p, evaluation.context) for p in POLICY_IDS}
    truths = dict(zip(POLICY_IDS, join_truth(list(POLICY_IDS), truth_table())))

    estimates = []
    for policy in POLICY_IDS:
        for estimator in ESTIMATOR_IDS:
            model_type = ESTIMATOR_MODEL[estimator]
            if model_type is None:
                value = estimate_ipw(evaluation, targets[policy])
            else:
                value = estimate_dr(
                    evaluation, targets[policy], fits[model_type],
                    predictions[model_type].m_hat_by_action,
                )
            true_value = float(truths[policy])
            error = float(value - true_value)
            estimates.append(EstimateRecord(
                experiment_id=experiment_id,
                design_version=evaluation.design_version,
                logging_scenario=scenario,
                n_train=n,
                n_eval=n,
                replication_id=replication_id,
                evaluation_split_id=evaluation.split_id,
                policy=policy,
                policy_version=POLICY_VERSION,
                estimator=estimator,
                estimate=float(value),
                true_value=true_value,
                error=error,
                squared_error=float(error**2),
            ))
    diagnostics = tuple(
        FitDiagnosticRecord(
            experiment_id=experiment_id,
            design_version=evaluation.design_version,
            logging_scenario=scenario,
            n_train=n,
            n_eval=n,
            replication_id=replication_id,
            model_type=m,
            model_version=fits[m].model_version,
            fit_split_id=fits[m].fit_split_id,
            evaluation_split_id=evaluation.split_id,
            rank=fits[m].numerical_rank,
            condition_number=fits[m].condition_number,
            conditioning_warning=fits[m].conditioning_warning,
            outside_reward_range_prediction_count=predictions[m].out_of_range_count,
        )
        for m in MODEL_TYPES
    )
    validate_estimate_rows(tuple(estimates))
    return ReplicationResult(
        estimates=tuple(estimates),
        fit_diagnostics=diagnostics,
        train_split_id=train.split_id,
        evaluation_split_id=evaluation.split_id,
    )


# ---------------------------------------------------------------------------
# T19: repeated-replication runner (fail closed, no retries).
# Note: the module docstring describes the T15 one-run path; ``run_experiment`` below
# is the only outer replication loop. It adds no statistics, persistence or plotting.
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ExperimentRun:
    """Outcome of :func:`run_experiment`.

    ``estimates`` / ``fit_diagnostics`` hold only fully validated replications, in strict
    ``(scenario, n, b)`` plan order. If ``failure`` is set the run stopped at that
    replication: the collected rows are partial evidence only and ``complete`` is False.
    """

    experiment_id: str
    planned_keys: tuple[tuple[str, int, int], ...]
    completed_keys: tuple[tuple[str, int, int], ...]
    estimates: tuple[EstimateRecord, ...]
    fit_diagnostics: tuple[FitDiagnosticRecord, ...]
    failure: ReplicationFailure | None

    @property
    def complete(self) -> bool:
        """True only if every planned replication finished with exact row accounting."""
        return (
            self.failure is None
            and self.completed_keys == self.planned_keys
            and len(self.estimates) == ROWS_PER_REPLICATION * len(self.planned_keys)
            and len(self.fit_diagnostics) == len(MODEL_TYPES) * len(self.planned_keys)
        )

    @property
    def status(self) -> str:
        """``"all_replications_completed"`` or ``"incomplete"``; never a manifest status."""
        return "all_replications_completed" if self.complete else "incomplete"


def plan_counts(config: ExperimentConfig) -> dict[str, Any]:
    """Plan-only dry count (no simulation): replications, rows and fits per condition."""
    per_condition: dict[tuple[str, int], int] = {}
    for scenario, n, _ in config.iter_replications():
        per_condition[(scenario, n)] = per_condition.get((scenario, n), 0) + 1
    return {
        "replications": sum(per_condition.values()),
        "estimate_rows": ROWS_PER_REPLICATION * sum(per_condition.values()),
        "fit_diagnostic_rows": len(MODEL_TYPES) * sum(per_condition.values()),
        "estimate_rows_per_condition": {k: ROWS_PER_REPLICATION * v for k, v in per_condition.items()},
        "fit_diagnostic_rows_per_condition": {k: len(MODEL_TYPES) * v for k, v in per_condition.items()},
    }


def _check_replication_identity(
    result: ReplicationResult,
    config: ExperimentConfig,
    scenario: str,
    n: int,
    b: int,
    experiment_id: str,
    seen_splits: set[str],
) -> None:
    """Reject a result that does not belong to the requested key or reuses a split."""
    expected = (experiment_id, config.design_version, scenario, n, n, b)
    if len(result.estimates) != ROWS_PER_REPLICATION or len(result.fit_diagnostics) != len(MODEL_TYPES):
        raise ExperimentIncompleteError(f"replication {(scenario, n, b)}: wrong row/fit count")
    validate_estimate_rows(result.estimates)
    if any(r.key[:-2] != expected for r in result.estimates):
        raise ProvenanceError(f"replication {(scenario, n, b)}: estimate row has foreign key")
    expected_train = split_id(config, scenario, n, b, "train")
    expected_eval = split_id(config, scenario, n, b, "eval")
    if (result.train_split_id, result.evaluation_split_id) != (expected_train, expected_eval):
        raise ProvenanceError(f"replication {(scenario, n, b)}: noncanonical split IDs")
    if {d.model_type for d in result.fit_diagnostics} != set(MODEL_TYPES):
        raise ExperimentIncompleteError(f"replication {(scenario, n, b)}: missing or duplicate fitted model")
    for r in result.estimates:
        if r.evaluation_split_id != expected_eval:
            raise ProvenanceError(f"replication {(scenario, n, b)}: estimate split mismatch")
        if r.key[:-2] != expected:
            raise ProvenanceError(f"replication {(scenario, n, b)}: estimate row has foreign key")
    for d in result.fit_diagnostics:
        got = (d.experiment_id, d.design_version, d.logging_scenario, d.n_train, d.n_eval, d.replication_id)
        if got != expected:
            raise ProvenanceError(f"replication {(scenario, n, b)}: fit diagnostic has foreign key")
        if (d.fit_split_id, d.evaluation_split_id) != (expected_train, expected_eval):
            raise ProvenanceError(f"replication {(scenario, n, b)}: fit split mismatch")
    ids = (result.train_split_id, result.evaluation_split_id)
    if ids[0] == ids[1] or any(i in seen_splits for i in ids):
        raise ProvenanceError(f"replication {(scenario, n, b)}: split ID reused (stream collision)")
    seen_splits.update(ids)


def run_experiment(
    config: ExperimentConfig, *, experiment_id: str, sink: Any = None
) -> ExperimentRun:
    """Run every planned ``(scenario, n, b)`` in strict plan order via :func:`run_replication`.

    Each replication draws its own train/eval streams (SPEC §18.2 via ``simulate_batch``),
    so conditions and replications are unpaired; policies/estimators share the evaluation
    batch only within a replication. Raw batches are released after each replication.

    Fail closed: the first exception of any kind is converted into a typed
    :class:`ReplicationFailure` and the run stops. There is no retry, redraw, reseed or
    skipping; later replications are not attempted and the run is never ``complete``.
    ``sink``, if given, is called with ``(key, ReplicationResult)`` after each validated
    replication (for streaming persistence); a sink error is also a failure.
    ``KeyboardInterrupt``/``SystemExit`` are not caught.
    """
    planned = tuple(config.iter_replications())
    estimates: list[EstimateRecord] = []
    diagnostics: list[FitDiagnosticRecord] = []
    completed: list[tuple[str, int, int]] = []
    seen_splits: set[str] = set()
    failure: ReplicationFailure | None = None
    for scenario, n, b in planned:
        try:
            result = run_replication(config, scenario, n, b, experiment_id=experiment_id)
            _check_replication_identity(result, config, scenario, n, b, experiment_id, seen_splits)
            if sink is not None:
                sink((scenario, n, b), result)
        except Exception as error:  # noqa: BLE001 - typed, recorded, never swallowed
            failure = record_failure(
                error, config, experiment_id=experiment_id, scenario=scenario, n=n, replication_id=b
            )
            break
        estimates.extend(result.estimates)
        diagnostics.extend(result.fit_diagnostics)
        completed.append((scenario, n, b))
        del result
    return ExperimentRun(
        experiment_id=experiment_id,
        planned_keys=planned,
        completed_keys=tuple(completed),
        estimates=tuple(estimates),
        fit_diagnostics=tuple(diagnostics),
        failure=failure,
    )
