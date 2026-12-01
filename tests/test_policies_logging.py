"""T06 known-logger tests: TEST-006, TEST-007 and the logger subset of TEST-020.

Policy tests (TEST-008) belong to T08. DEFERRED for TEST-020: invalid target actions
(T08/T12) and "no estimate or partial result saved" (estimator and output tasks).
Batch-level propensity injection is covered in ``test_independence.py``.
"""

import json
from pathlib import Path

import numpy as np
import pytest

from adaptivehealth import simulation
from adaptivehealth.config import ConfigError, load_config, make_stream
from adaptivehealth.simulation import (
    ActionAssignment,
    PositivityError,
    ProvenanceError,
    SchemaError,
    assign_actions,
    logging_probabilities,
    make_batch,
    sample_context,
)

CONFIG_PATH = Path(__file__).resolve().parents[1] / "config" / "design_v1.json"
SCENARIOS = ("balanced", "unequal")

# Hand-written from SPEC §6: (C2, A) -> probability of the observed action.
TRUTH_TABLE = {
    "balanced": {(0, 0): 0.5, (0, 1): 0.5, (1, 0): 0.5, (1, 1): 0.5},
    "unequal": {(0, 0): 0.8, (0, 1): 0.2, (1, 0): 0.2, (1, 1): 0.8},
}
E1_BY_C2 = {"balanced": (0.5, 0.5), "unequal": (0.2, 0.8)}
# SPEC §18.4 tight scalar tolerance (propensities are at most 1).
ATOL = 64 * np.finfo(np.float64).eps


@pytest.fixture(scope="module")
def config():
    return load_config(CONFIG_PATH, mode="final")


@pytest.fixture(scope="module")
def level3_config(tmp_path_factory):
    raw = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    raw["level3_enabled"] = True
    path = tmp_path_factory.mktemp("config") / "level3.json"
    path.write_text(json.dumps(raw), encoding="utf-8")
    return load_config(path, mode="final")


def _contexts():
    """Every (C2, C3) cell at several C1 values, including both boundaries."""
    rows = [
        (c1, c2, c3)
        for c1 in (0.0, 17.25, 30.0, 60.0)
        for c2 in (0, 1)
        for c3 in (0, 1)
    ]
    return np.array(rows, dtype=np.float64)


def _generator(*spawn_key):
    sequence = np.random.SeedSequence(entropy=8302026, spawn_key=spawn_key)
    return np.random.Generator(np.random.PCG64(sequence))


class _FixedUniforms(np.random.Generator):
    """Generator returning prescribed uniforms, to force actions in unit tests."""

    def __init__(self, values):
        super().__init__(np.random.PCG64(0))
        self._values = np.asarray(values, dtype=np.float64)

    def random(self, size=None):
        assert size == self._values.size
        return self._values.copy()


# --- TEST-006: exact enumeration -----------------------------------------------------


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_probability_columns_by_context(scenario):
    context = _contexts()
    probabilities = logging_probabilities(context, scenario)
    assert probabilities.shape == (len(context), 2)
    assert probabilities.dtype == np.float64
    expected_e1 = np.where(context[:, 1] == 1, *E1_BY_C2[scenario][::-1])
    assert np.array_equal(probabilities[:, 1], expected_e1)
    np.testing.assert_allclose(probabilities[:, 0], 1 - expected_e1, rtol=0, atol=ATOL)
    np.testing.assert_allclose(probabilities.sum(axis=1), 1.0, rtol=0, atol=ATOL)
    assert (probabilities >= 0.2 - ATOL).all() and (probabilities < 1).all()


@pytest.mark.parametrize("scenario", SCENARIOS)
@pytest.mark.parametrize("action", [0, 1])
def test_every_context_action_cell(scenario, action):
    context = _contexts()
    # A = 1 iff uniform < e1, so 0 forces action 1 and a value near 1 forces action 0.
    forced = np.full(len(context), 0.0 if action == 1 else np.nextafter(1.0, 0.0))
    result = assign_actions(_FixedUniforms(forced), context, scenario)
    assert np.array_equal(result.actions, np.full(len(context), action))
    for c2 in (0, 1):
        cell = context[:, 1] == c2
        np.testing.assert_allclose(
            result.e_logged[cell], TRUTH_TABLE[scenario][c2, action], rtol=0, atol=ATOL
        )
    rows = np.arange(len(context))
    np.testing.assert_allclose(
        result.e_logged, result.probabilities[rows, result.actions], rtol=0, atol=ATOL
    )


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_action_threshold_is_strictly_below_e1(scenario):
    context = _contexts()
    e1 = logging_probabilities(context, scenario)[:, 1]
    at = assign_actions(_FixedUniforms(e1), context, scenario)
    below = assign_actions(_FixedUniforms(np.nextafter(e1, 0.0)), context, scenario)
    assert (at.actions == 0).all() and (below.actions == 1).all()


