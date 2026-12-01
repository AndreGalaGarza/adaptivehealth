"""Frozen OLS nuisance designs and train-only unpenalized least-squares fits (T10).

SPEC §§11.1, 16.3, 17. Two model types only:

=========  ==========================================  ===
type       ordered float64 design columns              p
=========  ==========================================  ===
full       ``1, C1, C2, C3, A, A_C2, A_C3``            7
reduced    ``1, C1, C2, C3, A``                        5
=========  ==========================================  ===

``A_C2 = A*C2`` and ``A_C3 = A*C3`` are recomputed row by row from the supplied
actions every time a design is built. Covariates stay in native units. Fitting uses
``numpy.linalg.lstsq(X, R, rcond=None)`` on a :class:`TrainingBatch` only: no
explicit ``(X'X)^-1``, regularization, standardization, fallback or evaluation-data
fit. Rank below ``p``, ``s_min == 0``, a nonfinite condition number or nonfinite
coefficients raise :class:`NumericalFitError`. ``kappa_2(X) >= eps64**-0.5`` is only
*flagged* (``conditioning_warning``) for review; nothing is repaired or redrawn.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any

import numpy as np

from adaptivehealth.config import StreamDescriptor
from adaptivehealth.simulation import (
    DESIGN_VERSION,
    EvaluationBatch,
    NumericalFitError,
    ProvenanceError,
    SchemaError,
    TrainingBatch,
    _frozen_copy,
    _require_context_and_actions,
    require_training_batch,
    require_evaluation_batch,
)
from adaptivehealth.policies import POLICY_IDS, policy_actions

MODEL_VERSION = "ols_v1"
SOLVER = "numpy.linalg.lstsq"
FULL_FEATURES: tuple[str, ...] = ("1", "C1", "C2", "C3", "A", "A_C2", "A_C3")
REDUCED_FEATURES: tuple[str, ...] = ("1", "C1", "C2", "C3", "A")
FEATURES_BY_MODEL: dict[str, tuple[str, ...]] = {
    "full": FULL_FEATURES,
    "reduced": REDUCED_FEATURES,
}
MODEL_TYPES: tuple[str, ...] = tuple(FEATURES_BY_MODEL)
# SPEC §11.1: flag (do not fail) kappa_2(X) >= eps64^(-1/2), about 6.7e7.
CONDITION_WARNING_THRESHOLD = float(np.finfo(np.float64).eps ** -0.5)


def _require_model_type(model_type: Any, **run_context: Any) -> tuple[str, ...]:
    if type(model_type) is not str or model_type not in FEATURES_BY_MODEL:
        raise SchemaError(
            f"model_type: must be one of {list(MODEL_TYPES)}, got {model_type!r}",
            **run_context,
        )
    return FEATURES_BY_MODEL[model_type]


def build_design(context: Any, actions: Any, model_type: Any) -> np.ndarray:
    """Read-only float64 design ``(n, p)`` in the frozen column order of ``model_type``.

    ``context`` is ``(n, 3)`` float64 ``[C1, C2, C3]``; ``actions`` is integer
    ``(n,)`` in {0, 1}. The interactions use the supplied actions, so substituting
    counterfactual actions yields their own interaction columns.
    """
    features = _require_model_type(model_type)
    _require_context_and_actions(context, actions)
    c1, c2, c3 = context[:, 0], context[:, 1], context[:, 2]
    a = actions.astype(np.float64)
    columns = [np.ones(context.shape[0]), c1, c2, c3, a]
    if model_type == "full":
        columns += [a * c2, a * c3]
    design = np.column_stack(columns).astype(np.float64)
    if design.shape[1] != len(features):  # defensive: order table and code must agree
        raise SchemaError(f"design: built {design.shape[1]} columns for {features}")
    design.setflags(write=False)
    return design


@dataclass(frozen=True)
class OLSSolution:
    """Raw ``lstsq`` output after the rank/finite checks (no lineage)."""

    coefficients: np.ndarray
    rank: int
    singular_values: np.ndarray
    condition_number: float
    conditioning_warning: bool


def _solve_ols(
    design: Any, response: Any, model_type: str, **run_context: Any
) -> OLSSolution:
    """Unpenalized least squares of ``response`` on a validated ``design``.

    Rejects a design whose shape, dtype or values do not fit ``model_type`` and a
    misaligned or nonfinite response; then applies the SPEC §11.1 rank rules.
    """
    features = _require_model_type(model_type, **run_context)
    p = len(features)
    for name, array, ndim in (("design", design, 2), ("response", response, 1)):
        if type(array) is not np.ndarray:
            raise SchemaError(
                f"{name}: must be a numpy.ndarray, got {type(array).__name__}",
                **run_context,
            )
        if array.ndim != ndim or array.dtype != np.float64:
            raise SchemaError(
                f"{name}: must be {ndim}-D float64, got {array.ndim}-D {array.dtype}",
                **run_context,
            )
        if not np.isfinite(array).all():
            raise SchemaError(f"{name}: values must be finite", **run_context)
    n = design.shape[0]
    if n < 1 or design.shape[1] != p:
        raise SchemaError(
            f"design: shape must be (n >= 1, {p}) for {model_type!r}, got {design.shape}",
            **run_context,
        )
    if response.shape != (n,):
        raise SchemaError(
            f"response: shape must be ({n},), got {response.shape}", **run_context
        )
    if not np.array_equal(design[:, 0], np.ones(n)):
        raise SchemaError("design: first column must be the intercept 1", **run_context)

    coefficients, _, rank, singular_values = np.linalg.lstsq(design, response, rcond=None)
    rank = int(rank)
    if rank < p:
        raise NumericalFitError(
            f"OLS {model_type!r}: numerical rank {rank} < p={p} (no fallback applied)",
            **run_context,
        )
    s_max, s_min = float(singular_values[0]), float(singular_values[-1])
    if not (np.isfinite(singular_values).all() and s_min > 0.0):
        raise NumericalFitError(
            f"OLS {model_type!r}: smallest singular value {s_min!r} is not positive",
            **run_context,
        )
    condition_number = s_max / s_min
    if not np.isfinite(condition_number):
        raise NumericalFitError(
            f"OLS {model_type!r}: condition number is not finite", **run_context
        )
    if not np.isfinite(coefficients).all():
        raise NumericalFitError(
            f"OLS {model_type!r}: nonfinite coefficients", **run_context
        )
    return OLSSolution(
        coefficients=_frozen_copy(coefficients, np.float64),
        rank=rank,
        singular_values=_frozen_copy(singular_values, np.float64),
        condition_number=float(condition_number),
        conditioning_warning=bool(condition_number >= CONDITION_WARNING_THRESHOLD),
    )


@dataclass(frozen=True, eq=False)
class FittedOLS:
    """Immutable fitted nuisance model with train-split lineage (SPEC §16.3).

    Build it with :func:`fit_ols`. ``fit_replication_key`` identifies the
    ``(experiment, design, scenario, n, b)`` the fit belongs to; prediction and DR
    must check it against their evaluation batch.
    """

    model_type: str
    model_version: str
    feature_names: tuple[str, ...]
    coefficients: np.ndarray
    numerical_rank: int
    singular_values: np.ndarray
    condition_number: float
    conditioning_warning: bool
    solver: str
    rcond: None
    numpy_version: str
    n_fit_rows: int
    experiment_id: str
    design_version: str
    logging_scenario: str
    replication_id: int
    fit_split_id: str
    fit_split_role: str
    fit_replication_key: str
    fit_seed_lineage: tuple[StreamDescriptor, ...]

    def __post_init__(self) -> None:
        features = _require_model_type(self.model_type)
        p = len(features)
        problems = []
        if self.feature_names != features:
            problems.append(f"feature_names must be {features}")
        if self.model_version != MODEL_VERSION or self.solver != SOLVER or self.rcond is not None:
            problems.append("model_version/solver/rcond differ from ols_v1/lstsq/None")
        if self.fit_split_role != TrainingBatch.ROLE or not str(self.fit_split_id).endswith(":train"):
            problems.append("fit lineage must be a train split")
        if (
            type(self.coefficients) is not np.ndarray
            or self.coefficients.shape != (p,)
            or self.coefficients.dtype != np.float64
            or not np.isfinite(self.coefficients).all()
        ):
            problems.append(f"coefficients must be finite float64 ({p},)")
        if type(self.numerical_rank) is not int or self.numerical_rank != p:
            problems.append(f"numerical_rank must be {p}")
        if not (np.isfinite(self.condition_number) and self.condition_number >= 1.0):
            problems.append("condition_number must be finite and >= 1")
        if problems:
            raise ProvenanceError(
                f"FittedOLS: {'; '.join(problems)}",
                experiment_id=self.experiment_id,
                scenario=self.logging_scenario,
                b=self.replication_id,
                split_id=self.fit_split_id,
            )
        for name in ("coefficients", "singular_values"):
            object.__setattr__(self, name, _frozen_copy(getattr(self, name), np.float64))

    @property
    def p(self) -> int:
        return len(self.feature_names)

    def descriptor(self) -> dict[str, Any]:
        """JSON-ready audit record of the fit (coefficients included, no data rows)."""
        return {
            "model_type": self.model_type,
            "model_version": self.model_version,
            "feature_names": list(self.feature_names),
            "coefficients": self.coefficients.tolist(),
            "numerical_rank": self.numerical_rank,
            "singular_values": self.singular_values.tolist(),
            "condition_number": self.condition_number,
            "conditioning_warning": self.conditioning_warning,
            "solver": self.solver,
            "rcond": self.rcond,
            "numpy_version": self.numpy_version,
            "n_fit_rows": self.n_fit_rows,
            "experiment_id": self.experiment_id,
            "design_version": self.design_version,
            "logging_scenario": self.logging_scenario,
            "replication_id": self.replication_id,
            "fit_split_id": self.fit_split_id,
            "fit_split_role": self.fit_split_role,
            "fit_replication_key": self.fit_replication_key,
            "fit_seed_lineage": [d.to_dict() for d in self.fit_seed_lineage],
        }


def replication_key(batch: Any) -> str:
    """``experiment:design:scenario:nNNNN:bBBBB`` shared by a replication's splits."""
    return (
        f"{batch.experiment_id}:{batch.design_version}:{batch.logging_scenario}:"
        f"n{batch.n_train:04d}:b{batch.replication_id:04d}"
    )


