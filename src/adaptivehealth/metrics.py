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
    ExperimentIncompleteError,
    SchemaError,
    TruthRecord,
    analytic_policy_value,
    assign_actions,
    draw_rewards,
    reward_moments,
    sample_context,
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


# =====================================================================================
# T21 scientific screening (SPEC §18.4; TEST-003, TEST-005, TEST-007, TEST-048).
#
# Screens return machine-readable ``ScreenResult`` records whose status is derived only
# from the checks actually evaluated: ``fail`` if any exact/hard check failed, else
# ``review`` if any stochastic statistic fell outside its prespecified six-SE band,
# else ``pass``. A result with no evaluated checks cannot be constructed. Out-of-band
# stochastic statistics are anomalies requiring documented triage; they are never
# evidence of a bug by themselves, and never a reason to change seeds, thresholds or
# data. No ``resolution`` is ever written here: triage is recorded separately.
#
# Validation-only stream keys and the seed below are the ones fixed (before any run) by
# the existing seeded tests in tests/test_dgp.py and tests/test_policies_logging.py.
# Their 2-4 element spawn keys cannot equal any six-element primary-DGP (namespace
# 100) or bootstrap (namespace 200) key of SPEC §18.2.
# =====================================================================================

VALIDATION_N = 100_000
VALIDATION_SEED = 8302026
SIX_SE = 6.0  # SPEC §18.4 screening multiplier (engineering default, not tuned)
CONTEXT_SCREEN_KEY: tuple[int, ...] = (900, 3)
REWARD_SCREEN_KEYS: tuple[tuple[str, tuple[int, ...]], ...] = (
    ("context", (900, 5, 0)),
    ("action", (900, 5, 1)),
    ("reward", (900, 5, 2)),
)
REWARD_SCREEN_SCENARIO = "balanced"
ASSIGNMENT_SCREEN_NAMESPACE: tuple[int, int] = (900, 7)  # key = (900, 7, code, 0|1)

PASS, REVIEW, FAIL = "pass", "review", "fail"
_SCREEN_TEST_IDS = frozenset({"TEST-003", "TEST-005", "TEST-007", "TEST-048"})
_SCALAR_EPS = 64 * np.finfo(np.float64).eps

__all__ += [
    "VALIDATION_N",
    "VALIDATION_SEED",
    "SIX_SE",
    "CONTEXT_SCREEN_KEY",
    "REWARD_SCREEN_KEYS",
    "ScreenCheck",
    "ScreenResult",
    "screen_context",
    "screen_assignment",
    "screen_rewards",
    "screen_summaries",
    "run_context_screen",
    "run_assignment_screen",
    "run_reward_screen",
    "validation_entries",
    "flagged_checks",
    "require_no_hard_failure",
]


@dataclass(frozen=True)
class ScreenCheck:
    """One evaluated check. ``kind`` is ``exact`` (hard) or ``stochastic`` (six-SE)."""

    name: str
    kind: str
    status: str
    observed: float | None = None
    target: float | None = None
    bound: float | None = None
    detail: str = ""

    def describe(self) -> str:
        text = f"{self.name}: {self.status}"
        if self.observed is not None:
            diff = abs(self.observed - (self.target or 0.0))
            text += (
                f" observed={self.observed!r} target={self.target!r}"
                f" |diff|={diff!r} bound={self.bound!r}"
            )
        return text + (f" ({self.detail})" if self.detail else "")


