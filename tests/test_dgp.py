"""DGP tests: TEST-002 (mean), TEST-003 (context screen), TEST-004 (moments) from T05;
TEST-005 (scaled-beta reward draws and N=100000 reward screen) from T07;
TEST-009 (exact truth) and the truth-join subset of TEST-030 from T09.
"""

import dataclasses
import inspect
from pathlib import Path

import numpy as np
import pytest

from adaptivehealth import simulation
from adaptivehealth.config import load_config, make_stream
from adaptivehealth.simulation import (
    ProvenanceError,
    RewardMoments,
    SchemaError,
    assign_actions,
    draw_rewards,
    mu,
    reward_moments,
    sample_context,
)

CONFIG_PATH = Path(__file__).resolve().parents[1] / "config" / "design_v1.json"

# Hand-computed from SPEC §5: (C2, C3, A) -> mu at C1 = 0, 30 and 60 minutes.
HAND_C1 = (0.0, 30.0, 60.0)
HAND_MU = {
    (0, 0, 0): (10.0, 13.0, 16.0),
    (0, 0, 1): (8.0, 11.0, 14.0),
    (0, 1, 0): (12.0, 15.0, 18.0),
    (0, 1, 1): (12.0, 15.0, 18.0),
    (1, 0, 0): (14.0, 17.0, 20.0),
    (1, 0, 1): (20.0, 23.0, 26.0),
    (1, 1, 0): (16.0, 19.0, 22.0),
    (1, 1, 1): (24.0, 27.0, 30.0),
}
HAND_EFFECT = {(0, 0): -2.0, (0, 1): 0.0, (1, 0): 6.0, (1, 1): 8.0}

# Hand-computed from SPEC §5: mu -> (variance, alpha, beta).
HAND_MOMENTS = {
    8: ((0, 0, 1, 0.0), (416 / 21, 8 / 3, 52 / 3)),
    10: ((0, 0, 0, 0.0), (500 / 21, 10 / 3, 50 / 3)),
    15: ((0, 1, 0, 30.0), (675 / 21, 5.0, 15.0)),
    27: ((1, 1, 1, 30.0), (891 / 21, 9.0, 11.0)),
    30: ((1, 1, 1, 60.0), (900 / 21, 10.0, 10.0)),
}


def _close(observed, expected):
    """SPEC §18.4 scalar tolerance, elementwise."""
    observed = np.asarray(observed, dtype=np.float64)
    expected = np.broadcast_to(np.asarray(expected, dtype=np.float64), observed.shape)
    scale = np.maximum(1.0, np.maximum(np.abs(observed), np.abs(expected)))
    assert (np.abs(observed - expected) <= 64 * np.finfo(np.float64).eps * scale).all()


def _hand_rows():
    rows, actions, expected = [], [], []
    for (c2, c3, a), values in HAND_MU.items():
        for c1, value in zip(HAND_C1, values):
            rows.append((c1, c2, c3))
            actions.append(a)
            expected.append(value)
    return np.array(rows, dtype=np.float64), np.array(actions), np.array(expected)


def _grid():
    c1 = np.linspace(0.0, 60.0, 601)
    rows = [(x, c2, c3, a) for x in c1 for c2 in (0, 1) for c3 in (0, 1) for a in (0, 1)]
    table = np.array(rows, dtype=np.float64)
    return table[:, :3].copy(), table[:, 3].astype(np.int8)


# --- TEST-002: conditional mean ------------------------------------------------------


def test_frozen_constants_match_config():
    config = load_config(CONFIG_PATH, mode="final")
    context, reward = config.context, config.reward
    assert (simulation.C1_LOW, simulation.C1_HIGH) == (context.c1.low, context.c1.high)
    assert simulation.C2_PROBABILITY == context.c2.p
    assert simulation.C3_PROBABILITY == context.c3.p
    observed = {
        name: getattr(
            simulation, "MU_INTERCEPT" if name == "intercept" else f"MU_{name}"
        )
        for name in dataclasses.asdict(reward.mean_coefficients)
    }
    assert observed == dataclasses.asdict(reward.mean_coefficients)
    assert simulation.REWARD_SCALE == reward.scale
    assert simulation.REWARD_KAPPA == reward.kappa