def test_unconditional_e1_is_not_the_observed_denominator():
    context = _contexts()
    result = assign_actions(_generator(901, 1), context, "unequal")
    zero = result.actions == 0
    assert zero.any()
    assert (np.abs(result.e_logged[zero] - result.e1[zero]) > 0.5).all()


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_c1_and_c3_do_not_affect_logging(scenario):
    context = _contexts()
    changed = context.copy()
    changed[:, 0] = 60.0 - changed[:, 0]
    changed[:, 2] = 1.0 - changed[:, 2]
    assert np.array_equal(
        logging_probabilities(context, scenario),
        logging_probabilities(changed, scenario),
    )


# --- assignment contract, replay and batch alignment ---------------------------------


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_assignment_is_aligned_immutable_and_from_one_probability_vector(scenario):
    context = _contexts()
    before = context.copy()
    result = assign_actions(_generator(901, 2), context, scenario)
    n = len(context)
    assert isinstance(result, ActionAssignment)
    assert result.actions.shape == result.e_logged.shape == result.e1.shape == (n,)
    assert result.actions.dtype == np.int8 and result.e_logged.dtype == np.float64
    assert np.isin(result.actions, (0, 1)).all()
    assert np.array_equal(result.probabilities, logging_probabilities(context, scenario))
    uniforms = _generator(901, 2).random(n)
    assert np.array_equal(result.actions, (uniforms < result.e1).astype(np.int8))
    formula = result.actions * result.e1 + (1 - result.actions) * (1.0 - result.e1)
    assert np.array_equal(result.e_logged, formula)
    assert np.array_equal(context, before)
    for array in result:
        with pytest.raises(ValueError):
            array[0] = 0
        with pytest.raises(ValueError):
            array.setflags(write=True)


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_replay_from_action_stream_and_batch_acceptance(level3_config, scenario):
    n = 500

    def draw(role):
        context = sample_context(
            make_stream(level3_config, scenario, n, 1, role, "context"), n
        )
        rng = make_stream(level3_config, scenario, n, 1, role, "action")
        return context, assign_actions(rng, context, scenario)

    context, first = draw("train")
    _, again = draw("train")
    _, other = draw("eval")
    assert all(np.array_equal(a, b) for a, b in zip(first, again))
    assert not np.array_equal(first.actions, other.actions)
    batch = make_batch(
        level3_config,
        experiment_id="fixture-exp",
        scenario=scenario,
        n=n,
        replication_id=1,
        role="train",
        columns={
            "row_id": np.arange(n),
            "context": context,
            "A": first.actions,
            "e1": first.e1,
            "e_logged": first.e_logged,
            "R": np.full(n, 20.0),  # placeholder; reward draws belong to T07
        },
    )
    assert np.array_equal(batch.e_logged, first.e_logged)


def test_unequal_streams_stay_disabled_in_core_config(config):
    assert config.scenarios == ("balanced",)
    with pytest.raises(ConfigError, match="not enabled"):
        make_stream(config, "unequal", 500, 1, "train", "action")


def test_assignment_does_not_touch_global_rng():
    np.random.seed(17)
    state = np.random.get_state()
    assign_actions(_generator(901, 3), _contexts(), "balanced")
    after = np.random.get_state()
    assert np.array_equal(state[1], after[1]) and state[2:] == after[2:]


def test_frozen_logger_constants_match_config(config):
    assert simulation.BALANCED_E1 == config.logging.balanced.e1
    assert simulation.UNEQUAL_E1_BY_C2 == (
        config.logging.unequal.e1_c2_0,
        config.logging.unequal.e1_c2_1,
    )


# --- TEST-020 (logger subset): invalid input and invalid propensity ------------------


@pytest.mark.parametrize("value", [0.0, -0.2, 1.0, 1.5, np.nan, np.inf])
@pytest.mark.parametrize("scenario", SCENARIOS)
def test_invalid_logger_probability_is_rejected(monkeypatch, scenario, value):
    monkeypatch.setattr(simulation, "BALANCED_E1", value)
    monkeypatch.setattr(simulation, "UNEQUAL_E1_BY_C2", (value, value))
    with pytest.raises(PositivityError):
        logging_probabilities(_contexts(), scenario)
    rng = _generator(901, 4)
    state = rng.bit_generator.state
    with pytest.raises(PositivityError):
        assign_actions(rng, _contexts(), scenario)
    assert rng.bit_generator.state == state


