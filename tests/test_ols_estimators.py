"""T10 OLS design and fit tests: TEST-010, TEST-011, TEST-022 (OLS portions).

Also covers the ``fit_ols(eval)`` rejection of TEST-013. Counterfactual prediction
(TEST-012) and IPW/DR (TEST-015-021) belong to T11-T13 and are not tested here.
Fixtures are hand-made arrays or one simulated train batch (noted where used).
"""

import dataclasses
import json
from pathlib import Path

import numpy as np
import pytest

from adaptivehealth import estimators
from adaptivehealth.config import load_config
from adaptivehealth.estimators import (
    CONDITION_WARNING_THRESHOLD,
    FULL_FEATURES,
    MODEL_TYPES,
    REDUCED_FEATURES,
    FittedOLS,
    _solve_ols,
    build_design,
    fit_ols,
)
from adaptivehealth.simulation import (
    NumericalFitError,
    ProvenanceError,
    SchemaError,
    make_batch,
    simulate_batch,
)

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "design_v1.json"
N = 500
EPS = np.finfo(np.float64).eps
# Frozen mean coefficients in full-design order (SPEC §5): noiseless R = mu.
BETA_FULL = np.array([10.0, 0.1, 4.0, 2.0, -2.0, 8.0, 2.0])
# Arbitrary reduced-model fixture coefficients keeping R inside (0, 60).
BETA_REDUCED = np.array([12.0, 0.1, 4.0, 2.0, 3.0])


@pytest.fixture(scope="module")
def config():
    return load_config(CONFIG_PATH, mode="final")