def test_conditional_mean_hand_table():
    context, actions, expected = _hand_rows()
    result = mu(context, actions)
    assert result.shape == (24,) and result.dtype == np.float64
    _close(result, expected)


@pytest.mark.parametrize("cell, effect", HAND_EFFECT.items())
def test_treatment_effect_cells_do_not_depend_on_c1(cell, effect):
    n = 121
    context = np.column_stack(
        [np.linspace(0.0, 60.0, n), np.full(n, cell[0]), np.full(n, cell[1])]
    )
    difference = mu(context, np.ones(n, np.int8)) - mu(context, np.zeros(n, np.int8))
    _close(difference, effect)


def test_mean_bounds_are_8_and_30():
    context, actions = _grid()
    result = mu(context, actions)
    _close([result.min(), result.max()], [8.0, 30.0])


def test_non_integer_c1_uses_exact_affine_form():
    context = np.array([[12.34, 1.0, 0.0], [47.5, 0.0, 1.0]])
    _close(mu(context, np.array([1, 0])), [10 + 1.234 + 4 + 6, 10 + 4.75 + 2])


# --- TEST-004: beta shapes and moments ----------------------------------------------


@pytest.mark.parametrize("mean", HAND_MOMENTS)
def test_moment_hand_values(mean):
    (c2, c3, action, c1), (variance, alpha, beta) = HAND_MOMENTS[mean]
    moments = reward_moments(np.array([[c1, c2, c3]], np.float64), np.array([action]))
    _close(moments.mean, mean)
    _close(moments.variance, variance)
    _close(moments.alpha, alpha)
    _close(moments.beta, beta)
    _close(moments.second_moment, mean**2 + variance)


def test_moment_identities_from_beta_shapes_on_full_range():
    context, actions = _grid()
    moments = reward_moments(context, actions)
    assert isinstance(moments, RewardMoments) and len(moments) == 4
    mean, variance, alpha, beta = moments
    for array in (*moments, moments.second_moment):
        assert array.shape == actions.shape and array.dtype == np.float64
        assert np.isfinite(array).all()
    assert (alpha > 0).all() and (beta > 0).all()
    assert ((mean / 60 > 0) & (mean / 60 < 1)).all()
    total = alpha + beta
    _close(mean, mu(context, actions))
    # Textbook Beta(alpha, beta) moments, scaled by 60.
    _close(total, 20.0)
    _close(60 * alpha / total, mean)
    _close(3600 * alpha * beta / (total**2 * (total + 1)), variance)
    _close(3600 * alpha * (alpha + 1) / (total * (total + 1)), moments.second_moment)
    _close(variance, mean * (60 - mean) / 21)


def test_invalid_beta_shapes_are_rejected(monkeypatch):
    monkeypatch.setattr(simulation, "REWARD_SCALE", 20.0)
    with pytest.raises(SchemaError, match="strictly inside"):
        reward_moments(np.array([[60.0, 1.0, 1.0]]), np.array([1]))


# --- purity and input validation -----------------------------------------------------


def test_mean_and_moments_are_pure():
    context, actions = _grid()
    before = context.copy(), actions.copy()
    np.random.seed(5)
    state = np.random.get_state()
    first, second = reward_moments(context, actions), reward_moments(context, actions)
    assert all(np.array_equal(a, b) for a, b in zip(first, second))
    assert np.array_equal(context, before[0]) and np.array_equal(actions, before[1])
    after = np.random.get_state()
    assert np.array_equal(state[1], after[1]) and state[2:] == after[2:]
    for function in (mu, reward_moments):
        assert list(inspect.signature(function).parameters) == ["context", "actions"]