@pytest.mark.parametrize("scenario", ["Balanced", "other", "", None, 0, ["balanced"]])
def test_unknown_scenario_is_rejected(scenario):
    with pytest.raises(SchemaError, match="scenario"):
        logging_probabilities(_contexts(), scenario)
    with pytest.raises(SchemaError, match="scenario"):
        assign_actions(_generator(901, 5), _contexts(), scenario)


def _with(position, value):
    context = _contexts()
    context[position] = value
    return context


@pytest.mark.parametrize(
    "context",
    [
        pytest.param(_contexts().tolist(), id="list"),
        pytest.param(np.ma.masked_array(_contexts()), id="masked"),
        pytest.param(_contexts()[0], id="1d"),
        pytest.param(_contexts()[:, :2], id="two-columns"),
        pytest.param(_contexts()[:0], id="empty"),
        pytest.param(_contexts().astype(np.float32), id="float32"),
        pytest.param(_with((0, 0), 61.0), id="c1-range"),
        pytest.param(_with((0, 1), 0.5), id="c2-fraction"),
        pytest.param(_with((0, 1), np.nan), id="c2-nan"),
        pytest.param(_with((0, 2), 2.0), id="c3-two"),
    ],
)
@pytest.mark.parametrize("scenario", SCENARIOS)
def test_invalid_context_is_rejected(scenario, context):
    with pytest.raises(SchemaError):
        logging_probabilities(context, scenario)
    with pytest.raises(SchemaError):
        assign_actions(_generator(901, 6), context, scenario)


@pytest.mark.parametrize("rng", [None, 8302026, np.random, np.random.RandomState(1)])
def test_assignment_requires_a_generator(rng):
    with pytest.raises(ProvenanceError, match="Generator"):
        assign_actions(rng, _contexts(), "balanced")


# --- TEST-007: prespecified stochastic assignment screens (SPEC §18.4) ---------------

VALIDATION_N = 100_000
Z_BOUND = 6.0


def _validation_draw(scenario):
    """Validation-only streams; four-element keys cannot equal six-element DGP keys.

    Keys were fixed before the first run and are never changed after a flag.
    """
    code = SCENARIOS.index(scenario)
    context = sample_context(_generator(900, 7, code, 0), VALIDATION_N)
    return context, assign_actions(_generator(900, 7, code, 1), context, scenario)


def _z_score(actions, e1):
    return np.sum(actions - e1) / np.sqrt(np.sum(e1 * (1.0 - e1)))


def _groups(context):
    return (
        ("overall", np.ones(len(context), bool)),
        ("C2=0", context[:, 1] == 0),
        ("C2=1", context[:, 1] == 1),
    )


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_assignment_stochastic_screen(record_property, scenario):
    context, result = _validation_draw(scenario)
    assert context.shape[0] == VALIDATION_N
    flagged = []
    for name, group in _groups(context):
        c2 = context[group, 1]
        actions = result.actions[group]
        expected_e1 = np.where(c2 == 1, *E1_BY_C2[scenario][::-1])
        assert np.array_equal(result.e1[group], expected_e1)
        ones = int(actions.sum())
        zeros = int(actions.size - ones)
        assert ones > 0 and zeros > 0
        z = _z_score(actions, expected_e1)
        status = "PASS" if abs(z) <= Z_BOUND else "REVIEW"
        record_property(
            "screen",
            f"TEST-007 {scenario} {name}: N={actions.size} A1={ones} A0={zeros} "
            f"rate={ones / actions.size:.8f} mean_e1={expected_e1.mean():.8f} "
            f"Z={z:.8f} bound={Z_BOUND} {status} "
            f"keys=(900,7,{SCENARIOS.index(scenario)},0|1) seed=8302026",
        )
        if status != "PASS":
            flagged.append(name)
        for c2_value in (0, 1):
            for action in (0, 1):
                cell = group & (context[:, 1] == c2_value) & (result.actions == action)
                np.testing.assert_allclose(
                    result.e_logged[cell],
                    TRUTH_TABLE[scenario][c2_value, action],
                    rtol=0,
                    atol=ATOL,
                )
    assert not flagged, f"stochastic flags requiring documented review: {flagged}"


@pytest.mark.parametrize(
    "defect",
    [
        pytest.param(lambda e1: 1.0 - e1, id="swapped-availability-rule"),
        pytest.param(lambda e1: np.full(e1.shape, 0.5), id="ignores-C2"),
    ],
)
def test_screen_detects_a_wrong_randomizer(defect):
    context, result = _validation_draw("unequal")
    wrong = (_generator(900, 7, 1, 1).random(VALIDATION_N) < defect(result.e1)).astype(
        np.int8
    )
    for name, group in _groups(context)[1:]:
        assert abs(_z_score(wrong[group], result.e1[group])) > Z_BOUND, name


# --- T08: fixed target policies (TEST-008, TEST-001 policy registry) ---------------