@dataclass(frozen=True)
class ScreenResult:
    """All checks of one screen, with its seed and stream keys for replay."""

    test_id: str
    label: str
    seed: int | None
    stream_keys: tuple[tuple[str, tuple[int, ...]], ...]
    sample_size: int  # N validation rows (DGP screens) or B replications (TEST-048)
    checks: tuple[ScreenCheck, ...]
    note: str = ""

    def __post_init__(self) -> None:
        if self.test_id not in _SCREEN_TEST_IDS:
            raise SchemaError(f"screen: unknown test_id {self.test_id!r}")
        if self.seed is not None and type(self.seed) is not int:
            raise SchemaError("screen: seed must be a Python int or None")
        if not self.checks:
            raise SchemaError("screen: a result needs at least one evaluated check")
        for c in self.checks:
            if type(c) is not ScreenCheck or c.kind not in ("exact", "stochastic"):
                raise SchemaError(f"screen: malformed check {c!r}")
            if c.status not in (PASS, REVIEW, FAIL) or (c.kind == "exact" and c.status == REVIEW):
                raise SchemaError(f"screen: invalid status for check {c!r}")

    @property
    def status(self) -> str:
        statuses = {c.status for c in self.checks}
        return FAIL if FAIL in statuses else REVIEW if REVIEW in statuses else PASS

    def detail(self) -> str:
        head = (
            f"{self.label}; size={self.sample_size}; seed={self.seed}; "
            f"keys={dict(self.stream_keys)}; checks={len(self.checks)}"
        )
        body = "; ".join(c.describe() for c in self.checks)
        return f"{head}; {body}" + (f"; note: {self.note}" if self.note else "")

    def as_validation_entry(self) -> dict[str, Any]:
        """``validation.json`` test entry (SPEC §16.7); never carries a resolution."""
        return {
            "test_id": self.test_id,
            "kind": "stochastic",
            "status": self.status,
            "seed": self.seed,
            "detail": self.detail(),
        }


def _exact(name: str, ok: Any, detail: str = "") -> ScreenCheck:
    return ScreenCheck(name, "exact", PASS if bool(ok) else FAIL, detail=detail)


def _stochastic(name: str, observed: Any, target: float, bound: float) -> ScreenCheck:
    """``|observed - target| <= bound``; nonfinite statistic/bound is a hard failure."""
    obs, bnd = float(observed), float(bound)
    if not (math.isfinite(obs) and math.isfinite(bnd) and bnd > 0.0):
        return ScreenCheck(name, "stochastic", FAIL, obs, target, bnd, "nonfinite or undefined")
    status = PASS if abs(obs - target) <= bnd else REVIEW
    return ScreenCheck(name, "stochastic", status, obs, target, bnd)


def _validation_generator(spawn_key: tuple[int, ...]) -> np.random.Generator:
    sequence = np.random.SeedSequence(entropy=VALIDATION_SEED, spawn_key=spawn_key)
    return np.random.Generator(np.random.PCG64(sequence))


def _require_rows(name: str, array: Any, n: int | None, ndim: int) -> np.ndarray:
    if not isinstance(array, np.ndarray) or array.ndim != ndim:
        raise SchemaError(f"screen: {name} must be a {ndim}-D numpy array")
    if n is not None and array.shape[0] != n:
        raise SchemaError(f"screen: {name} has {array.shape[0]} rows, expected {n}")
    return array


def _context_array(context: Any) -> np.ndarray:
    context = _require_rows("context", context, None, 2)
    if context.shape[1] != 3 or context.shape[0] < 2:
        raise SchemaError("screen: context must have shape (n >= 2, 3)")
    return context.astype(np.float64, copy=False)


# --- TEST-003: context ----------------------------------------------------------------


def screen_context(
    context: np.ndarray,
    *,
    seed: int | None,
    stream_keys: tuple[tuple[str, tuple[int, ...]], ...],
    label: str = "context",
) -> ScreenResult:
    """TEST-003: exact support/encoding plus six-SE mean, variance and correlation screens.

    The ``var(C1)`` band is the extra engineering screen of the existing test:
    ``Var(sample variance) ~= (mu4 - sigma^4)/N = (162000 - 90000)/N``.
    """
    x = _context_array(context)
    n = x.shape[0]
    c1, c2, c3 = x.T
    checks = [
        _exact("finite", np.isfinite(x).all()),
        _exact("C1 in [0,60]", ((c1 >= 0.0) & (c1 <= 60.0)).all()),
        _exact("C2,C3 in {0,1}", np.isin(x[:, 1:], (0.0, 1.0)).all()),
    ]
    if any(c.status == FAIL for c in checks):
        return ScreenResult("TEST-003", label, seed, stream_keys, n, tuple(checks),
                            "stochastic screens not computed: exact check failed")
    with np.errstate(invalid="ignore", divide="ignore"):
        r = np.corrcoef(x, rowvar=False)
    binary = SIX_SE * math.sqrt(0.25 / n)
    corr = SIX_SE / math.sqrt(n)
    checks += [
        _stochastic("mean(C1)", c1.mean(), 30.0, SIX_SE * math.sqrt(300.0 / n)),
        _stochastic("var(C1)", c1.var(ddof=1), 300.0, SIX_SE * math.sqrt(72000.0 / n)),
        _stochastic("mean(C2)", c2.mean(), 0.5, binary),
        _stochastic("mean(C3)", c3.mean(), 0.5, binary),
        _stochastic("corr(C1,C2)", r[0, 1], 0.0, corr),
        _stochastic("corr(C1,C3)", r[0, 2], 0.0, corr),
        _stochastic("corr(C2,C3)", r[1, 2], 0.0, corr),
    ]
    return ScreenResult("TEST-003", label, seed, stream_keys, n, tuple(checks))