def test_row_order_is_preserved():
    context, actions, expected = _hand_rows()
    order = np.arange(len(actions))[::-1]
    _close(mu(context[order], actions[order]), expected[order])


GOOD_CONTEXT = np.array([[1.0, 0.0, 1.0], [2.0, 1.0, 0.0]])
GOOD_ACTIONS = np.array([0, 1])


def _with(position, value):
    context = GOOD_CONTEXT.copy()
    context[position] = value
    return context


@pytest.mark.parametrize("function", [mu, reward_moments])
@pytest.mark.parametrize(
    "context, actions",
    [
        pytest.param(GOOD_CONTEXT.tolist(), GOOD_ACTIONS, id="context-list"),
        pytest.param(GOOD_CONTEXT, [0, 1], id="actions-list"),
        pytest.param(np.ma.masked_array(GOOD_CONTEXT), GOOD_ACTIONS, id="masked"),
        pytest.param(GOOD_CONTEXT[0], GOOD_ACTIONS, id="context-1d"),
        pytest.param(GOOD_CONTEXT[:, :2], GOOD_ACTIONS, id="two-columns"),
        pytest.param(GOOD_CONTEXT[:0], GOOD_ACTIONS[:0], id="empty"),
        pytest.param(GOOD_CONTEXT, GOOD_ACTIONS[:1], id="short-actions"),
        pytest.param(GOOD_CONTEXT, GOOD_ACTIONS[:, None], id="column-actions"),
        pytest.param(GOOD_CONTEXT.astype(np.float32), GOOD_ACTIONS, id="float32"),
        pytest.param(GOOD_CONTEXT.astype(np.int64), GOOD_ACTIONS, id="int-context"),
        pytest.param(GOOD_CONTEXT, GOOD_ACTIONS.astype(float), id="float-actions"),
        pytest.param(GOOD_CONTEXT, GOOD_ACTIONS.astype(bool), id="bool-actions"),
        pytest.param(GOOD_CONTEXT, np.array([0, 2]), id="action-2"),
        pytest.param(GOOD_CONTEXT, np.array([-1, 1]), id="action-negative"),
        pytest.param(_with((0, 0), -0.001), GOOD_ACTIONS, id="c1-low"),
        pytest.param(_with((0, 0), 60.001), GOOD_ACTIONS, id="c1-high"),
        pytest.param(_with((0, 0), np.nan), GOOD_ACTIONS, id="c1-nan"),
        pytest.param(_with((1, 1), 0.5), GOOD_ACTIONS, id="c2-fraction"),
        pytest.param(_with((1, 2), 2.0), GOOD_ACTIONS, id="c3-two"),
        pytest.param(_with((1, 2), np.inf), GOOD_ACTIONS, id="c3-inf"),
    ],
)
def test_invalid_inputs_are_rejected(function, context, actions):
    with pytest.raises(SchemaError):
        function(context, actions)


# --- context sampling ----------------------------------------------------------------


@pytest.fixture(scope="module")
def config():
    return load_config(CONFIG_PATH, mode="final")


def _context_stream(config, role="train", b=1):
    return make_stream(config, "balanced", 500, b, role, "context")


def test_sample_context_shape_encoding_and_replay(config):
    first = sample_context(_context_stream(config), 500)
    assert first.shape == (500, 3) and first.dtype == np.float64
    assert ((first[:, 0] >= 0) & (first[:, 0] <= 60)).all()
    assert set(np.unique(first[:, 1])) == {0.0, 1.0} == set(np.unique(first[:, 2]))
    assert len(np.unique(first[:, 0])) == 500  # continuous, not rounded
    assert np.array_equal(first, sample_context(_context_stream(config), 500))
    for other in (_context_stream(config, "eval"), _context_stream(config, b=2)):
        assert not np.array_equal(first, sample_context(other, 500))
    assert mu(first, np.zeros(500, np.int8)).shape == (500,)