def fit_ols(train: Any, model_type: Any) -> FittedOLS:
    """Fit the ``model_type`` OLS nuisance on a :class:`TrainingBatch` (train only).

    The response is the batch's observed train reward ``R``; nothing else (no true
    mean, no evaluation data) is used. Raises :class:`ProvenanceError` for any other
    input type, :class:`SchemaError` for an unknown model type and
    :class:`NumericalFitError` for rank deficiency or a nonfinite fit.
    """
    require_training_batch(train)
    run_context = {
        "experiment_id": train.experiment_id,
        "scenario": train.logging_scenario,
        "n": train.n,
        "b": train.replication_id,
        "split_id": train.split_id,
    }
    _require_model_type(model_type, **run_context)
    if train.design_version != DESIGN_VERSION:  # also enforced by the batch itself
        raise ProvenanceError("train: unexpected design_version", **run_context)
    try:
        design = build_design(train.context, train.A, model_type)
    except SchemaError as error:
        raise SchemaError(str(error), **run_context) from error
    solution = _solve_ols(design, train.R, model_type, **run_context)
    return FittedOLS(
        model_type=model_type,
        model_version=MODEL_VERSION,
        feature_names=FEATURES_BY_MODEL[model_type],
        coefficients=solution.coefficients,
        numerical_rank=solution.rank,
        singular_values=solution.singular_values,
        condition_number=solution.condition_number,
        conditioning_warning=solution.conditioning_warning,
        solver=SOLVER,
        rcond=None,
        numpy_version=np.__version__,
        n_fit_rows=train.n,
        experiment_id=train.experiment_id,
        design_version=train.design_version,
        logging_scenario=train.logging_scenario,
        replication_id=train.replication_id,
        fit_split_id=train.split_id,
        fit_split_role=train.split_role,
        fit_replication_key=replication_key(train),
        fit_seed_lineage=train.seed_lineage,
    )


