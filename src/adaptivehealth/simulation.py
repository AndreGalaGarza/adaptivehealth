"""Frozen DGP: contexts, known logger, scaled-beta rewards and typed batches.

SPEC §§5, 6, 16.1, 17. Random numbers are drawn only by :func:`sample_context`,
:func:`assign_actions` and :func:`draw_rewards`, from the generator the caller passes
in; :func:`simulate_batch` gives each its own ``streams_v1`` stage stream. Every other
function is pure. Nothing is written to disk. Every invalid input or draw raises a
typed error; no value is coerced, clipped, dropped, redrawn or repaired.

A batch is one split of independent synthetic decisions. ``row_id`` is a row label
within a split, never a participant identity.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, fields
from typing import Any, ClassVar, NamedTuple

import numpy as np

from adaptivehealth.config import (
    FINAL_REPLICATIONS,
    RNG_MAPPING_VERSION,
    SCENARIO_CODES,
    STAGE_CODES,
    POLICY_IDS,
    ConfigError,
    ExperimentConfig,
    StreamDescriptor,
    split_stream_descriptors,
)

DESIGN_VERSION = "design_v1"
CONTEXT_COLUMNS: tuple[str, ...] = ("C1", "C2", "C3")
BATCH_COLUMNS: tuple[str, ...] = ("row_id", "context", "A", "e1", "e_logged", "R")
# Frozen context distribution: C1 ~ Uniform(low, high), C2 and C3 ~ Bernoulli (SPEC §5).
C1_LOW = 0.0
C1_HIGH = 60.0
C2_PROBABILITY = 0.5
C3_PROBABILITY = 0.5
# Frozen conditional mean:
#   mu = intercept + C1*c1 + C2*c2 + C3*c3 + a*(A + A_C2*c2 + A_C3*c3)
MU_INTERCEPT = 10.0
MU_C1 = 0.1
MU_C2 = 4.0
MU_C3 = 2.0
MU_A = -2.0
MU_A_C2 = 8.0
MU_A_C3 = 2.0
# Frozen scaled-beta reward and known loggers (SPEC §§5, 6).
REWARD_SCALE = 60.0
REWARD_KAPPA = 20.0
BALANCED_E1 = 0.5
UNEQUAL_E1_BY_C2: tuple[float, float] = (0.2, 0.8)
# SPEC §18.4 scalar tolerance; propensities are at most 1.
_PROPENSITY_ATOL = 64 * np.finfo(np.float64).eps


# --- typed errors (SPEC §17; ConfigError lives in config.py) --------------------------


class _RunContext:
    """Attach whatever run identity is available to an error (SPEC §17)."""

    def __init__(
        self,
        message: str,
        *,
        experiment_id: str | None = None,
        scenario: str | None = None,
        n: int | None = None,
        b: int | None = None,
        split_id: str | None = None,
    ) -> None:
        self.context = {
            "experiment_id": experiment_id,
            "scenario": scenario,
            "n": n,
            "b": b,
            "split_id": split_id,
        }
        known = ", ".join(f"{k}={v!r}" for k, v in self.context.items() if v is not None)
        super().__init__(f"{message} [{known}]" if known else message)


class SchemaError(_RunContext, ValueError):
    """Missing or extra column, invalid dtype, range, shape or row IDs."""


class ProvenanceError(_RunContext, ValueError):
    """Train/eval mix, mismatched run identity or invalid split or seed lineage."""


class PositivityError(_RunContext, ValueError):
    """Missing, nonfinite, out-of-range or inconsistent logging propensity."""


class NumericalFitError(_RunContext, ArithmeticError):
    """Rank deficiency, nonfinite fit or prediction, or undefined estimate."""


class ExperimentIncompleteError(_RunContext, RuntimeError):
    """Missing replication or row, unresolved anomaly or unfinished condition."""


class OutputCollisionError(_RunContext, FileExistsError):
    """Attempt to overwrite an existing finalized run."""


# --- context, conditional mean and reward moments (SPEC §5) ---------------------------


def _context_value_problem(context: np.ndarray) -> str | None:
    """First encoding or range violation of an ``(n, 3)`` float context, if any."""
    if not np.isfinite(context).all():
        return "context: values must be finite"
    c1 = context[:, 0]
    if not ((c1 >= C1_LOW) & (c1 <= C1_HIGH)).all():
        return "C1: values must lie in [0, 60]"
    for column in (1, 2):
        if not np.isin(context[:, column], (0.0, 1.0)).all():
            return f"{CONTEXT_COLUMNS[column]}: values must be 0 or 1"
    return None


def _require_ndarray(name: str, array: Any) -> None:
    # Exact ndarray only: subclasses (e.g. masked arrays) can hide values.
    if type(array) is not np.ndarray:
        raise SchemaError(f"{name}: must be a numpy.ndarray, got {type(array).__name__}")


def _require_context(context: Any) -> None:
    _require_ndarray("context", context)
    if context.ndim != 2 or context.shape[0] < 1 or context.shape[1] != 3:
        raise SchemaError(
            f"context: shape must be (n, 3) with n >= 1, got {context.shape}"
        )
    if context.dtype != np.float64:
        raise SchemaError(f"context: dtype must be float64, got {context.dtype}")
    problem = _context_value_problem(context)
    if problem:
        raise SchemaError(problem)


def _require_context_and_actions(context: Any, actions: Any) -> None:
    _require_context(context)
    _require_ndarray("actions", actions)
    if actions.shape != (context.shape[0],):
        raise SchemaError(
            f"actions: shape must be ({context.shape[0]},), got {actions.shape}"
        )
    if not np.issubdtype(actions.dtype, np.integer):
        raise SchemaError(f"actions: dtype must be integer, got {actions.dtype}")
    if not np.isin(actions, (0, 1)).all():
        raise SchemaError("actions: values must be 0 or 1")


def sample_context(rng: np.random.Generator, n: int) -> np.ndarray:
    """Draw ``n`` independent contexts as a float64 ``(n, 3)`` matrix ``[C1, C2, C3]``.

    ``rng`` must be the split's context stream, ``make_stream(..., "context")``, in a
    simulation; validation checks pass their own separately keyed generator. The draw
    order is part of replay: all ``n`` values of C1, then of C2, then of C3.
    """
    if not isinstance(rng, np.random.Generator):
        raise ProvenanceError(
            f"rng: must be a numpy.random.Generator, got {type(rng).__name__}"
        )
    if type(n) is not int or n < 1:
        raise SchemaError(f"n: must be a positive integer, got {n!r}")
    # Draw order below is frozen for replay.
    c1 = rng.uniform(C1_LOW, C1_HIGH, size=n)
    c2 = rng.random(n) < C2_PROBABILITY
    c3 = rng.random(n) < C3_PROBABILITY
    return np.column_stack([c1, c2, c3]).astype(np.float64)


def mu(context: np.ndarray, actions: np.ndarray) -> np.ndarray:
    """Exact conditional mean ``E[R | C, A]`` in minutes, row by row."""
    _require_context_and_actions(context, actions)
    c1, c2, c3 = context[:, 0], context[:, 1], context[:, 2]
    effect = MU_A + MU_A_C2 * c2 + MU_A_C3 * c3
    return MU_INTERCEPT + MU_C1 * c1 + MU_C2 * c2 + MU_C3 * c3 + actions * effect


class RewardMoments(NamedTuple):
    """Per-row moments and beta shapes of ``R = 60 * Beta(alpha, beta)``."""

    mean: np.ndarray
    variance: np.ndarray
    alpha: np.ndarray
    beta: np.ndarray

    @property
    def second_moment(self) -> np.ndarray:
        """``E[R^2 | C, A]`` in minutes squared."""
        return self.mean**2 + self.variance


def reward_moments(context: np.ndarray, actions: np.ndarray) -> RewardMoments:
    """Exact mean, variance and beta shapes of the reward given context and action."""
    mean = mu(context, actions)
    q = mean / REWARD_SCALE
    if not ((q > 0.0) & (q < 1.0)).all():
        raise SchemaError("reward mean: mu/60 must lie strictly inside (0, 1)")
    return RewardMoments(
        mean=mean,
        variance=mean * (REWARD_SCALE - mean) / (REWARD_KAPPA + 1.0),
        alpha=REWARD_KAPPA * q,
        beta=REWARD_KAPPA * (1.0 - q),
    )


# --- exact analytical population truth (SPEC §§9, 16.4) -------------------------------

TRUTH_POLICY_VERSION = "policy_v1"
TRUTH_METHOD = "analytic_exact"
TRUTH_COLUMNS: tuple[str, ...] = (
    "design_version",
    "policy",
    "policy_version",
    "true_value",
    "truth_method",
    "reference_mcse",
)
_TRUTH_TOLERANCE = 64 * np.finfo(np.float64).eps


def analytic_policy_value(policy_id: str) -> float:
    """Exact population value ``V = E_C[mu(C, pi(C))]`` in minutes (SPEC §9).

    Closed form from the frozen context law (``E[C1]=30``, ``E[C2]=E[C3]=0.5``,
    independent, ``C2^2=C2``). Uses no data, sample, seed or fitted model; the
    target actions are ``never=0``, ``always=1`` and ``available=C2`` (SPEC §7).
    """
    if type(policy_id) is not str or policy_id not in POLICY_IDS:
        raise SchemaError(
            f"policy_id: must be one of {list(POLICY_IDS)}, got {policy_id!r}"
        )
    e_c1 = (C1_LOW + C1_HIGH) / 2.0
    p2, p3 = C2_PROBABILITY, C3_PROBABILITY
    baseline = MU_INTERCEPT + MU_C1 * e_c1 + MU_C2 * p2 + MU_C3 * p3
    if policy_id == "never":
        effect = 0.0
    elif policy_id == "always":
        effect = MU_A + MU_A_C2 * p2 + MU_A_C3 * p3
    else:  # available: E[C2 * tau(C)] = p2*(A + A_C2) + A_C3*p2*p3
        effect = p2 * (MU_A + MU_A_C2) + MU_A_C3 * p2 * p3
    return float(baseline + effect)


@dataclass(frozen=True)
class TruthRecord:
    """One row of ``truths.csv`` (SPEC §16.4).

    ``reference_mcse=0`` is the mathematical reference uncertainty of an exact value,
    not an estimator standard error.
    """

    design_version: str
    policy: str
    policy_version: str
    true_value: float
    truth_method: str
    reference_mcse: float


def truth_table() -> tuple[TruthRecord, ...]:
    """The three ``design_v1`` truth rows, in registry order ``never, always, available``.

    Shared by every scenario, sample size and replication.
    """
    return tuple(
        TruthRecord(
            design_version=DESIGN_VERSION,
            policy=policy,
            policy_version=TRUTH_POLICY_VERSION,
            true_value=analytic_policy_value(policy),
            truth_method=TRUTH_METHOD,
            reference_mcse=0.0,
        )
        for policy in POLICY_IDS
    )


def validate_truth_table(records: Any) -> dict[str, float]:
    """Check a truth table against the exact analytical values; return ``policy -> V``.

    Rejects wrong row type or count, duplicate, missing or unknown policies, wrong
    design/policy version, method or reference MCSE, and any value that differs from
    :func:`analytic_policy_value` (for example swapped or sample-based truths). Row
    order is irrelevant.
    """
    if not isinstance(records, (tuple, list)) or not all(
        type(r) is TruthRecord for r in records
    ):
        raise SchemaError("truth table: must be a sequence of TruthRecord")
    policies = [r.policy for r in records]
    if len(records) != len(POLICY_IDS) or set(policies) != set(POLICY_IDS):
        raise SchemaError(
            f"truth table: needs exactly one row per policy {list(POLICY_IDS)}, "
            f"got {policies}"
        )
    values: dict[str, float] = {}
    for record in records:
        if (
            record.design_version != DESIGN_VERSION
            or record.policy_version != TRUTH_POLICY_VERSION
            or record.truth_method != TRUTH_METHOD
            or type(record.reference_mcse) is not float
            or record.reference_mcse != 0.0
        ):
            raise SchemaError(f"truth table: invalid metadata in {record}")
        expected = analytic_policy_value(record.policy)
        value = record.true_value
        if (
            type(value) is not float
            or not np.isfinite(value)
            or abs(value - expected) > _TRUTH_TOLERANCE * max(1.0, abs(expected))
        ):
            raise SchemaError(
                f"truth table: {record.policy!r} has true_value {value!r}, "
                f"exact value is {expected!r}"
            )
        values[record.policy] = value
    return values


def join_truth(policy_ids: Any, records: Any) -> np.ndarray:
    """Look up the exact truth for each policy ID, read-only float64, in input order.

    One-to-one by ``(design_version, policy)``; the table is validated first, so a
    conflicting or misassigned truth fails instead of joining.
    """
    values = validate_truth_table(records)
    if not isinstance(policy_ids, (tuple, list, np.ndarray)) or len(policy_ids) == 0:
        raise SchemaError("policy_ids: must be a nonempty sequence of policy IDs")
    unknown = sorted({str(p) for p in policy_ids if not isinstance(p, str) or p not in values})
    if unknown:
        raise SchemaError(f"policy_ids: unknown policies {unknown}")
    joined = np.array([values[p] for p in policy_ids], dtype=np.float64)
    return _frozen_copy(joined, np.float64)


# --- known logging policy (SPEC §6) ---------------------------------------------------


def _known_e1(context: np.ndarray, scenario: str) -> np.ndarray:
    """``e_s(1|C)`` of the known logger for an already validated context."""
    if scenario == "balanced":
        return np.full(context.shape[0], BALANCED_E1)
    return np.where(
        context[:, 1] == 1.0, UNEQUAL_E1_BY_C2[1], UNEQUAL_E1_BY_C2[0]
    )


def logging_probabilities(context: np.ndarray, scenario: str) -> np.ndarray:
    """Known logging probabilities, float64 ``(n, 2)``: ``[P(A=0|C), P(A=1|C)]``.

    ``balanced`` gives 0.5/0.5; ``unequal`` gives ``P(A=1|C)`` of 0.2 when ``C2=0``
    and 0.8 when ``C2=1``. Defining the unequal formula here does not enable a Level 3
    run: simulation streams exist only for scenarios enabled in the configuration.
    """
    _require_context(context)
    if type(scenario) is not str or scenario not in SCENARIO_CODES:
        raise SchemaError(
            f"scenario: must be one of {list(SCENARIO_CODES)}, got {scenario!r}"
        )
    e1 = _known_e1(context, scenario)
    probabilities = np.column_stack([1.0 - e1, e1])
    if not (
        np.isfinite(probabilities) & (probabilities > 0.0) & (probabilities < 1.0)
    ).all():
        raise PositivityError(
            "logging probabilities: both actions need probability in (0, 1)",
            scenario=scenario,
        )
    return probabilities


class ActionAssignment(NamedTuple):
    """Logged actions with the probabilities that generated them (read-only arrays)."""

    actions: np.ndarray
    probabilities: np.ndarray
    e_logged: np.ndarray

    @property
    def e1(self) -> np.ndarray:
        """``e_s(1|C)``: the vector used to draw the actions."""
        return self.probabilities[:, 1]


def assign_actions(
    rng: np.random.Generator, context: np.ndarray, scenario: str
) -> ActionAssignment:
    """Draw ``A ~ Bernoulli(e_s(1|C))`` and record the observed-action probability.

    ``rng`` must be the split's action stream, ``make_stream(..., "action")``, in a
    simulation. One uniform is drawn per row, in row order, and ``A=1`` when it is
    below ``e1``. ``e_logged = A*e1 + (1-A)*(1-e1)`` uses that same ``e1`` vector.
    """
    if not isinstance(rng, np.random.Generator):
        raise ProvenanceError(
            f"rng: must be a numpy.random.Generator, got {type(rng).__name__}"
        )
    probabilities = _frozen_copy(logging_probabilities(context, scenario), np.float64)
    e1 = probabilities[:, 1]
    actions = _frozen_copy(rng.random(e1.shape[0]) < e1, np.int8)
    e_logged = actions * e1 + (1 - actions) * (1.0 - e1)
    return ActionAssignment(
        actions=actions,
        probabilities=probabilities,
        e_logged=_frozen_copy(e_logged, np.float64),
    )


# --- observation batches --------------------------------------------------------------


def _frozen_copy(array: np.ndarray, dtype: type) -> np.ndarray:
    """Private copy backed by immutable bytes, so writing cannot be re-enabled."""
    data = array.astype(dtype).tobytes()
    return np.frombuffer(data, dtype=dtype).reshape(array.shape)


@dataclass(frozen=True, eq=False)
class _ObservationBatch:
    """Shared fields and validation. Instantiate a role-specific subclass.

    Arrays share one row order: position ``i`` of every array is the same decision.
    ``context`` has columns ``[C1, C2, C3]``. ``e1`` is ``e_s(1|C)`` and ``e_logged``
    is the probability of the action actually logged, ``e_s(A|C)``.
    """

    ROLE: ClassVar[str]

    experiment_id: str
    design_version: str
    logging_scenario: str
    n_train: int
    n_eval: int
    replication_id: int
    split_role: str
    split_id: str
    seed_lineage: tuple[StreamDescriptor, ...]
    row_id: np.ndarray
    context: np.ndarray
    A: np.ndarray
    e1: np.ndarray
    e_logged: np.ndarray
    R: np.ndarray

    def __post_init__(self) -> None:
        if type(self) not in (TrainingBatch, EvaluationBatch):
            raise ProvenanceError(
                f"batch must be exactly TrainingBatch or EvaluationBatch, "
                f"got {type(self).__name__}"
            )
        self._check_identity()
        self._check_lineage()
        self._check_arrays()
        self._check_values()
        self._check_propensities()
        for name, dtype in (
            ("row_id", np.int64),
            ("context", np.float64),
            ("A", np.int8),
            ("e1", np.float64),
            ("e_logged", np.float64),
            ("R", np.float64),
        ):
            object.__setattr__(self, name, _frozen_copy(getattr(self, name), dtype))

    @property
    def n(self) -> int:
        """Number of rows in this split (``n_train == n_eval``)."""
        return self.n_train

    @property
    def base_seed(self) -> int:
        return self.seed_lineage[0].base_seed

    def _error(self, kind: type, message: str) -> Exception:
        return kind(
            message,
            experiment_id=self.experiment_id,
            scenario=self.logging_scenario,
            n=self.n_train,
            b=self.replication_id,
            split_id=self.split_id,
        )

    def _check_identity(self) -> None:
        if type(self.experiment_id) is not str or not self.experiment_id.strip():
            raise self._error(SchemaError, "experiment_id: must be a nonempty string")
        if self.design_version != DESIGN_VERSION:
            raise self._error(
                ProvenanceError,
                f"design_version: must be {DESIGN_VERSION!r}, got {self.design_version!r}",
            )
        scenario = self.logging_scenario
        if type(scenario) is not str or scenario not in SCENARIO_CODES:
            raise self._error(
                SchemaError, f"logging_scenario: must be one of {list(SCENARIO_CODES)}"
            )
        for name in ("n_train", "n_eval"):
            value = getattr(self, name)
            if type(value) is not int or value < 1:
                raise self._error(
                    SchemaError, f"{name}: must be a positive integer, got {value!r}"
                )
        if self.n_train != self.n_eval:
            raise self._error(
                SchemaError, f"n_train {self.n_train} must equal n_eval {self.n_eval}"
            )
        b = self.replication_id
        if type(b) is not int or not 1 <= b <= FINAL_REPLICATIONS:
            raise self._error(
                SchemaError,
                f"replication_id: must be an integer in 1..{FINAL_REPLICATIONS}, got {b!r}",
            )
        if self.split_role != self.ROLE:
            raise self._error(
                ProvenanceError,
                f"split_role: {type(self).__name__} requires {self.ROLE!r}, "
                f"got {self.split_role!r}",
            )
        expected = (
            f"{DESIGN_VERSION}:{scenario}:n{self.n_train:04d}:b{b:04d}:{self.ROLE}"
        )
        if self.split_id != expected:
            raise self._error(ProvenanceError, f"split_id: expected {expected!r}")

    def _check_lineage(self) -> None:
        """Require the context, action and reward streams of exactly this split."""
        lineage = self.seed_lineage
        if (
            type(lineage) is not tuple
            or len(lineage) != len(STAGE_CODES)
            or not all(type(d) is StreamDescriptor for d in lineage)
        ):
            raise self._error(
                ProvenanceError, "seed_lineage: must be a tuple of 3 StreamDescriptor"
            )
        for stage, descriptor in zip(STAGE_CODES, lineage):
            try:
                restored = StreamDescriptor.from_dict(descriptor.to_dict())
            except (ConfigError, TypeError) as error:
                raise self._error(ProvenanceError, f"seed_lineage: {error}") from error
            observed = (
                restored.rng_mapping_version,
                restored.split_id,
                restored.scenario,
                restored.n,
                restored.replication_id,
                restored.role,
                restored.stage,
            )
            expected = (
                RNG_MAPPING_VERSION,
                self.split_id,
                self.logging_scenario,
                self.n_train,
                self.replication_id,
                self.ROLE,
                stage,
            )
            if restored != descriptor or observed != expected:
                raise self._error(
                    ProvenanceError,
                    f"seed_lineage: {stage!r} stream does not belong to this split",
                )
        if len({(d.base_seed, d.numpy_version) for d in lineage}) != 1:
            raise self._error(
                ProvenanceError, "seed_lineage: base_seed or NumPy version differs"
            )

    def _check_arrays(self) -> None:
        n = self.n_train
        for name in BATCH_COLUMNS:
            array = getattr(self, name)
            kind = PositivityError if name in ("e1", "e_logged") else SchemaError
            # Exact ndarray only: subclasses (e.g. masked arrays) can hide values.
            if type(array) is not np.ndarray:
                raise self._error(
                    kind, f"{name}: must be a numpy.ndarray, got {type(array).__name__}"
                )
            shape = (n, len(CONTEXT_COLUMNS)) if name == "context" else (n,)
            if array.shape != shape:
                raise self._error(
                    SchemaError, f"{name}: shape must be {shape}, got {array.shape}"
                )
            if name in ("row_id", "A"):
                if not np.issubdtype(array.dtype, np.integer):
                    raise self._error(
                        SchemaError, f"{name}: dtype must be integer, got {array.dtype}"
                    )
            elif array.dtype != np.float64:
                raise self._error(
                    kind, f"{name}: dtype must be float64, got {array.dtype}"
                )

    def _check_values(self) -> None:
        n = self.n_train
        if not np.array_equal(np.sort(self.row_id), np.arange(n)):
            raise self._error(
                SchemaError, f"row_id: must be unique and cover exactly 0..{n - 1}"
            )
        problem = _context_value_problem(self.context)
        if problem:
            raise self._error(SchemaError, problem)
        if not np.isin(self.A, (0, 1)).all():
            raise self._error(SchemaError, "A: values must be 0 or 1")
        if not np.isfinite(self.R).all():
            raise self._error(SchemaError, "R: values must be finite")
        if not ((self.R > 0.0) & (self.R < REWARD_SCALE)).all():
            raise self._error(SchemaError, "R: values must lie strictly inside (0, 60)")

    def _check_propensities(self) -> None:
        e1, e_logged = self.e1, self.e_logged
        if not (np.isfinite(e1) & (e1 > 0.0) & (e1 < 1.0)).all():
            raise self._error(PositivityError, "e1: values must be finite and in (0, 1)")
        if not (np.isfinite(e_logged) & (e_logged > 0.0) & (e_logged <= 1.0)).all():
            raise self._error(
                PositivityError, "e_logged: values must be finite and in (0, 1]"
            )
        if not np.array_equal(e1, _known_e1(self.context, self.logging_scenario)):
            raise self._error(
                PositivityError,
                f"e1: differs from the known {self.logging_scenario!r} logger",
            )
        observed = self.A * e1 + (1 - self.A) * (1.0 - e1)
        wrong = np.flatnonzero(np.abs(e_logged - observed) > _PROPENSITY_ATOL)
        if wrong.size:
            raise self._error(
                PositivityError,
                f"e_logged: must equal A*e1+(1-A)*(1-e1); {wrong.size} row(s) differ, "
                f"first at position {int(wrong[0])}",
            )

    def descriptor(self) -> dict[str, Any]:
        """JSON-ready batch metadata. Contains no observations."""
        arrays = set(BATCH_COLUMNS)
        record: dict[str, Any] = {
            f.name: getattr(self, f.name)
            for f in fields(self)
            if f.name not in arrays and f.name != "seed_lineage"
        }
        record["n_rows"] = self.n
        record["base_seed"] = self.base_seed
        record["seed_lineage"] = [d.to_dict() for d in self.seed_lineage]
        return record


class TrainingBatch(_ObservationBatch):
    """Nuisance-training split; the only batch type a model fit may accept."""

    ROLE: ClassVar[str] = "train"


class EvaluationBatch(_ObservationBatch):
    """Held-out evaluation split; never used for fitting."""

    ROLE: ClassVar[str] = "eval"


_BATCH_TYPES: dict[str, type[_ObservationBatch]] = {
    "train": TrainingBatch,
    "eval": EvaluationBatch,
}


def make_batch(
    config: ExperimentConfig,
    *,
    experiment_id: str,
    scenario: str,
    n: int,
    replication_id: int,
    role: str,
    columns: Mapping[str, np.ndarray],
) -> TrainingBatch | EvaluationBatch:
    """Build a batch for a planned split, deriving its identity from ``config``.

    The scenario, ``n`` and replication must be in the configured plan (otherwise
    :class:`ConfigError`), and the split ID and seed lineage follow ``streams_v1``.
    ``columns`` must hold exactly ``BATCH_COLUMNS``.
    """
    lineage = tuple(
        split_stream_descriptors(config, scenario, n, replication_id, role).values()
    )
    split = lineage[0].split_id
    if not isinstance(columns, Mapping) or set(columns) != set(BATCH_COLUMNS):
        found = sorted(map(str, columns)) if isinstance(columns, Mapping) else columns
        raise SchemaError(
            f"columns: must be exactly {list(BATCH_COLUMNS)}, got {found!r}",
            experiment_id=experiment_id,
            scenario=scenario,
            n=n,
            b=replication_id,
            split_id=split,
        )
    return _BATCH_TYPES[role](
        experiment_id=experiment_id,
        design_version=config.design_version,
        logging_scenario=scenario,
        n_train=n,
        n_eval=n,
        replication_id=replication_id,
        split_role=role,
        split_id=split,
        seed_lineage=lineage,
        **dict(columns),
    )


# --- provenance barriers --------------------------------------------------------------


def _require_batch(batch: Any, expected: type[_ObservationBatch]) -> None:
    if type(batch) is not expected:
        context = {}
        if isinstance(batch, _ObservationBatch):
            context = {
                "experiment_id": batch.experiment_id,
                "scenario": batch.logging_scenario,
                "n": batch.n,
                "b": batch.replication_id,
                "split_id": batch.split_id,
            }
        raise ProvenanceError(
            f"expected {expected.__name__}, got {type(batch).__name__}", **context
        )


def require_training_batch(batch: Any) -> TrainingBatch:
    """Return ``batch`` if it is a :class:`TrainingBatch`, else raise."""
    _require_batch(batch, TrainingBatch)
    return batch


def require_evaluation_batch(batch: Any) -> EvaluationBatch:
    """Return ``batch`` if it is an :class:`EvaluationBatch`, else raise."""
    _require_batch(batch, EvaluationBatch)
    return batch


def validate_split_pair(train: TrainingBatch, evaluation: EvaluationBatch) -> None:
    """Require a train/eval pair of one replication with distinct splits and data.

    These checks protect software wiring. Stochastic independence rests on the
    separate ``streams_v1`` keys, not on IDs or on the data differing.
    """
    require_training_batch(train)
    require_evaluation_batch(evaluation)
    context = {
        "experiment_id": train.experiment_id,
        "scenario": train.logging_scenario,
        "n": train.n,
        "b": train.replication_id,
        "split_id": evaluation.split_id,
    }
    for name in (
        "experiment_id",
        "design_version",
        "logging_scenario",
        "n_train",
        "n_eval",
        "replication_id",
        "base_seed",
    ):
        left, right = getattr(train, name), getattr(evaluation, name)
        if left != right:
            raise ProvenanceError(
                f"{name}: train has {left!r}, eval has {right!r}", **context
            )
    if train.split_id == evaluation.split_id:
        raise ProvenanceError("train and eval split IDs collide", **context)
    train_keys = {d.spawn_key for d in train.seed_lineage}
    if train_keys & {d.spawn_key for d in evaluation.seed_lineage}:
        raise ProvenanceError("train and eval share a random stream", **context)
    if np.array_equal(train.context, evaluation.context) and np.array_equal(
        train.R, evaluation.R
    ):
        raise ProvenanceError(
            "train and eval hold identical contexts and rewards", **context
        )


# --- scaled-beta rewards and complete batches (SPEC §§5, 12, 18.2) ---------------------


def draw_rewards(
    rng: np.random.Generator, context: np.ndarray, actions: np.ndarray
) -> np.ndarray:
    """Draw ``R = 60 * Beta(alpha, beta)`` row by row, read-only float64 ``(n,)``.

    ``rng`` must be the split's reward stream, ``make_stream(..., "reward")``, in a
    simulation. Shapes come from :func:`reward_moments`; inputs are validated before
    any random number is consumed. One ``rng.beta`` call is made, in row order. A draw
    that is nonfinite or outside ``(0, 60)`` raises :class:`SchemaError`; it is never
    clipped, replaced or redrawn.
    """
    if not isinstance(rng, np.random.Generator):
        raise ProvenanceError(
            f"rng: must be a numpy.random.Generator, got {type(rng).__name__}"
        )
    moments = reward_moments(context, actions)
    if not (
        np.isfinite(moments.alpha)
        & np.isfinite(moments.beta)
        & (moments.alpha > 0.0)
        & (moments.beta > 0.0)
    ).all():
        raise SchemaError("reward: beta shapes must be finite and positive")
    rewards = REWARD_SCALE * rng.beta(moments.alpha, moments.beta)
    if not np.isfinite(rewards).all():
        raise SchemaError("reward: nonfinite draw (no redraw is attempted)")
    outside = np.flatnonzero((rewards <= 0.0) | (rewards >= REWARD_SCALE))
    if outside.size:
        raise SchemaError(
            f"reward: {outside.size} draw(s) outside (0, 60), first at position "
            f"{int(outside[0])} (no clipping or redraw is attempted)"
        )
    return _frozen_copy(rewards, np.float64)


def simulate_batch(
    config: ExperimentConfig,
    scenario: str,
    n: int,
    replication_id: int,
    role: str,
    *,
    experiment_id: str,
) -> TrainingBatch | EvaluationBatch:
    """Generate one complete, validated split from its own three stage streams.

    Contexts, actions and rewards each come from a fresh generator built from that
    split's ``streams_v1`` key, so the same arguments replay identical data in the
    same software environment, and train and eval never share a stream. The split
    must be in the configured plan (otherwise :class:`ConfigError`). The batch is
    kept in memory only.
    """
    streams = split_stream_descriptors(config, scenario, n, replication_id, role)
    run_context = {
        "experiment_id": experiment_id,
        "scenario": scenario,
        "n": n,
        "b": replication_id,
        "split_id": streams["context"].split_id,
    }
    if type(experiment_id) is not str or not experiment_id.strip():
        raise SchemaError("experiment_id: must be a nonempty string", **run_context)
    try:
        context = sample_context(streams["context"].generator(), n)
        assignment = assign_actions(streams["action"].generator(), context, scenario)
        rewards = draw_rewards(streams["reward"].generator(), context, assignment.actions)
    except (SchemaError, PositivityError, ProvenanceError) as error:
        raise type(error)(str(error), **run_context) from error
    return make_batch(
        config,
        experiment_id=experiment_id,
        scenario=scenario,
        n=n,
        replication_id=replication_id,
        role=role,
        columns={
            "row_id": np.arange(n),
            "context": context,
            "A": assignment.actions,
            "e1": assignment.e1,
            "e_logged": assignment.e_logged,
            "R": rewards,
        },
    )