def test_sample_context_uses_only_the_given_stream_in_documented_order(config):
    np.random.seed(11)
    state = np.random.get_state()
    rng = _context_stream(config)
    result = sample_context(rng, 500)
    reference = _context_stream(config)
    assert np.array_equal(result[:, 0], reference.uniform(0.0, 60.0, 500))
    assert np.array_equal(result[:, 1], reference.random(500) < 0.5)
    assert np.array_equal(result[:, 2], reference.random(500) < 0.5)
    assert rng.bit_generator.state == reference.bit_generator.state
    after = np.random.get_state()
    assert np.array_equal(state[1], after[1]) and state[2:] == after[2:]


@pytest.mark.parametrize("n", [0, -1, 1.0, True, None])
def test_sample_context_rejects_bad_n(config, n):
    with pytest.raises(SchemaError, match="n:"):
        sample_context(_context_stream(config), n)


@pytest.mark.parametrize(
    "rng", [None, 8302026, np.random, np.random.RandomState(1), np.random.PCG64(1)]
)
def test_sample_context_requires_a_generator(rng):
    with pytest.raises(ProvenanceError, match="Generator"):
        sample_context(rng, 10)


# --- TEST-003: prespecified stochastic context screen (SPEC §18.4) -------------------

VALIDATION_N = 100_000
VALIDATION_SEED = 8302026
# Validation-only key: two elements, so it cannot equal any six-element DGP or
# bootstrap key of SPEC §18.2. Fixed before the first run; never changed after a flag.
VALIDATION_SPAWN_KEY = (900, 3)


def _validation_context():
    sequence = np.random.SeedSequence(
        entropy=VALIDATION_SEED, spawn_key=VALIDATION_SPAWN_KEY
    )
    rng = np.random.Generator(np.random.PCG64(sequence))
    return sample_context(rng, VALIDATION_N)


def test_context_stochastic_screen(record_property):
    n = VALIDATION_N
    context = _validation_context()
    c1, c2, c3 = context.T
    assert context.shape == (n, 3) and np.isfinite(context).all()
    assert ((c1 >= 0) & (c1 <= 60)).all()
    assert np.isin(context[:, 1:], (0.0, 1.0)).all()
    correlation = np.corrcoef(context, rowvar=False)
    binary_bound = 6 * np.sqrt(0.25 / n)
    correlation_bound = 6 / np.sqrt(n)
    # (name, observed, target, bound). The C1 variance bound is an extra engineering
    # screen (SPEC gives the target 300 but no threshold): six standard errors with
    # Var(sample variance) ~= (mu4 - sigma^4)/N = (162000 - 90000)/N.
    screens = [
        ("mean(C1)", c1.mean(), 30.0, 6 * np.sqrt(300 / n)),
        ("var(C1)", c1.var(ddof=1), 300.0, 6 * np.sqrt(72000 / n)),
        ("mean(C2)", c2.mean(), 0.5, binary_bound),
        ("mean(C3)", c3.mean(), 0.5, binary_bound),
        ("corr(C1,C2)", correlation[0, 1], 0.0, correlation_bound),
        ("corr(C1,C3)", correlation[0, 2], 0.0, correlation_bound),
        ("corr(C2,C3)", correlation[1, 2], 0.0, correlation_bound),
    ]
    record_property(
        "screen",
        f"TEST-003 N={n} seed={VALIDATION_SEED} spawn_key={VALIDATION_SPAWN_KEY} "
        f"min(C1)={c1.min():.8f} max(C1)={c1.max():.8f}",
    )
    flagged = []
    for name, observed, target, bound in screens:
        status = "PASS" if abs(observed - target) <= bound else "REVIEW"
        record_property(
            "screen",
            f"TEST-003 {name}: observed={observed:.8f} target={target} "
            f"|diff|={abs(observed - target):.8f} bound={bound:.8f} {status}",
        )
        if status != "PASS":
            flagged.append(name)
    assert not flagged, f"stochastic flags requiring documented review: {flagged}"


# --- T07: scaled-beta reward draws ---------------------------------------------------