@dataclass(frozen=True, eq=False)
class CounterfactualPredictions:
    """Raw predictions for both actions, observed actions and fixed policies."""

    m_hat_by_action: np.ndarray
    observed: np.ndarray
    by_policy: dict[str, np.ndarray]
    out_of_range_count: int
    fit_split_id: str
    evaluation_split_id: str


def predict_counterfactual(model: FittedOLS, evaluation: Any) -> CounterfactualPredictions:
    """Predict on a matched held-out split, without reading evaluation rewards."""
    require_evaluation_batch(evaluation)
    if type(model) is not FittedOLS:
        raise ProvenanceError("prediction requires a fitted OLS model")
    expected_train_id = evaluation.split_id.removesuffix(":eval") + ":train"
    expected_streams = tuple(
        replace(d, role="train", split_id=expected_train_id,
                spawn_key=(*d.spawn_key[:4], 0, d.spawn_key[5]))
        for d in evaluation.seed_lineage
    )
    if (model.fit_split_role != "train" or model.fit_split_id != expected_train_id
        or model.fit_split_id == evaluation.split_id
        or model.fit_replication_key != replication_key(evaluation)
        or model.experiment_id != evaluation.experiment_id
        or model.design_version != evaluation.design_version
        or model.logging_scenario != evaluation.logging_scenario
        or model.replication_id != evaluation.replication_id
        or model.n_fit_rows != evaluation.n_train
        or model.fit_seed_lineage != expected_streams):
        raise ProvenanceError("model and evaluation lineage do not match")
    n = evaluation.n
    predictions = np.column_stack([
        build_design(evaluation.context, np.full(n, a, dtype=np.int8), model.model_type)
        @ model.coefficients for a in (0, 1)
    ])
    if not np.isfinite(predictions).all():
        raise NumericalFitError("nonfinite counterfactual predictions")
    rows = np.arange(n)
    return CounterfactualPredictions(
        m_hat_by_action=_frozen_copy(predictions, np.float64),
        observed=_frozen_copy(predictions[rows, evaluation.A], np.float64),
        by_policy={p: _frozen_copy(predictions[rows, policy_actions(p, evaluation.context)],
                                   np.float64) for p in POLICY_IDS},
        out_of_range_count=int(np.count_nonzero((predictions < 0) | (predictions > 60))),
        fit_split_id=model.fit_split_id,
        evaluation_split_id=evaluation.split_id,
    )