# --- TEST-007: logging assignment -----------------------------------------------------


def _expected_e1(c2: np.ndarray, scenario: str) -> np.ndarray:
    """Independent restatement of the frozen loggers (SPEC §6), not the production path."""
    if scenario == "balanced":
        return np.full(c2.shape[0], 0.5)
    return np.where(c2 == 1.0, 0.8, 0.2)


def screen_assignment(
    context: np.ndarray,
    actions: np.ndarray,
    e1: np.ndarray,
    e_logged: np.ndarray,
    scenario: str,
    *,
    seed: int | None,
    stream_keys: tuple[tuple[str, tuple[int, ...]], ...],
) -> ScreenResult:
    """TEST-007: exact e1/e_logged identities, per-group counts and ``|Z_A| <= 6``.

    Groups are overall, ``C2=0`` and ``C2=1`` for both scenarios (as in the existing
    seeded test); no observed action fraction is compared with an exact probability.
    """
    if type(scenario) is not str or scenario not in SCENARIO_ORDER:
        raise SchemaError(f"screen: unknown scenario {scenario!r}")
    x = _context_array(context)
    n = x.shape[0]
    a = _require_rows("actions", actions, n, 1)
    p = _require_rows("e1", e1, n, 1).astype(np.float64, copy=False)
    el = _require_rows("e_logged", e_logged, n, 1).astype(np.float64, copy=False)
    c2 = x[:, 1]
    checks = [
        _exact("C2 in {0,1}", np.isin(c2, (0.0, 1.0)).all()),
        _exact("A in {0,1}", np.isin(a, (0, 1)).all()),
    ]
    if any(c.status == FAIL for c in checks):
        return ScreenResult("TEST-007", scenario, seed, stream_keys, n, tuple(checks),
                            "remaining checks not computed: encoding check failed")
    checks += [
        _exact("e1 equals frozen logger", np.array_equal(p, _expected_e1(c2, scenario))),
        _exact("e_logged = e1 if A=1 else 1-e1",
               np.array_equal(el, np.where(a == 1, p, 1.0 - p))),
    ]
    if any(c.status == FAIL for c in checks):
        return ScreenResult("TEST-007", scenario, seed, stream_keys, n, tuple(checks),
                            "Z_A not computed: propensity identity failed")
    af = a.astype(np.float64)
    for name, group in (("overall", np.ones(n, bool)), ("C2=0", c2 == 0.0), ("C2=1", c2 == 1.0)):
        size, ones = int(group.sum()), int(a[group].sum())
        counts = _exact(f"{name} both actions present", 0 < ones < size,
                        f"N={size} A1={ones} A0={size - ones}")
        checks.append(counts)
        if counts.status == PASS:
            g = p[group]
            z = np.sum(af[group] - g) / math.sqrt(float(np.sum(g * (1.0 - g))))
            checks.append(_stochastic(f"{name} Z_A", z, 0.0, SIX_SE))
    return ScreenResult("TEST-007", scenario, seed, stream_keys, n, tuple(checks))


# --- TEST-005: rewards ----------------------------------------------------------------