def _generator(*spawn_key):
    sequence = np.random.SeedSequence(entropy=VALIDATION_SEED, spawn_key=spawn_key)
    return np.random.Generator(np.random.PCG64(sequence))


class _FixedBeta(np.random.Generator):
    """Generator whose beta draws are prescribed; records every call."""

    def __init__(self, values):
        super().__init__(np.random.PCG64(0))
        self.values = np.asarray(values, dtype=np.float64)
        self.calls = []

    def beta(self, a, b, size=None):
        self.calls.append((np.array(a), np.array(b)))
        return self.values.copy()


def test_rewards_use_frozen_shapes_in_row_order():
    context, actions, _ = _hand_rows()
    rng = _FixedBeta(np.linspace(0.1, 0.9, len(actions)))
    rewards = draw_rewards(rng, context, actions)
    moments = reward_moments(context, actions)
    assert len(rng.calls) == 1
    alpha, beta = rng.calls[0]
    assert np.array_equal(alpha, moments.alpha) and np.array_equal(beta, moments.beta)
    assert np.array_equal(rewards, 60.0 * rng.values)
    assert rewards.dtype == np.float64 and not rewards.flags.writeable


def test_rewards_match_independent_beta_draws_and_replay():
    context = sample_context(_generator(900, 5, 9), 2000)
    actions = (np.arange(2000) % 2).astype(np.int8)
    first = draw_rewards(_generator(900, 5, 10), context, actions)
    again = draw_rewards(_generator(900, 5, 10), context, actions)
    mean = 10 + 0.1 * context[:, 0] + 4 * context[:, 1] + 2 * context[:, 2]
    mean = mean + actions * (-2 + 8 * context[:, 1] + 2 * context[:, 2])
    reference = 60 * _generator(900, 5, 10).beta(20 * mean / 60, 20 * (1 - mean / 60))
    assert np.array_equal(first, again)
    np.testing.assert_allclose(first, reference, rtol=1e-12, atol=1e-12)
    assert ((first > 0) & (first < 60)).all() and np.isfinite(first).all()
    assert len(np.unique(first)) == 2000  # continuous: no rounding or point mass
    assert not np.array_equal(first, mu(context, actions))  # a draw, not the mean


@pytest.mark.parametrize(
    "value, message",
    [(0.0, "outside"), (1.0, "outside"), (-0.1, "outside"), (np.nan, "nonfinite"),
     (np.inf, "nonfinite")],
)
def test_invalid_draws_fail_without_clipping_or_redraw(value, message):
    context, actions, _ = _hand_rows()
    values = np.full(len(actions), 0.5)
    values[5] = value
    rng = _FixedBeta(values)
    with pytest.raises(SchemaError, match=message):
        draw_rewards(rng, context, actions)
    assert len(rng.calls) == 1


@pytest.mark.parametrize(
    "context, actions",
    [
        pytest.param(GOOD_CONTEXT, [0, 1], id="actions-list"),
        pytest.param(GOOD_CONTEXT[:0], GOOD_ACTIONS[:0], id="empty"),
        pytest.param(GOOD_CONTEXT, GOOD_ACTIONS[:1], id="misaligned"),
        pytest.param(GOOD_CONTEXT, np.array([0, 2]), id="action-2"),
        pytest.param(_with((0, 0), np.nan), GOOD_ACTIONS, id="c1-nan"),
        pytest.param(_with((1, 1), 0.5), GOOD_ACTIONS, id="c2-fraction"),
    ],
)
def test_malformed_reward_inputs_consume_no_random_numbers(context, actions):
    rng = _generator(900, 5, 11)
    state = rng.bit_generator.state
    with pytest.raises(SchemaError):
        draw_rewards(rng, context, actions)
    assert rng.bit_generator.state == state


