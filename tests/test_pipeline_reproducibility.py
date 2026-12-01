"""T02 configuration tests.

Covers the configuration-level subset of TEST-001, TEST-015, TEST-023, TEST-045 and
TEST-046. Emitted-row, estimator-API and CLI portions of those IDs need later modules
and are DEFERRED; stream tests (TEST-025/026) belong to T03.
"""

import copy
import dataclasses
import hashlib
import inspect
import json
from pathlib import Path

import pytest

from adaptivehealth import config as config_module
from adaptivehealth.config import (
    ESTIMATOR_IDS,
    POLICY_IDS,
    ConfigError,
    ExperimentConfig,
    load_config,
    validate_config,
)

CONFIG_PATH = Path(__file__).resolve().parents[1] / "config" / "design_v1.json"
CANONICAL = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

# Transcribed by hand from SPEC §18.1 (plus §§16.2, 16.3 version literals), kept
# independent of the implementation for a constant-by-constant comparison.
SPEC_VALUES = {
    "design_version": "design_v1",
    "question": "RQ2_only",
    "context.c1.distribution": "uniform",
    "context.c1.low": 0,
    "context.c1.high": 60,
    "context.c2.distribution": "bernoulli",
    "context.c2.p": 0.5,
    "context.c3.distribution": "bernoulli",
    "context.c3.p": 0.5,
    "context.independent": True,
    "reward.mean_coefficients.intercept": 10,
    "reward.mean_coefficients.C1": 0.1,
    "reward.mean_coefficients.C2": 4,
    "reward.mean_coefficients.C3": 2,
    "reward.mean_coefficients.A": -2,
    "reward.mean_coefficients.A_C2": 8,
    "reward.mean_coefficients.A_C3": 2,
    "reward.family": "scaled_beta",
    "reward.scale": 60,
    "reward.kappa": 20,
    "logging.balanced.e1": 0.5,
    "logging.unequal.e1_c2_0": 0.2,
    "logging.unequal.e1_c2_1": 0.8,
    "policies": ["never", "always", "available"],
    "policy_version": "policy_v1",
    "estimators": ["ipw", "dr_full", "dr_reduced"],
    "ols.full_features": ["1", "C1", "C2", "C3", "A", "A_C2", "A_C3"],
    "ols.reduced_features": ["1", "C1", "C2", "C3", "A"],
    "ols.solver": "numpy.linalg.lstsq",
    "ols.rcond": None,
    "ols.model_version": "ols_v1",
    "sample_sizes": [500, 1000, 2000],
    "n_train_equals_n_eval": True,
    "replications_per_condition": 1000,
    "level1_enabled": True,
    "level2_enabled": False,
    "level3_enabled": False,
    "bootstrap_draws": 1000,
    "base_seed": 8302026,
    "rng_mapping_version": "streams_v1",
}
# Engineering version markers and safeguard flags not valued by SPEC §18.1.
ENGINEERING_VALUES = {
    "schema_version": "config_v1",
    "output_schema_version": "output_v1",
    "safeguards.clip_predictions": False,
    "safeguards.clip_estimates": False,
    "safeguards.normalize_ipw_weights": False,
    "safeguards.propensity_source": "known_logged",
    "safeguards.drop_invalid_rows": False,
    "safeguards.redraw_or_reseed_on_failure": False,
}
CONFIGURABLE = {"base_seed", "level2_enabled", "level3_enabled"}


def _leaves(node, prefix=()):
    if isinstance(node, dict):
        for key, value in node.items():
            yield from _leaves(value, prefix + (key,))
    else:
        yield prefix, node


def _objects(node, prefix=()):
    if isinstance(node, dict):
        yield prefix
        for key, value in node.items():
            yield from _objects(value, prefix + (key,))


def _keys(node, prefix=()):
    for key, value in node.items():
        yield prefix + (key,)
        if isinstance(value, dict):
            yield from _keys(value, prefix + (key,))


def _node(raw, path):
    for key in path:
        raw = raw[key]
    return raw


def _changed(path, value):
    raw = copy.deepcopy(CANONICAL)
    _node(raw, path[:-1])[path[-1]] = value
    return raw