from adaptivehealth import policies  # noqa: E402
from adaptivehealth.policies import policy_actions, policy_probabilities  # noqa: E402
from adaptivehealth.simulation import SchemaError as _SchemaError  # noqa: E402
import inspect  # noqa: E402

POLICY_CASES = ("never", "always", "available")


def _policy_contexts():
    """Mixed, edge-valued contexts covering every (C2, C3) cell."""
    rows = [
        (c1, c2, c3)
        for c1 in (0.0, 0.5, 29.999, 30.0, 60.0)
        for c2 in (0, 1)
        for c3 in (0, 1)
    ]
    return np.array(rows, dtype=np.float64)


def test_policy_registry_is_exact():
    assert policies.POLICY_IDS == ("never", "always", "available")
    assert policies.POLICY_VERSION == "policy_v1"


@pytest.mark.parametrize(
    "policy, expected",
    [
        ("never", lambda c: np.zeros(len(c), np.int8)),
        ("always", lambda c: np.ones(len(c), np.int8)),
        ("available", lambda c: (c[:, 1] == 1).astype(np.int8)),
    ],
)
def test_actions_match_specification(policy, expected):
    context = _policy_contexts()
    actions = policy_actions(policy, context)
    assert actions.dtype == np.int8 and actions.shape == (len(context),)
    assert np.array_equal(actions, expected(context))


def test_available_depends_only_on_c2():
    context = _policy_contexts()
    changed = context.copy()
    changed[:, 0] = 60.0 - changed[:, 0]
    changed[:, 2] = 1.0 - changed[:, 2]
    base = policy_actions("available", context)
    assert np.array_equal(base, policy_actions("available", changed))
    assert np.array_equal(base, context[:, 1].astype(np.int8))


@pytest.mark.parametrize("policy", ["never", "always"])
def test_fixed_policies_ignore_every_covariate(policy):
    context = _policy_contexts()
    flipped = context.copy()
    flipped[:, 1:] = 1.0 - flipped[:, 1:]
    assert np.array_equal(policy_actions(policy, context), policy_actions(policy, flipped))


@pytest.mark.parametrize("policy", POLICY_CASES)
def test_probabilities_are_one_hot_in_a0_a1_order(policy):
    context = _policy_contexts()
    probabilities = policy_probabilities(policy, context)
    actions = policy_actions(policy, context)
    assert probabilities.shape == (len(context), 2)
    assert probabilities.dtype == np.float64
    assert np.array_equal(probabilities.sum(axis=1), np.ones(len(context)))
    assert set(np.unique(probabilities)) <= {0.0, 1.0}
    rows = np.arange(len(context))
    assert np.array_equal(probabilities[rows, actions], np.ones(len(context)))
    assert np.array_equal(probabilities[:, 1], actions.astype(np.float64))


@pytest.mark.parametrize("policy", POLICY_CASES)
def test_row_order_is_preserved_under_permutation(policy):
    context = _policy_contexts()
    order = np.random.default_rng(830).permutation(len(context))
    assert np.array_equal(
        policy_actions(policy, context[order]), policy_actions(policy, context)[order]
    )


@pytest.mark.parametrize("policy", POLICY_CASES)
def test_policy_outputs_are_immutable(policy):
    actions = policy_actions(policy, _policy_contexts())
    probabilities = policy_probabilities(policy, _policy_contexts())
    with pytest.raises(ValueError):
        actions[0] = 1
    with pytest.raises(ValueError):
        probabilities[0, 0] = 0.0


@pytest.mark.parametrize(
    "policy_id",
    ["learned", "stochastic", "ols", "dm", "direct_method", "Never", "", None, 0, ["never"]],
)
def test_unknown_policy_ids_are_rejected(policy_id):
    with pytest.raises(_SchemaError, match="policy_id"):
        policy_actions(policy_id, _policy_contexts())
    with pytest.raises(_SchemaError, match="policy_id"):
        policy_probabilities(policy_id, _policy_contexts())


@pytest.mark.parametrize(
    "context",
    [
        pytest.param(_policy_contexts().tolist(), id="list"),
        pytest.param(_policy_contexts()[:, :2], id="two-columns"),
        pytest.param(_policy_contexts()[:0], id="empty"),
        pytest.param(_with((0, 1), 0.5), id="c2-fraction"),
        pytest.param(_with((0, 0), np.nan), id="c1-nan"),
    ],
)
def test_invalid_policy_contexts_are_rejected(context):
    with pytest.raises(_SchemaError):
        policy_actions("available", context)
    with pytest.raises(_SchemaError):
        policy_probabilities("never", context)


def test_policy_interface_takes_no_reward_or_fit_input():
    for function in (policy_actions, policy_probabilities):
        assert list(inspect.signature(function).parameters) == ["policy_id", "context"]