def test_invalid_shapes_are_rejected_before_drawing(monkeypatch):
    monkeypatch.setattr(simulation, "REWARD_SCALE", 20.0)
    rng = _generator(900, 5, 12)
    state = rng.bit_generator.state
    with pytest.raises(SchemaError, match="strictly inside"):
        draw_rewards(rng, np.array([[60.0, 1.0, 1.0]]), np.array([1]))
    assert rng.bit_generator.state == state


@pytest.mark.parametrize("rng", [None, 1, np.random, np.random.RandomState(1)])
def test_rewards_require_a_generator(rng):
    with pytest.raises(ProvenanceError, match="Generator"):
        draw_rewards(rng, GOOD_CONTEXT, GOOD_ACTIONS)


# --- TEST-005: prespecified stochastic reward screen (SPEC §18.4) --------------------

# Validation-only keys (900, 5, stage); three elements, so they cannot equal any
# six-element DGP key. Fixed before the first run; never changed after a flag.
REWARD_KEYS = {"context": (900, 5, 0), "action": (900, 5, 1), "reward": (900, 5, 2)}


def _validation_rows():
    context = sample_context(_generator(*REWARD_KEYS["context"]), VALIDATION_N)
    actions = assign_actions(
        _generator(*REWARD_KEYS["action"]), context, "balanced"
    ).actions
    return context, actions


def _reward_screens(rewards, context, actions):
    """(group, statistic, observed, bound) for overall and each (C2, C3, A) cell."""
    moments = reward_moments(context, actions)
    groups = [("overall", np.ones(len(actions), bool))] + [
        (
            f"C2={c2},C3={c3},A={a}",
            (context[:, 1] == c2) & (context[:, 2] == c3) & (actions == a),
        )
        for c2 in (0, 1)
        for c3 in (0, 1)
        for a in (0, 1)
    ]
    screens = []
    for name, group in groups:
        residual = rewards[group] - moments.mean[group]
        variance = moments.variance[group]
        z = residual.sum() / np.sqrt(variance.sum())
        u = residual**2 - variance
        sd_u = u.std(ddof=1)
        assert sd_u > 0
        screens.append((name, int(group.sum()), "Z_R", z, 6.0))
        screens.append(
            (name, int(group.sum()), "mean(U)/SE", u.mean() / (sd_u / np.sqrt(u.size)), 6.0)
        )
    return screens


def test_reward_stochastic_screen(record_property):
    context, actions = _validation_rows()
    rewards = draw_rewards(_generator(*REWARD_KEYS["reward"]), context, actions)
    assert np.isfinite(rewards).all() and ((rewards > 0) & (rewards < 60)).all()
    record_property(
        "screen",
        f"TEST-005 N={VALIDATION_N} seed={VALIDATION_SEED} keys={REWARD_KEYS} "
        f"min(R)={rewards.min():.8f} max(R)={rewards.max():.8f} "
        f"A1={int(actions.sum())} A0={int((actions == 0).sum())}",
    )
    flagged = []
    for name, size, statistic, value, bound in _reward_screens(rewards, context, actions):
        status = "PASS" if abs(value) <= bound else "REVIEW"
        record_property(
            "screen",
            f"TEST-005 {name} (n={size}): {statistic}={value:.6f} bound={bound} {status}",
        )
        if status != "PASS":
            flagged.append(f"{name} {statistic}")
    assert not flagged, f"stochastic flags requiring documented review: {flagged}"


@pytest.mark.parametrize(
    "defect",
    [
        pytest.param(lambda r, m: r + 0.5, id="shifted-mean"),
        pytest.param(lambda r, m: m + 1.5 * (r - m), id="inflated-variance"),
        pytest.param(lambda r, m: m + 0.0 * r, id="no-noise"),
    ],
)
def test_reward_screen_detects_defects(defect):
    context, actions = _validation_rows()
    rewards = draw_rewards(_generator(*REWARD_KEYS["reward"]), context, actions)
    wrong = defect(rewards, mu(context, actions))
    screens = _reward_screens(wrong, context, actions)
    overall = [value for name, _, _, value, _ in screens if name == "overall"]
    assert max(abs(v) for v in overall) > 6.0