def screen_rewards(
    context: np.ndarray,
    actions: np.ndarray,
    rewards: np.ndarray,
    *,
    seed: int | None,
    stream_keys: tuple[tuple[str, tuple[int, ...]], ...],
    label: str = REWARD_SCREEN_SCENARIO,
) -> ScreenResult:
    """TEST-005: exact ``0<R<60`` finiteness plus ``|Z_R|`` and second-moment screens.

    Overall and each ``(C2, C3, A)`` cell: ``Z_R = sum(R-mu)/sqrt(sum Var(R|C,A))`` and
    ``mean(U)/(sd(U)/sqrt(N_g))`` with ``U=(R-mu)^2-Var``, both screened at 6. A zero
    or undefined ``sd(U)`` or an empty cell is a hard failure (SPEC §18.4).
    """
    x = _context_array(context)
    n = x.shape[0]
    a = _require_rows("actions", actions, n, 1)
    r = _require_rows("rewards", rewards, n, 1).astype(np.float64, copy=False)
    checks = [
        _exact("R finite", np.isfinite(r).all()),
        _exact("0 < R < 60", ((r > 0.0) & (r < 60.0)).all()),
    ]
    if any(c.status == FAIL for c in checks):
        return ScreenResult("TEST-005", label, seed, stream_keys, n, tuple(checks),
                            "stochastic screens not computed: exact check failed")
    moments = reward_moments(x, a)  # validates context/actions; raises SchemaError
    groups = [("overall", np.ones(n, bool))] + [
        (f"C2={c2},C3={c3},A={act}", (x[:, 1] == c2) & (x[:, 2] == c3) & (a == act))
        for c2 in (0, 1) for c3 in (0, 1) for act in (0, 1)
    ]
    for name, group in groups:
        size = int(group.sum())
        checks.append(_exact(f"{name} N>=2", size >= 2, f"N={size}"))
        if size < 2:
            continue
        residual = r[group] - moments.mean[group]
        variance = moments.variance[group]
        checks.append(
            _stochastic(f"{name} Z_R", residual.sum() / math.sqrt(float(variance.sum())), 0.0, SIX_SE)
        )
        u = residual**2 - variance
        sd_u = float(u.std(ddof=1))
        nonzero = _exact(f"{name} sd(U)>0", math.isfinite(sd_u) and sd_u > 0.0, f"sd(U)={sd_u!r}")
        checks.append(nonzero)
        if nonzero.status == PASS:
            checks.append(
                _stochastic(f"{name} mean(U)/SE", u.mean() / (sd_u / math.sqrt(size)), 0.0, SIX_SE)
            )
    return ScreenResult("TEST-005", label, seed, stream_keys, n, tuple(checks))


# --- seeded validation-only runners (fixed keys; never re-seeded after a flag) --------


def run_context_screen() -> ScreenResult:
    """TEST-003 on N=100000 validation-only contexts, key ``(900, 3)``."""
    context = sample_context(_validation_generator(CONTEXT_SCREEN_KEY), VALIDATION_N)
    return screen_context(context, seed=VALIDATION_SEED,
                          stream_keys=(("context", CONTEXT_SCREEN_KEY),))


def run_assignment_screen(scenario: str) -> ScreenResult:
    """TEST-007 on N=100000 validation-only rows, keys ``(900, 7, code, 0|1)``."""
    if type(scenario) is not str or scenario not in SCENARIO_ORDER:
        raise SchemaError(f"screen: unknown scenario {scenario!r}")
    code = SCENARIO_ORDER.index(scenario)
    keys = (("context", (*ASSIGNMENT_SCREEN_NAMESPACE, code, 0)),
            ("action", (*ASSIGNMENT_SCREEN_NAMESPACE, code, 1)))
    context = sample_context(_validation_generator(keys[0][1]), VALIDATION_N)
    result = assign_actions(_validation_generator(keys[1][1]), context, scenario)
    return screen_assignment(context, result.actions, result.e1, result.e_logged, scenario,
                             seed=VALIDATION_SEED, stream_keys=keys)


def run_reward_screen() -> ScreenResult:
    """TEST-005 on N=100000 balanced validation-only rows, keys ``(900, 5, 0|1|2)``."""
    keys = dict(REWARD_SCREEN_KEYS)
    context = sample_context(_validation_generator(keys["context"]), VALIDATION_N)
    actions = assign_actions(_validation_generator(keys["action"]), context,
                             REWARD_SCREEN_SCENARIO).actions
    rewards = draw_rewards(_validation_generator(keys["reward"]), context, actions)
    return screen_rewards(context, actions, rewards, seed=VALIDATION_SEED,
                          stream_keys=REWARD_SCREEN_KEYS)