def estimate_ipw(eval: EvaluationBatch, target_actions: np.ndarray) -> float:
    """Ordinary Horvitz–Thompson mean over all evaluation rows."""
    require_evaluation_batch(eval)
    # Revalidate the aligned inputs at the estimator boundary before division.
    eval._check_arrays()
    eval._check_values()
    eval._check_propensities()
    _require_context_and_actions(eval.context, target_actions)
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        scores = (eval.A == target_actions) * eval.R / eval.e_logged
        value = float(np.mean(scores))
    if not np.isfinite(scores).all() or not np.isfinite(value):
        raise NumericalFitError("nonfinite IPW score or estimate")
    return value


def estimate_dr(eval: EvaluationBatch, target_actions: np.ndarray, model: FittedOLS,
                m_hat_by_action: np.ndarray) -> float:
    """Held-out DR mean using the two action predictions from this fitted model."""
    require_evaluation_batch(eval)
    eval._check_arrays()
    eval._check_values()
    eval._check_propensities()
    _require_context_and_actions(eval.context, target_actions)
    if type(model) is not FittedOLS:
        raise ProvenanceError("DR requires a fitted OLS model")
    if (type(m_hat_by_action) is not np.ndarray
        or m_hat_by_action.shape != (eval.n, 2)
        or m_hat_by_action.dtype != np.float64
        or not np.isfinite(m_hat_by_action).all()):
        raise SchemaError("DR predictions must be finite float64 with shape (n, 2)")
    # Verify provenance and that supplied predictions came from this model and rows.
    expected = predict_counterfactual(model, eval).m_hat_by_action
    if not np.array_equal(m_hat_by_action, expected):
        raise ProvenanceError("DR predictions do not match model and evaluation rows")
    rows = np.arange(eval.n)
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        scores = (m_hat_by_action[rows, target_actions]
                  + (eval.A == target_actions) / eval.e_logged
                  * (eval.R - m_hat_by_action[rows, eval.A]))
        value = float(np.mean(scores))
    if not np.isfinite(scores).all() or not np.isfinite(value):
        raise NumericalFitError("nonfinite DR score or estimate")
    return value