# --- T09: TEST-009 exact population truth and TEST-030 truth-join subset -------------

from adaptivehealth.policies import POLICY_VERSION, policy_actions  # noqa: E402
from adaptivehealth.simulation import (  # noqa: E402
    TruthRecord,
    analytic_policy_value,
    join_truth,
    simulate_batch,
    truth_table,
    validate_truth_table,
)

EXACT_TRUTH = {"never": 16.0, "always": 19.0, "available": 19.5}
EXACT_CONTRASTS = {("always", "never"): 3.0, ("available", "never"): 3.5,
                   ("available", "always"): 0.5}
HAND_TARGET = {"never": lambda c2: 0, "always": lambda c2: 1, "available": lambda c2: c2}


def _hand_mu(c1, c2, c3, a):
    """SPEC §5 mean, typed in independently of the production constants."""
    return 10 + 0.1 * c1 + 4 * c2 + 2 * c3 + a * (-2 + 8 * c2 + 2 * c3)


def _four_cell_value(policy):
    """Average of the 4 equally likely (C2,C3) cells; mu is affine in C1, so its
    Uniform(0,60) mean is the endpoint average (SPEC §9 independent check)."""
    cells = []
    for c2 in (0, 1):
        for c3 in (0, 1):
            a = HAND_TARGET[policy](c2)
            cells.append((_hand_mu(0, c2, c3, a) + _hand_mu(60, c2, c3, a)) / 2)
    return sum(cells) / 4


@pytest.mark.parametrize("policy", list(EXACT_TRUTH))
def test_truth_matches_spec_and_independent_four_cell_integration(policy):
    value = analytic_policy_value(policy)
    assert type(value) is float
    _close(value, EXACT_TRUTH[policy])
    _close(value, _four_cell_value(policy))


@pytest.mark.parametrize("policy", list(EXACT_TRUTH))
def test_truth_matches_production_mu_and_policy_on_cell_grid(policy):
    """Second route: production mu + policy_actions on the 4 cells x C1 endpoints."""
    grid = np.array(
        [(c1, c2, c3) for c1 in (0.0, 60.0) for c2 in (0, 1) for c3 in (0, 1)],
        dtype=np.float64,
    )
    _close(mu(grid, policy_actions(policy, grid)).mean(), analytic_policy_value(policy))


@pytest.mark.parametrize("pair, contrast", EXACT_CONTRASTS.items())
def test_ordered_contrasts(pair, contrast):
    high, low = pair
    _close(analytic_policy_value(high) - analytic_policy_value(low), contrast)


def test_truth_table_rows(record_property):
    table = truth_table()
    record_property(
        "screen",
        "TEST-009 truths: "
        + ", ".join(f"{r.policy}={r.true_value!r}" for r in table)
        + "; four-cell check: "
        + ", ".join(f"{p}={_four_cell_value(p)!r}" for p in EXACT_TRUTH),
    )
    assert [r.policy for r in table] == ["never", "always", "available"]
    for record in table:
        assert record == TruthRecord(
            design_version="design_v1",
            policy=record.policy,
            policy_version=POLICY_VERSION,
            true_value=record.true_value,
            truth_method="analytic_exact",
            reference_mcse=0.0,
        )
        _close(record.true_value, EXACT_TRUTH[record.policy])
    assert validate_truth_table(table) == {r.policy: r.true_value for r in table}
    with pytest.raises(dataclasses.FrozenInstanceError):
        table[0].true_value = 0.0


def test_truth_uses_no_data_and_is_invariant(level3_config_dgp):
    assert list(inspect.signature(analytic_policy_value).parameters) == ["policy_id"]
    assert list(inspect.signature(truth_table).parameters) == []
    before = truth_table()
    for scenario in ("balanced", "unequal"):
        for n in (500, 1000, 2000):
            for b in (1, 1000):
                simulate_batch(level3_config_dgp, scenario, n, b, "eval",
                               experiment_id="truth-invariance")
                assert truth_table() == before