# --- TEST-048: summary bias and IPW sqrt(n) SD-scaling screens ------------------------


def _allclose(a: float, b: float) -> bool:
    """SPEC §18.4 sum-of-n criterion: ``|a-b| <= 1e-12 + 1e-12*|b|``."""
    return abs(a - b) <= 1e-12 + 1e-12 * abs(b)


def screen_summaries(
    summaries: Iterable[SummaryRecord],
    *,
    seed: int | None,
    final: bool = True,
) -> ScreenResult:
    """TEST-048 over one experiment's complete ``SummaryRecord`` set.

    Per cell: exact analytic ``true_value`` and internal-consistency checks
    (``sd=sqrt(var)``, ``mcse=sd/sqrt(B)``, ``rmse^2=bias^2+(B-1)/B*var``), then the
    six-MCSE bias screen ``|bias| <= 6*mcse_bias``. Per scenario and policy, for every
    pair of independent sizes ``n<m``: ``T=sqrt(n)*empirical_sd_ipw(n)`` and
    ``|T_n-T_m| <= 6*sqrt(T_n^2/[2(B-1)] + T_m^2/[2(B-1)])``. No monotonicity of SD
    or RMSE is required. ``mcse_bias=0`` or a zero scaling SE makes the screen
    undefined and is flagged ``review``. Scenarios are never pooled.

    ``final=True`` requires ``B=1000``, sizes exactly 500/1000/2000 per scenario and
    balanced alone or both scenarios. Structural defects raise ``SchemaError``.
    """
    rows = tuple(summaries)
    if not rows or any(type(s) is not SummaryRecord for s in rows):
        raise SchemaError("summaries: expected a non-empty sequence of SummaryRecord")
    if len({s.experiment_id for s in rows}) != 1:
        raise SchemaError("summaries: mixed experiment IDs are not permitted")
    for s in rows:
        if s.design_version != DESIGN_VERSION or s.policy_version != POLICY_VERSION:
            raise SchemaError(f"summaries: wrong design/policy version: {s}")
        if s.logging_scenario not in SCENARIO_ORDER or s.policy not in POLICY_IDS \
                or s.estimator not in ESTIMATOR_IDS:
            raise SchemaError(f"summaries: unknown scenario/policy/estimator: {s}")
        if not (_is_int(s.n_train) and _is_int(s.n_eval) and _is_int(s.replications)) \
                or s.n_train != s.n_eval or s.n_train <= 0 or s.replications < 2:
            raise SchemaError(f"summaries: invalid n or replications: {s}")
        values = (s.true_value, s.bias, s.empirical_variance, s.empirical_sd, s.rmse, s.mcse_bias)
        if not all(_is_finite_float(v) for v in values) or min(values[2:]) < 0.0:
            raise SchemaError(f"summaries: non-finite, non-float or negative metric: {s}")
    if len({s.replications for s in rows}) != 1:
        raise SchemaError("summaries: unequal replication counts")
    B = int(rows[0].replications)
    cells: dict[tuple[str, int, str, str], SummaryRecord] = {}
    for s in rows:
        key = (s.logging_scenario, int(s.n_eval), s.policy, s.estimator)
        if key in cells:
            raise SchemaError(f"summaries: duplicate cell {key}")
        cells[key] = s
    sizes: dict[str, set[int]] = defaultdict(set)
    for scen, n, _, _ in cells:
        sizes[scen].add(n)
    for scen, ns in sizes.items():
        for n in ns:
            if any((scen, n, p, e) not in cells for p in POLICY_IDS for e in ESTIMATOR_IDS):
                raise SchemaError(f"summaries: run ({scen}, n={n}) lacks one of the 9 cells")
    if final:
        if B != FINAL_REPLICATIONS:
            raise SchemaError(f"summaries: final screening requires B={FINAL_REPLICATIONS}, got {B}")
        if any(ns != set(FINAL_SIZES) for ns in sizes.values()):
            raise SchemaError(f"summaries: final screening requires sizes {FINAL_SIZES} per scenario")
        if set(sizes) not in ({"balanced"}, set(SCENARIO_ORDER)):
            raise SchemaError("summaries: final screening requires balanced alone or both scenarios")

    def order(k: tuple[str, int, str, str]) -> tuple[int, int, int, int]:
        return (SCENARIO_ORDER.index(k[0]), k[1], POLICY_IDS.index(k[2]), ESTIMATOR_IDS.index(k[3]))

    checks: list[ScreenCheck] = []
    for key in sorted(cells, key=order):
        s = cells[key]
        tag = f"{key[0]} n={key[1]} {key[2]}/{key[3]}"
        truth = analytic_policy_value(s.policy)
        checks.append(_exact(f"{tag} true_value analytic", s.true_value == truth,
                             f"recorded={s.true_value!r} analytic={truth!r}"))
        consistent = (
            _allclose(s.empirical_sd, math.sqrt(s.empirical_variance))
            and _allclose(s.mcse_bias, s.empirical_sd / math.sqrt(B))
            and _allclose(s.rmse**2, s.bias**2 + (B - 1) / B * s.empirical_variance)
        )
        checks.append(_exact(f"{tag} metric identities", consistent))
        if s.mcse_bias == 0.0:
            checks.append(ScreenCheck(f"{tag} bias/6MCSE", "stochastic", REVIEW, s.bias, 0.0, 0.0,
                                      "mcse_bias=0: screen undefined; degenerate errors"))
        else:
            checks.append(_stochastic(f"{tag} bias/6MCSE", s.bias, 0.0, SIX_SE * s.mcse_bias))
    for scen in sorted(sizes, key=SCENARIO_ORDER.index):
        ns = sorted(sizes[scen])
        for pol in POLICY_IDS:
            for i, n in enumerate(ns):
                for m in ns[i + 1:]:
                    t_n = math.sqrt(n) * cells[(scen, n, pol, "ipw")].empirical_sd
                    t_m = math.sqrt(m) * cells[(scen, m, pol, "ipw")].empirical_sd
                    se = math.sqrt(t_n**2 / (2 * (B - 1)) + t_m**2 / (2 * (B - 1)))
                    name = f"{scen} {pol} ipw sqrt(n)SD T_{n}-T_{m}"
                    if se == 0.0:
                        checks.append(ScreenCheck(name, "stochastic", REVIEW, t_n - t_m, 0.0, 0.0,
                                                  "zero SE: screen undefined"))
                    else:
                        checks.append(_stochastic(name, t_n - t_m, 0.0, SIX_SE * se))
    note = "" if any(len(ns) > 1 for ns in sizes.values()) else \
        "IPW scaling screen not computed: fewer than two independent sizes"
    return ScreenResult("TEST-048", rows[0].experiment_id, seed, (), B, tuple(checks), note)


# --- aggregation for validation.json (TEST-035) ----------------------------------------


def _results(results: Iterable[ScreenResult]) -> tuple[ScreenResult, ...]:
    out = tuple(results)
    if not out or any(type(r) is not ScreenResult for r in out):
        raise SchemaError("screen: expected a non-empty sequence of ScreenResult")
    return out


def validation_entries(results: Iterable[ScreenResult]) -> list[dict[str, Any]]:
    """One ``validation.json`` entry per result; statuses are never upgraded."""
    return [r.as_validation_entry() for r in _results(results)]


def flagged_checks(results: Iterable[ScreenResult]) -> tuple[tuple[str, str, str, str], ...]:
    """Every ``review``/``fail`` check as ``(test_id, label, check, status)``; none hidden."""
    return tuple(
        (r.test_id, r.label, c.name, c.status)
        for r in _results(results) for c in r.checks if c.status != PASS
    )


def require_no_hard_failure(results: Iterable[ScreenResult]) -> None:
    """Abort on any hard-failed check; ``review`` flags still need recorded triage."""
    failed = [f for f in flagged_checks(results) if f[3] == FAIL]
    if failed:
        raise ExperimentIncompleteError(f"screening hard failures: {failed}")