def _wrong_values(value):
    """Plausible wrong replacements, including type confusions."""
    if isinstance(value, bool):
        return [not value, int(value), str(value), None]
    if isinstance(value, int):
        return [value + 1, -value - 1, str(value), None, [value]]
    if isinstance(value, float):
        return [value + 1e-9, -value, str(value), None]
    if isinstance(value, str):
        return [value + "_x", "", None, 1]
    if isinstance(value, list):
        return [
            value[::-1],
            value[:-1],
            value + [value[-1]],
            value + ["extra"],
            value[:-1] + ["extra"],
            [],
            None,
        ]
    assert value is None
    return [0, -1, "None", False]


def _write(tmp_path, raw, name="config.json"):
    path = tmp_path / name
    path.write_text(json.dumps(raw), encoding="utf-8")
    return path


@pytest.fixture
def final_config():
    return load_config(CONFIG_PATH, mode="final")


# --- constant-by-constant comparison -----------------------------------------------


def test_canonical_file_matches_spec_constant_by_constant():
    observed = {".".join(path): value for path, value in _leaves(CANONICAL)}
    expected = {**SPEC_VALUES, **ENGINEERING_VALUES}
    assert observed == expected


def test_loaded_object_matches_spec_constant_by_constant(final_config):
    resolved = final_config.to_dict()
    assert resolved.pop("mode") == "final"
    observed = {".".join(path): value for path, value in _leaves(resolved)}
    assert observed == {**SPEC_VALUES, **ENGINEERING_VALUES}


# --- TEST-046 strict validation ----------------------------------------------------


MUTATIONS = [
    pytest.param(path, wrong, id=f"{'.'.join(path)}={wrong!r}")
    for path, value in _leaves(CANONICAL)
    if ".".join(path) not in CONFIGURABLE
    for wrong in _wrong_values(value)
]


@pytest.mark.parametrize("mode", ["final", "smoke"])
@pytest.mark.parametrize("path, wrong", MUTATIONS)
def test_every_frozen_value_mutation_is_rejected(tmp_path, path, wrong, mode):
    raw = _changed(path, wrong)
    with pytest.raises(ConfigError):
        load_config(_write(tmp_path, raw), mode=mode)


@pytest.mark.parametrize("path", list(_keys(CANONICAL)), ids=".".join)
def test_every_missing_key_is_rejected(tmp_path, path):
    raw = copy.deepcopy(CANONICAL)
    del _node(raw, path[:-1])[path[-1]]
    with pytest.raises(ConfigError, match="missing keys"):
        load_config(_write(tmp_path, raw), mode="final")


@pytest.mark.parametrize(
    "path", list(_objects(CANONICAL)), ids=lambda p: ".".join(p) or "root"
)
def test_unknown_key_rejected_in_every_object(tmp_path, path):
    raw = copy.deepcopy(CANONICAL)
    _node(raw, path)["unexpected"] = 1
    with pytest.raises(ConfigError, match="unexpected"):
        load_config(_write(tmp_path, raw), mode="final")


@pytest.mark.parametrize(
    "key, value",
    [
        ("level2_enabled", 1),
        ("level2_enabled", "false"),
        ("level3_enabled", None),
        ("base_seed", -1),
        ("base_seed", 8302026.0),
        ("base_seed", True),
        ("base_seed", "8302026"),
        ("replications_per_condition", 1000.0),
        ("sample_sizes", [500.0, 1000, 2000]),
        ("bootstrap_draws", 1000.0),
    ],
)
def test_invalid_variable_types_are_rejected(tmp_path, key, value):
    with pytest.raises(ConfigError):
        load_config(_write(tmp_path, _changed((key,), value)), mode="final")


@pytest.mark.parametrize(
    "text",
    [
        "",
        "{",
        "[]",
        "null",
        '{"base_seed": 1, "base_seed": 2}',
        '{"base_seed": NaN}',
        '{"base_seed": Infinity}',
    ],
)
def test_malformed_json_is_rejected(tmp_path, text):
    path = tmp_path / "bad.json"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(ConfigError):
        load_config(path, mode="final")


def test_duplicate_key_in_otherwise_valid_file_is_rejected(tmp_path):
    text = CONFIG_PATH.read_text(encoding="utf-8").replace(
        '"base_seed": 8302026,', '"base_seed": 1, "base_seed": 8302026,'
    )
    path = tmp_path / "dup.json"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(ConfigError, match="duplicate JSON key"):
        load_config(path, mode="final")