def test_sample_oracle_average_is_not_the_truth(level3_config_dgp):
    """A per-sample average of mu differs from the population truth; it must not be
    substituted, and the validator rejects it."""
    batch = simulate_batch(level3_config_dgp, "balanced", 500, 1, "eval",
                           experiment_id="oracle")
    sampled = float(mu(batch.context, policy_actions("available", batch.context)).mean())
    assert abs(sampled - 19.5) > 1e-6
    table = list(truth_table())
    table[2] = dataclasses.replace(table[2], true_value=sampled)
    with pytest.raises(SchemaError, match="available"):
        validate_truth_table(table)


@pytest.fixture(scope="module")
def level3_config_dgp(tmp_path_factory):
    import json

    raw = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    raw["level3_enabled"] = True
    path = tmp_path_factory.mktemp("config") / "level3.json"
    path.write_text(json.dumps(raw), encoding="utf-8")
    return load_config(path, mode="final")


def _table_with(index, **change):
    table = list(truth_table())
    table[index] = dataclasses.replace(table[index], **change)
    return table


@pytest.mark.parametrize(
    "table",
    [
        pytest.param(lambda: _table_with(0, true_value=19.0), id="swapped-never"),
        pytest.param(lambda: _table_with(1, true_value=16.0), id="swapped-always"),
        pytest.param(lambda: _table_with(2, true_value=19.0), id="conflict-available"),
        pytest.param(lambda: _table_with(0, true_value=16.0 + 1e-9), id="near-miss"),
        pytest.param(lambda: _table_with(0, true_value=16), id="int-value"),
        pytest.param(lambda: _table_with(0, true_value=float("nan")), id="nan"),
        pytest.param(lambda: _table_with(1, policy="never"), id="duplicate-policy"),
        pytest.param(lambda: _table_with(1, policy="learned"), id="unknown-policy"),
        pytest.param(lambda: list(truth_table())[:2], id="missing-row"),
        pytest.param(lambda: list(truth_table()) + [truth_table()[0]], id="extra-row"),
        pytest.param(lambda: _table_with(0, design_version="design_v2"), id="design"),
        pytest.param(lambda: _table_with(0, policy_version="policy_v2"), id="version"),
        pytest.param(lambda: _table_with(0, truth_method="monte_carlo"), id="method"),
        pytest.param(lambda: _table_with(0, reference_mcse=0.01), id="mcse"),
        pytest.param(lambda: [dataclasses.asdict(r) for r in truth_table()], id="dicts"),
        pytest.param(lambda: None, id="none"),
    ],
)
def test_invalid_truth_tables_are_rejected(table):
    with pytest.raises(SchemaError):
        validate_truth_table(table())
    with pytest.raises(SchemaError):
        join_truth(["never"], table())


def test_join_is_one_to_one_under_scrambled_rows_and_ids():
    table = list(truth_table())
    scrambled = [table[2], table[0], table[1]]
    ids = ["available", "never", "always", "never", "available", "always"] * 3
    joined = join_truth(ids, scrambled)
    assert joined.dtype == np.float64 and not joined.flags.writeable
    assert joined.tolist() == [EXACT_TRUTH[p] for p in ids]
    permuted = np.random.default_rng(9).permutation(ids)
    assert join_truth(permuted, table).tolist() == [EXACT_TRUTH[p] for p in permuted]


@pytest.mark.parametrize(
    "ids", [["never", "learned"], ["Never"], [0], [], None, "never"]
)
def test_join_rejects_unknown_or_malformed_ids(ids):
    with pytest.raises(SchemaError):
        join_truth(ids, truth_table())


@pytest.mark.parametrize("policy", ["learned", "stochastic", "Never", "", None, 1])
def test_truth_rejects_unknown_policy(policy):
    with pytest.raises(SchemaError, match="policy_id"):
        analytic_policy_value(policy)