def _columns(n=N, c1=None, action=None, c3=None):
    """Valid balanced rows covering every (C2, C3, A) cell unless overridden."""
    index = np.arange(n)
    c2 = ((index // 2) % 2).astype(np.float64)
    if c3 is None:
        c3 = ((index // 4) % 2).astype(np.float64)
    if action is None:
        action = (index % 2).astype(np.int8)
    if c1 is None:
        c1 = np.linspace(0.0, 60.0, n)
    e1 = np.full(n, 0.5)
    return {
        "row_id": index.copy(),
        "context": np.column_stack([c1, c2, c3]).astype(np.float64),
        "A": action,
        "e1": e1,
        "e_logged": action * e1 + (1 - action) * (1.0 - e1),
        "R": 10.0 + (index % 17).astype(np.float64),
    }


def _train(config, columns, role="train"):
    return make_batch(
        config,
        experiment_id="fixture-exp",
        scenario="balanced",
        n=columns["row_id"].shape[0],
        replication_id=1,
        role=role,
        columns=columns,
    )


def _noiseless(config, model_type, beta, **overrides):
    columns = _columns(**overrides)
    design = build_design(columns["context"], columns["A"], model_type)
    columns["R"] = design @ beta
    return _train(config, columns), design @ beta


# --- TEST-010: exact ordered designs --------------------------------------------------

HAND_CONTEXT = np.array(
    [[0.0, 0.0, 0.0], [12.5, 1.0, 0.0], [60.0, 0.0, 1.0], [30.25, 1.0, 1.0], [7.0, 1.0, 1.0]]
)
HAND_ACTIONS = np.array([1, 1, 0, 1, 0], dtype=np.int8)
HAND_FULL = np.array(
    [
        # 1   C1    C2   C3   A   A_C2 A_C3
        [1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0],
        [1.0, 12.5, 1.0, 0.0, 1.0, 1.0, 0.0],
        [1.0, 60.0, 0.0, 1.0, 0.0, 0.0, 0.0],
        [1.0, 30.25, 1.0, 1.0, 1.0, 1.0, 1.0],
        [1.0, 7.0, 1.0, 1.0, 0.0, 0.0, 0.0],
    ]
)
HAND_REDUCED = np.array(
    [
        # 1   C1    C2   C3   A
        [1.0, 0.0, 0.0, 0.0, 1.0],
        [1.0, 12.5, 1.0, 0.0, 1.0],
        [1.0, 60.0, 0.0, 1.0, 0.0],
        [1.0, 30.25, 1.0, 1.0, 1.0],
        [1.0, 7.0, 1.0, 1.0, 0.0],
    ]
)


def test_feature_order_matches_frozen_config(config):
    assert MODEL_TYPES == ("full", "reduced")
    assert FULL_FEATURES == config.ols.full_features == ("1", "C1", "C2", "C3", "A", "A_C2", "A_C3")
    assert REDUCED_FEATURES == config.ols.reduced_features == ("1", "C1", "C2", "C3", "A")
    assert config.ols.solver == estimators.SOLVER == "numpy.linalg.lstsq"
    assert config.ols.rcond is None
    assert config.ols.model_version == estimators.MODEL_VERSION == "ols_v1"


@pytest.mark.parametrize(
    "model_type, expected", [("full", HAND_FULL), ("reduced", HAND_REDUCED)]
)
def test_design_equals_hand_written_matrix(model_type, expected):
    design = build_design(HAND_CONTEXT, HAND_ACTIONS, model_type)
    assert design.dtype == np.float64
    assert design.shape == expected.shape
    assert np.array_equal(design, expected)
    assert not design.flags.writeable


def test_reduced_omits_exactly_the_two_interactions():
    full = build_design(HAND_CONTEXT, HAND_ACTIONS, "full")
    reduced = build_design(HAND_CONTEXT, HAND_ACTIONS, "reduced")
    assert np.array_equal(reduced, full[:, :5])
    assert np.array_equal(full[:, 5], HAND_CONTEXT[:, 1] * HAND_ACTIONS)
    assert np.array_equal(full[:, 6], HAND_CONTEXT[:, 2] * HAND_ACTIONS)


def test_interactions_follow_the_supplied_actions():
    """Substituted actions give their own interaction columns (no stale columns)."""
    for value in (0, 1):
        actions = np.full(HAND_CONTEXT.shape[0], value, dtype=np.int64)
        design = build_design(HAND_CONTEXT, actions, "full")
        assert np.array_equal(design[:, 4], np.full(5, float(value)))
        assert np.array_equal(design[:, 5], value * HAND_CONTEXT[:, 1])
        assert np.array_equal(design[:, 6], value * HAND_CONTEXT[:, 2])


# --- TEST-011: noiseless recovery and rank-deficient failure --------------------------


@pytest.mark.parametrize(
    "model_type, beta", [("full", BETA_FULL), ("reduced", BETA_REDUCED)]
)
def test_noiseless_fit_recovers_coefficients(config, record_property, model_type, beta):
    train, truth = _noiseless(config, model_type, beta)
    fit = fit_ols(train, model_type)
    design = build_design(train.context, train.A, model_type)
    pred_error = float(np.max(np.abs(design @ fit.coefficients - truth)))
    coef_error = float(np.max(np.abs(fit.coefficients - beta)))
    record_property(
        "screen",
        f"TEST-011 noiseless {model_type}: rank={fit.numerical_rank}/{fit.p} "
        f"kappa={fit.condition_number:.6e} max|Xb_hat-Xb|={pred_error:.3e} "
        f"max|b_hat-b|={coef_error:.3e}",
    )
    assert fit.numerical_rank == fit.p == len(beta)
    assert pred_error <= 1e-10 * max(1.0, float(np.max(np.abs(truth))))
    # Well-conditioned fixture, so coefficient errors are also checked directly.
    assert fit.condition_number < 1e4 and not fit.conditioning_warning
    assert coef_error <= 1e-10 * max(1.0, float(np.max(np.abs(beta))))


@pytest.mark.parametrize(
    "label, overrides",
    [
        ("A always 0", {"action": np.zeros(N, dtype=np.int8)}),
        ("A always 1", {"action": np.ones(N, dtype=np.int8)}),
        ("C3 constant", {"c3": np.zeros(N)}),
        ("C1 constant", {"c1": np.full(N, 30.0)}),
        ("A equals C2", {"action": ((np.arange(N) // 2) % 2).astype(np.int8)}),
    ],
)
@pytest.mark.parametrize("model_type", MODEL_TYPES)
def test_rank_deficient_fit_fails_without_fallback(config, model_type, label, overrides):
    train = _train(config, _columns(**overrides))
    design = build_design(train.context, train.A, model_type)
    rank = np.linalg.matrix_rank(design)
    if label == "C3 constant" and model_type == "reduced":
        assert rank == 4  # C3 = 0 is an all-zero column
    assert rank < design.shape[1], label
    with pytest.raises(NumericalFitError, match="rank") as info:
        fit_ols(train, model_type)
    assert info.value.context["split_id"] == "design_v1:balanced:n0500:b0001:train"
    assert info.value.context["b"] == 1 and info.value.context["n"] == N


def test_solver_rejects_singular_hand_design():
    design = np.array(
        [[1.0, 1.0, 0.0, 0.0, 1.0], [1.0, 2.0, 0.0, 1.0, 1.0], [1.0, 3.0, 1.0, 0.0, 1.0],
         [1.0, 4.0, 1.0, 1.0, 1.0], [1.0, 5.0, 0.0, 0.0, 1.0], [1.0, 6.0, 1.0, 1.0, 1.0]]
    )  # A column equals the intercept
    with pytest.raises(NumericalFitError, match="rank 4 < p=5"):
        _solve_ols(design, np.arange(6.0), "reduced")


def test_ill_conditioned_full_rank_fit_is_flagged_not_failed(config, record_property):
    c1 = 30.0 + 1e-7 * np.linspace(-1.0, 1.0, N)
    train = _train(config, _columns(c1=c1))
    for model_type in MODEL_TYPES:
        fit = fit_ols(train, model_type)
        record_property(
            "screen",
            f"TEST-011 conditioning {model_type}: kappa={fit.condition_number:.6e} "
            f"threshold={CONDITION_WARNING_THRESHOLD:.6e} rank={fit.numerical_rank}",
        )
        assert fit.numerical_rank == fit.p
        assert fit.condition_number >= CONDITION_WARNING_THRESHOLD
        assert fit.conditioning_warning is True


def test_condition_threshold_is_eps_to_minus_half():
    assert CONDITION_WARNING_THRESHOLD == EPS**-0.5
    assert 6.7e7 < CONDITION_WARNING_THRESHOLD < 6.72e7


def test_simulated_train_fit_matches_independent_qr(config, record_property):
    """One simulated n=500, b=1 balanced train split; QR is an independent solver."""
    train = simulate_batch(config, "balanced", 500, 1, "train", experiment_id="t10-check")
    for model_type in MODEL_TYPES:
        fit = fit_ols(train, model_type)
        design = build_design(train.context, train.A, model_type)
        q, r = np.linalg.qr(design)
        expected = np.linalg.solve(r, q.T @ train.R)  # triangular R of X, not X'X
        np.testing.assert_allclose(fit.coefficients, expected, rtol=1e-10, atol=1e-10)
        singular = np.linalg.svd(design, compute_uv=False)
        np.testing.assert_allclose(fit.singular_values, singular, rtol=1e-12)
        assert np.isclose(fit.condition_number, singular[0] / singular[-1], rtol=1e-12)
        assert fit.numerical_rank == fit.p and not fit.conditioning_warning
        record_property(
            "screen",
            f"T10 simulated train n500 b1 {model_type}: rank={fit.numerical_rank} "
            f"kappa={fit.condition_number:.6f} coef="
            + "[" + ", ".join(f"{v:.6f}" for v in fit.coefficients) + "]",
        )


def test_fit_is_deterministic_and_records_lineage(config):
    train, _ = _noiseless(config, "full", BETA_FULL)
    first, second = fit_ols(train, "full"), fit_ols(train, "full")
    assert np.array_equal(first.coefficients, second.coefficients)
    record = json.loads(json.dumps(first.descriptor()))
    assert record["model_type"] == "full" and record["model_version"] == "ols_v1"
    assert record["feature_names"] == list(FULL_FEATURES)
    assert record["solver"] == "numpy.linalg.lstsq" and record["rcond"] is None
    assert record["numpy_version"] == np.__version__
    assert record["numerical_rank"] == 7 and len(record["singular_values"]) == 7
    assert record["fit_split_id"] == "design_v1:balanced:n0500:b0001:train"
    assert record["fit_split_role"] == "train"
    assert record["fit_replication_key"] == "fixture-exp:design_v1:balanced:n0500:b0001"
    assert [d["spawn_key"] for d in record["fit_seed_lineage"]] == [
        [100, 0, 500, 1, 0, stage] for stage in (0, 1, 2)
    ]


def test_fit_is_immutable(config):
    train, _ = _noiseless(config, "reduced", BETA_REDUCED)
    fit = fit_ols(train, "reduced")
    with pytest.raises(dataclasses.FrozenInstanceError):
        fit.coefficients = np.zeros(5)
    for name in ("coefficients", "singular_values"):
        with pytest.raises(ValueError):
            getattr(fit, name)[0] = 0.0
        with pytest.raises(ValueError):
            getattr(fit, name).setflags(write=True)


@pytest.mark.parametrize(
    "change",
    [
        {"numerical_rank": 6},
        {"feature_names": REDUCED_FEATURES},
        {"feature_names": ("1", "C1", "C2", "C3", "A", "A_C3", "A_C2")},
        {"coefficients": np.zeros(5)},
        {"coefficients": np.array([np.nan, 0, 0, 0, 0, 0, 0.0])},
        {"model_version": "ols_v2"},
        {"rcond": 1e-3},
        {"fit_split_role": "eval"},
        {"fit_split_id": "design_v1:balanced:n0500:b0001:eval"},
        {"condition_number": float("inf")},
    ],
)
def test_inconsistent_fit_objects_are_rejected(config, change):
    train, _ = _noiseless(config, "full", BETA_FULL)
    fit = fit_ols(train, "full")
    with pytest.raises(ProvenanceError):
        dataclasses.replace(fit, **change)


def test_fit_uses_only_train_rewards(config):
    """Changing train R changes the fit; the evaluation batch is never an input."""
    train, _ = _noiseless(config, "full", BETA_FULL)
    columns = _columns()
    columns["R"] = np.asarray(train.R) + 1.0
    shifted = fit_ols(_train(config, columns), "full")
    base = fit_ols(train, "full")
    np.testing.assert_allclose(
        shifted.coefficients - base.coefficients, [1.0, 0, 0, 0, 0, 0, 0], atol=1e-10
    )


# --- TEST-013 (fit portion) and TEST-022: typed rejection of malformed inputs ---------


def test_fit_rejects_evaluation_batch(config):
    evaluation = _train(config, _columns(), role="eval")
    with pytest.raises(ProvenanceError, match="expected TrainingBatch") as info:
        fit_ols(evaluation, "full")
    assert info.value.context["split_id"] == "design_v1:balanced:n0500:b0001:eval"


@pytest.mark.parametrize(
    "value", [None, {"context": 1}, (np.ones((3, 3)), np.ones(3)), np.ones((N, 7))]
)
def test_fit_rejects_non_batch_inputs(value):
    with pytest.raises(ProvenanceError):
        fit_ols(value, "full")


@pytest.mark.parametrize("model_type", ["ridge", "Full", "", None, 7, "dr_full"])
def test_unknown_model_type_is_rejected(config, model_type):
    with pytest.raises(SchemaError, match="model_type"):
        build_design(HAND_CONTEXT, HAND_ACTIONS, model_type)
    with pytest.raises(SchemaError, match="model_type") as info:
        fit_ols(_train(config, _columns()), model_type)
    assert info.value.context["split_id"].endswith(":train")


def _with(array, position, value):
    copy = array.copy()
    copy[position] = value
    return copy


@pytest.mark.parametrize(
    "context, actions",
    [
        (np.empty((0, 3)), np.empty(0, dtype=np.int8)),
        (HAND_CONTEXT[:, :2], HAND_ACTIONS),
        (np.column_stack([HAND_CONTEXT, HAND_CONTEXT[:, :1]]), HAND_ACTIONS),
        (HAND_CONTEXT[:, 0], HAND_ACTIONS),
        (HAND_CONTEXT, HAND_ACTIONS[:4]),
        (HAND_CONTEXT, HAND_ACTIONS.reshape(5, 1)),
        (HAND_CONTEXT, HAND_ACTIONS.astype(np.float64)),
        (HAND_CONTEXT, _with(HAND_ACTIONS, 0, 2)),
        (HAND_CONTEXT, _with(HAND_ACTIONS, 0, -1)),
        (_with(HAND_CONTEXT, (0, 0), np.nan), HAND_ACTIONS),
        (_with(HAND_CONTEXT, (1, 0), np.inf), HAND_ACTIONS),
        (_with(HAND_CONTEXT, (1, 1), 0.5), HAND_ACTIONS),
        (_with(HAND_CONTEXT, (1, 0), 61.0), HAND_ACTIONS),
        (HAND_CONTEXT.astype(np.float32), HAND_ACTIONS),
        (HAND_CONTEXT.tolist(), HAND_ACTIONS),
        (HAND_CONTEXT, HAND_ACTIONS.tolist()),
    ],
)
@pytest.mark.parametrize("model_type", MODEL_TYPES)
def test_malformed_design_inputs_are_rejected(context, actions, model_type):
    with pytest.raises(SchemaError):
        build_design(context, actions, model_type)


GOOD_FULL = build_design(HAND_CONTEXT, HAND_ACTIONS, "full")


@pytest.mark.parametrize(
    "model_type, design, response, message",
    [
        ("full", GOOD_FULL[:, :6].copy(), np.ones(5), "shape"),
        ("reduced", GOOD_FULL.copy(), np.ones(5), "shape"),
        ("full", GOOD_FULL[:, [1, 0, 2, 3, 4, 5, 6]].copy(), np.ones(5), "intercept"),
        ("full", GOOD_FULL.copy(), np.ones(4), "response"),
        ("full", GOOD_FULL.copy(), np.ones((5, 1)), "response"),
        ("full", GOOD_FULL.copy(), _with(np.ones(5), 2, np.nan), "finite"),
        ("full", _with(GOOD_FULL, (2, 1), np.inf), np.ones(5), "finite"),
        ("full", GOOD_FULL.astype(np.int64), np.ones(5), "float64"),
        ("full", GOOD_FULL[:0].copy(), np.ones(0), "shape"),
        ("full", GOOD_FULL.tolist(), np.ones(5), "ndarray"),
        ("full", GOOD_FULL[:, 0].copy(), np.ones(5), "2-D"),
    ],
)
def test_malformed_ols_designs_are_rejected(model_type, design, response, message):
    with pytest.raises(SchemaError, match=message):
        _solve_ols(design, response, model_type, experiment_id="x", b=3)


def test_no_inverse_or_penalized_solver_in_source():
    text = (ROOT / "src" / "adaptivehealth" / "estimators.py").read_text(encoding="utf-8")
    for token in ("linalg.inv(", "pinv(", "linalg.solve(", "ridge", ".std(", ".t @"):
        assert token not in text.lower(), token
    assert text.count("np.linalg.lstsq(") == 1 and "rcond=None" in text


@pytest.mark.parametrize("model_type,beta,expected", [
    ("full", BETA_FULL, [[10, 8], [15.25, 21.25], [18, 18], [19.025, 27.025], [16.7, 24.7]]),
    ("reduced", BETA_REDUCED, [[12, 15], [17.25, 20.25], [20, 23], [21.025, 24.025], [18.7, 21.7]]),
])
def test_t11_counterfactual_hand_values_and_policy_indexing(config, model_type, beta, expected):
    from adaptivehealth.estimators import predict_counterfactual
    from adaptivehealth.policies import policy_actions
    train, _ = _noiseless(config, model_type, beta)
    model = dataclasses.replace(fit_ols(train, model_type), coefficients=beta)
    columns = _columns()
    columns["context"][:5] = HAND_CONTEXT
    columns["A"][:5] = HAND_ACTIONS
    evaluation = _train(config, columns, role="eval")
    result = predict_counterfactual(model, evaluation)
    expected = np.array(expected)
    np.testing.assert_allclose(result.m_hat_by_action[:5], expected, rtol=0, atol=1e-12)
    np.testing.assert_allclose(result.observed[:5], [expected[i, a] for i, a in enumerate(HAND_ACTIONS)])
    for policy, actions in (("never", [0, 0, 0, 0, 0]), ("always", [1, 1, 1, 1, 1]),
                            ("available", [0, 1, 0, 1, 1])):
        np.testing.assert_allclose(result.by_policy[policy][:5], [expected[i, a] for i, a in enumerate(actions)])
    available = policy_actions("available", evaluation.context)
    design = build_design(evaluation.context, available, "full")
    np.testing.assert_array_equal(design[:, 6], evaluation.context[:, 1] * evaluation.context[:, 2])
    assert result.m_hat_by_action.shape == (N, 2)


@pytest.mark.parametrize("model_type", MODEL_TYPES)
def test_t11_no_clipping(config, model_type):
    from adaptivehealth.estimators import predict_counterfactual
    model = fit_ols(_train(config, _columns()), model_type)
    beta = np.zeros(model.p)
    beta[0], beta[4] = -10, 90
    model = dataclasses.replace(model, coefficients=beta)
    result = predict_counterfactual(model, _train(config, _columns(), role="eval"))
    np.testing.assert_array_equal(result.m_hat_by_action, np.tile([-10., 80.], (N, 1)))
    assert result.out_of_range_count == 2 * N


@pytest.fixture
def ipw_unequal(tmp_path):
    raw = json.loads(CONFIG_PATH.read_text())
    raw["level3_enabled"] = True
    path = tmp_path / "level3.json"
    path.write_text(json.dumps(raw))
    cfg = load_config(path, mode="final")
    c = _columns()
    c["context"][:, 1] = np.tile([0., 0., 1., 1.], N // 4)
    c["A"] = np.tile(np.array([0, 1, 0, 1], dtype=np.int8), N // 4)
    c["e1"] = np.where(c["context"][:, 1] == 1, .8, .2)
    c["e_logged"] = np.where(c["A"] == 1, c["e1"], 1 - c["e1"])
    c["R"] = np.tile([10., 20., 30., 40.], N // 4)
    return make_batch(cfg, experiment_id="ipw-fixture", scenario="unequal", n=N,
                      replication_id=1, role="eval", columns=c)


def test_t12_hand_unequal_and_hajek(ipw_unequal):
    from adaptivehealth.estimators import estimate_ipw
    target = np.tile(np.array([0, 1, 1, 0], dtype=np.int8), N // 4)
    # Four cells: weights [1.25, 5, 0, 0], scores [12.5, 100, 0, 0].
    assert estimate_ipw(ipw_unequal, target) == 28.125
    assert 112.5 / 6.25 == 18.0  # Hájek differs from 112.5 / 4.
    assert estimate_ipw(ipw_unequal, 1 - ipw_unequal.A) == 0.0
    assert estimate_ipw(ipw_unequal, ipw_unequal.A) == pytest.approx(78.125)


def test_t12_balanced_and_unclipped(config, ipw_unequal):
    from adaptivehealth.estimators import estimate_ipw
    balanced = _train(config, _columns(), role="eval")
    assert estimate_ipw(balanced, balanced.A) == pytest.approx(2 * balanced.R.mean())
    high = dataclasses.replace(ipw_unequal, R=np.full(N, 59.0))
    target = np.tile(np.array([1, 1, 0, 0], dtype=np.int8), N // 4)
    assert estimate_ipw(high, target) == 147.5


@pytest.mark.parametrize("bad", [0., -1., 1.01, np.nan, .5])
def test_t12_invalid_propensity_rejected_before_division(ipw_unequal, bad):
    from adaptivehealth.estimators import estimate_ipw
    from adaptivehealth.simulation import PositivityError
    # Bypass frozen storage solely to exercise the estimator boundary adversarially.
    corrupted = dataclasses.replace(ipw_unequal)
    values = corrupted.e_logged.copy()
    values[0] = bad
    object.__setattr__(corrupted, "e_logged", values)
    with pytest.raises(PositivityError):
        estimate_ipw(corrupted, corrupted.A)


@pytest.mark.parametrize("target", [np.zeros(N - 1, dtype=np.int8), np.full(N, 2, dtype=np.int8), np.zeros(N)])
def test_t12_invalid_target_rejected(ipw_unequal, target):
    from adaptivehealth.estimators import estimate_ipw
    with pytest.raises(SchemaError):
        estimate_ipw(ipw_unequal, target)


def test_t12_nan_reward_and_train_rejected(config, ipw_unequal):
    from adaptivehealth.estimators import estimate_ipw
    corrupted = dataclasses.replace(ipw_unequal)
    values = corrupted.R.copy()
    values[0] = np.nan
    object.__setattr__(corrupted, "R", values)
    with pytest.raises(SchemaError):
        estimate_ipw(corrupted, corrupted.A)
    with pytest.raises(ProvenanceError):
        estimate_ipw(_train(config, _columns()), ipw_unequal.A)


def _t13_model_for_unequal(tmp_path, model_type):
    raw = json.loads(CONFIG_PATH.read_text())
    raw['level3_enabled'] = True
    path = tmp_path / 'dr-config.json'
    path.write_text(json.dumps(raw))
    cfg = load_config(path, mode='final')
    train = simulate_batch(cfg, 'unequal', N, 1, 'train', experiment_id='ipw-fixture')
    return fit_ols(train, model_type)


@pytest.mark.parametrize('model_type', MODEL_TYPES)
def test_t13_hand_scores_and_out_of_range(ipw_unequal, tmp_path, model_type):
    from adaptivehealth.estimators import estimate_dr, predict_counterfactual
    model = _t13_model_for_unequal(tmp_path, model_type)
    beta = np.zeros(model.p)
    beta[0], beta[2], beta[4] = 8, 12, 4
    model = dataclasses.replace(model, coefficients=beta)
    context = ipw_unequal.context.copy()
    context[:, 0] = 0
    context[:, 2] = 0
    evaluation = dataclasses.replace(ipw_unequal, context=context)
    pred = predict_counterfactual(model, evaluation).m_hat_by_action
    target = np.tile(np.array([0, 1, 1, 0], dtype=np.int8), N // 4)
    # m0=[8,8,20,20], m1=[12,12,24,24]; e=[.8,.2,.2,.8].
    # Scores [8+1.25*(10-8), 12+5*(20-12), 24, 20].
    assert estimators.estimate_ipw(evaluation, target) == pytest.approx(28.125)
    assert estimate_dr(evaluation, target, model, pred) == pytest.approx(26.625)
    # Independent second target: IPW [0, 0, 150, 50]; DR [12, 8, 70, 44].
    target2 = 1 - target
    assert estimators.estimate_ipw(evaluation, target2) == pytest.approx(50.)
    assert estimate_dr(evaluation, target2, model, pred) == pytest.approx(33.5)
    beta[0], beta[2], beta[4] = -100, 0, 0
    model = dataclasses.replace(model, coefficients=beta)
    pred = predict_counterfactual(model, evaluation).m_hat_by_action
    # All mismatches leave the unmodified prediction -100.
    assert estimate_dr(evaluation, 1 - evaluation.A, model, pred) == -100


@pytest.mark.parametrize('model_type', MODEL_TYPES)
def test_t13_fitted_policies_and_rejections(config, model_type):
    from adaptivehealth.estimators import estimate_dr, predict_counterfactual
    from adaptivehealth.policies import POLICY_IDS, policy_actions
    train = simulate_batch(config, 'balanced', N, 1, 'train', experiment_id='dr-test')
    evaluation = simulate_batch(config, 'balanced', N, 1, 'eval', experiment_id='dr-test')
    model = fit_ols(train, model_type)
    pred = predict_counterfactual(model, evaluation).m_hat_by_action
    rows = np.arange(N)
    for policy in POLICY_IDS:
        target = policy_actions(policy, evaluation.context)
        expected = np.mean(pred[rows, target] + (evaluation.A == target) / evaluation.e_logged *
                           (evaluation.R - pred[rows, evaluation.A]))
        assert estimate_dr(evaluation, target, model, pred) == pytest.approx(expected)
        changed = dataclasses.replace(evaluation, R=60 - evaluation.R)
        assert estimate_dr(changed, target, model, pred) - expected == pytest.approx(
            np.mean((evaluation.A == target) / evaluation.e_logged * (changed.R - evaluation.R)))
        assert estimators.estimate_ipw(changed, target) - estimators.estimate_ipw(evaluation, target) == pytest.approx(
            np.mean((evaluation.A == target) / evaluation.e_logged * (changed.R - evaluation.R)))
    target = policy_actions('never', evaluation.context)
    for bad in (pred[:-1], np.full_like(pred, np.nan), pred + 1):
        with pytest.raises((SchemaError, ProvenanceError)):
            estimate_dr(evaluation, target, model, bad)
    with pytest.raises(ProvenanceError):
        estimate_dr(evaluation, target, object(), pred)
    other = simulate_batch(config, 'balanced', N, 2, 'eval', experiment_id='dr-test')
    with pytest.raises(ProvenanceError):
        estimate_dr(other, target, model, pred)
    with pytest.raises(SchemaError):
        estimate_dr(evaluation, np.full(N, 2, dtype=np.int8), model, pred)
    damaged = dataclasses.replace(evaluation)
    invalid = damaged.e_logged.copy()
    invalid[0] = 0
    object.__setattr__(damaged, 'e_logged', invalid)
    from adaptivehealth.simulation import PositivityError
    with pytest.raises(PositivityError):
        estimate_dr(damaged, target, model, pred)