def test_missing_file_and_bad_mode_are_rejected(tmp_path):
    with pytest.raises(ConfigError):
        load_config(tmp_path / "absent.json", mode="final")
    for mode in ("complete_core", "FINAL", "", None):
        with pytest.raises(ConfigError, match="mode"):
            load_config(CONFIG_PATH, mode=mode)


def test_config_object_is_immutable_and_revalidated(final_config):
    with pytest.raises(dataclasses.FrozenInstanceError):
        final_config.base_seed = 1
    with pytest.raises(dataclasses.FrozenInstanceError):
        final_config.reward.mean_coefficients.A = 0.0
    coefficients = final_config.reward.mean_coefficients
    with pytest.raises(ConfigError):
        dataclasses.replace(
            final_config,
            reward=dataclasses.replace(
                final_config.reward,
                mean_coefficients=dataclasses.replace(coefficients, A_C2=7.0),
            ),
        )
    for change in (
        {"policies": ("never", "always")},
        {"policies": list(POLICY_IDS)},
        {"sample_sizes": (500,)},
        {"replications_per_condition": 10},
        {"level1_enabled": False},
        {"context": None},
        {"safeguards": dataclasses.asdict(final_config.safeguards)},
    ):
        with pytest.raises(ConfigError):
            dataclasses.replace(final_config, **change)
    validate_config(final_config)
    with pytest.raises(ConfigError):
        validate_config(final_config.to_dict())


def test_validate_config_detects_forced_tampering(final_config):
    object.__setattr__(final_config, "bootstrap_draws", 10)
    with pytest.raises(ConfigError, match="bootstrap_draws"):
        validate_config(final_config)


# --- fingerprints ------------------------------------------------------------------


def test_fingerprint_is_deterministic_across_formatting(tmp_path, final_config):
    reordered = dict(reversed(list(copy.deepcopy(CANONICAL).items())))
    reordered["reward"]["scale"] = 60.0
    reordered["context"]["c1"]["low"] = 0.0
    other = load_config(_write(tmp_path, reordered), mode="final")
    assert other == final_config
    assert other.config_sha256 == final_config.config_sha256
    assert other.run_identity_sha256 == final_config.run_identity_sha256


def test_scientific_fingerprint_matches_independent_computation(final_config):
    payload = final_config.to_dict()
    for key in ("mode", "base_seed", "level2_enabled", "level3_enabled"):
        del payload[key]
    text = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    assert final_config.config_sha256 == hashlib.sha256(text.encode()).hexdigest()


@pytest.mark.parametrize(
    "key, value",
    [("base_seed", 1), ("level2_enabled", True), ("level3_enabled", True)],
)
def test_seed_and_scope_change_run_identity_not_design(
    tmp_path, final_config, key, value
):
    other = load_config(_write(tmp_path, _changed((key,), value)), mode="final")
    assert getattr(other, key) == value
    assert other.config_sha256 == final_config.config_sha256
    assert other.run_identity_sha256 != final_config.run_identity_sha256


# --- TEST-023 final grid and smoke separation --------------------------------------


def test_final_replication_plan(final_config):
    plan = list(final_config.iter_replications())
    assert len(plan) == 3000 == len(set(plan))
    assert final_config.scenarios == ("balanced",)
    assert final_config.n_train_equals_n_eval is True
    for n in (500, 1000, 2000):
        assert [b for _, size, b in plan if size == n] == list(range(1, 1001))
    assert final_config.allowed_run_statuses == ("complete_core", "failed")
    final_config.require_run_status("complete_core")
    for status in ("smoke_only", "complete_core_plus_extensions", "complete"):
        with pytest.raises(ConfigError):
            final_config.require_run_status(status)


def test_level3_adds_unequal_to_balanced(tmp_path):
    raw = _changed(("level3_enabled",), True)
    config = load_config(_write(tmp_path, raw), mode="final")
    plan = list(config.iter_replications())
    assert config.scenarios == ("balanced", "unequal")
    assert len(plan) == 6000 == len(set(plan))
    config.require_run_status("complete_core_plus_extensions")


def test_unequal_only_final_request_is_rejected(tmp_path):
    raw = _changed(("level3_enabled",), True)
    raw["level1_enabled"] = False
    with pytest.raises(ConfigError, match="level1_enabled"):
        load_config(_write(tmp_path, raw), mode="final")
    without_balanced = _changed(("level3_enabled",), True)
    del without_balanced["logging"]["balanced"]
    with pytest.raises(ConfigError, match="balanced"):
        load_config(_write(tmp_path, without_balanced), mode="final")


@pytest.mark.parametrize("count", [-1, 0, 1, 999, 1001])
def test_final_mode_rejects_other_replication_counts(tmp_path, count):
    raw = _changed(("replications_per_condition",), count)
    with pytest.raises(ConfigError, match="final mode requires 1000"):
        load_config(_write(tmp_path, raw), mode="final")


def test_smoke_from_canonical_file_is_marked_and_distinct(final_config):
    smoke = load_config(CONFIG_PATH, mode="smoke")
    assert smoke.is_smoke and smoke.to_dict()["mode"] == "smoke"
    assert smoke.replications_per_condition == 1
    assert smoke.sample_sizes == final_config.sample_sizes
    assert smoke.config_sha256 != final_config.config_sha256
    assert smoke.run_identity_sha256 != final_config.run_identity_sha256
    assert CANONICAL["replications_per_condition"] == 1000


@pytest.mark.parametrize("count", [1, 2, 999])
def test_smoke_keeps_smaller_replication_count(tmp_path, count):
    raw = _changed(("replications_per_condition",), count)
    smoke = load_config(_write(tmp_path, raw), mode="smoke")
    assert smoke.replications_per_condition == count


@pytest.mark.parametrize("count", [-1, 0, 1001])
def test_smoke_rejects_out_of_range_count(tmp_path, count):
    raw = _changed(("replications_per_condition",), count)
    with pytest.raises(ConfigError, match="smoke mode"):
        load_config(_write(tmp_path, raw), mode="smoke")


@pytest.mark.parametrize("levels", [False, True])
def test_smoke_can_never_claim_completion(tmp_path, levels):
    raw = _changed(("level2_enabled",), levels)
    raw["level3_enabled"] = levels
    smoke = load_config(_write(tmp_path, raw), mode="smoke")
    assert smoke.allowed_run_statuses == ("smoke_only", "failed")
    for status in ("complete_core", "complete_core_plus_extensions"):
        with pytest.raises(ConfigError):
            smoke.require_run_status(status)
    with pytest.raises(ConfigError):
        dataclasses.replace(smoke, mode="final")


def test_smoke_request_inside_final_file_is_rejected(tmp_path):
    for key, value in (("mode", "smoke"), ("smoke", True)):
        raw = {**CANONICAL, key: value}
        with pytest.raises(ConfigError, match="unknown keys"):
            load_config(_write(tmp_path, raw), mode="final")


# --- TEST-001 / TEST-015 / TEST-045 configuration-level scope ----------------------


def test_registries_are_exact(final_config):
    assert POLICY_IDS == final_config.policies == ("never", "always", "available")
    assert ESTIMATOR_IDS == final_config.estimators == ("ipw", "dr_full", "dr_reduced")


@pytest.mark.parametrize(
    "key, name",
    [
        ("policies", "learned"),
        ("policies", "stochastic"),
        ("estimators", "dm"),
        ("estimators", "direct_method"),
        ("estimators", "snipw"),
        ("estimators", "oracle_dr"),
        ("estimators", "cross_fit_dr"),
    ],
)
@pytest.mark.parametrize("position", ["replace", "append"])
def test_forbidden_identifiers_are_rejected(tmp_path, key, name, position):
    values = CANONICAL[key]
    wrong = values + [name] if position == "append" else values[:-1] + [name]
    with pytest.raises(ConfigError, match=key):
        load_config(_write(tmp_path, _changed((key,), wrong)), mode="final")


@pytest.mark.parametrize(
    "key",
    [
        "propensity_model",
        "estimated_propensity",
        "cross_fitting",
        "direct_method",
        "oracle_nuisance",
        "policy_learning",
        "clip_weights",
    ],
)
def test_forbidden_options_are_unknown_keys(tmp_path, key):
    with pytest.raises(ConfigError, match=key):
        load_config(_write(tmp_path, {**CANONICAL, key: True}), mode="final")


def test_no_override_surface_for_frozen_constants():
    assert list(inspect.signature(load_config).parameters) == ["path", "mode"]
    for name in ("fit_policy", "estimate_propensity", "oracle_dr", "direct_method"):
        assert not hasattr(config_module, name)
    assert isinstance(load_config(CONFIG_PATH, mode="final"), ExperimentConfig)
