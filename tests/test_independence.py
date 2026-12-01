"""T04 batch-container and provenance tests; T07 complete simulated batches (end).

Covers the batch-level subset of TEST-013 (role types, split IDs), TEST-020 (propensity
injection) and TEST-022 (empty, misaligned and nonfinite inputs). DEFERRED:
``fit_ols(eval)`` and OLS shape/rank cases (T10), target-action validation (T08/T12)
and "no estimate or partial result saved" (estimator and output tasks).

All arrays are hand-made fixtures, not simulated data.
"""

import dataclasses
import json
from pathlib import Path

import numpy as np
import pytest

from adaptivehealth import simulation
from adaptivehealth.config import (
    ConfigError,
    StreamDescriptor,
    load_config,
    make_stream,
    split_stream_descriptors,
)
from adaptivehealth.simulation import (
    BATCH_COLUMNS,
    assign_actions,
    draw_rewards,
    sample_context,
    simulate_batch,
    EvaluationBatch,
    ExperimentIncompleteError,
    NumericalFitError,
    OutputCollisionError,
    PositivityError,
    ProvenanceError,
    SchemaError,
    TrainingBatch,
    make_batch,
    require_evaluation_batch,
    require_training_batch,
    validate_split_pair,
)

CONFIG_PATH = Path(__file__).resolve().parents[1] / "config" / "design_v1.json"
N = 500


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


def _columns(role="train", scenario="balanced", n=N):
    """Deterministic valid rows covering every (C2, C3, A) cell."""
    index = np.arange(n)
    c2 = (index // 2) % 2
    c3 = (index // 4) % 2
    action = (index % 2).astype(np.int8)
    offset = {"train": 0.0, "eval": 0.25}[role]
    context = np.column_stack([np.linspace(0.0, 60.0, n), c2, c3]).astype(np.float64)
    if scenario == "balanced":
        e1 = np.full(n, 0.5)
    else:
        e1 = np.where(c2 == 1, 0.8, 0.2)
    return {
        "row_id": index.copy(),
        "context": context,
        "A": action,
        "e1": e1,
        "e_logged": action * e1 + (1 - action) * (1.0 - e1),
        "R": 10.0 + offset + (index % 17).astype(np.float64),
    }


def _batch(config, role="train", columns=None, **identity):
    identity = {
        "experiment_id": "fixture-exp",
        "scenario": "balanced",
        "n": N,
        "replication_id": 1,
        **identity,
    }
    if columns is None:
        columns = _columns(role, identity["scenario"], identity["n"])
    return make_batch(config, role=role, columns=columns, **identity)


def _fields(batch):
    return {f.name: getattr(batch, f.name) for f in dataclasses.fields(batch)}


def _mutated(name, position, value, **columns_kwargs):
    columns = _columns(**columns_kwargs)
    columns[name] = columns[name].copy()
    columns[name][position] = value
    return columns


# --- accepted batches ----------------------------------------------------------------


def test_two_sample_batch_descriptors(config):
    train = _batch(config, "train")
    evaluation = _batch(config, "eval")
    for batch, role, role_code in ((train, "train", 0), (evaluation, "eval", 1)):
        record = json.loads(json.dumps(batch.descriptor()))
        lineage = record.pop("seed_lineage")
        assert record == {
            "experiment_id": "fixture-exp",
            "design_version": "design_v1",
            "logging_scenario": "balanced",
            "n_train": 500,
            "n_eval": 500,
            "replication_id": 1,
            "split_role": role,
            "split_id": f"design_v1:balanced:n0500:b0001:{role}",
            "n_rows": 500,
            "base_seed": 8302026,
        }
        assert [s["stage"] for s in lineage] == ["context", "action", "reward"]
        assert [s["spawn_key"] for s in lineage] == [
            [100, 0, 500, 1, role_code, stage] for stage in (0, 1, 2)
        ]
    assert type(train) is TrainingBatch and type(evaluation) is EvaluationBatch
    assert not isinstance(evaluation, TrainingBatch)
    assert train.split_id != evaluation.split_id
    validate_split_pair(train, evaluation)


@pytest.mark.parametrize("n", [500, 1000, 2000])
@pytest.mark.parametrize("scenario", ["balanced", "unequal"])
def test_accepted_batches_are_aligned_on_planned_grid(level3_config, n, scenario):
    batch = _batch(level3_config, scenario=scenario, n=n)
    assert batch.n == n
    assert batch.context.shape == (n, 3)
    for name in ("row_id", "A", "e1", "e_logged", "R"):
        assert getattr(batch, name).shape == (n,)
    assert batch.context.dtype == batch.R.dtype == np.float64
    assert batch.A.dtype == np.int8 and batch.row_id.dtype == np.int64


def test_unequal_observed_action_propensity_cells(level3_config):
    batch = _batch(level3_config, scenario="unequal")
    # Hand table (SPEC §6): (C2, A) -> e_logged.
    for c2, action, expected in ((0, 0, 0.8), (0, 1, 0.2), (1, 0, 0.2), (1, 1, 0.8)):
        cell = (batch.context[:, 1] == c2) & (batch.A == action)
        assert cell.any()
        np.testing.assert_allclose(batch.e_logged[cell], expected, rtol=0, atol=1e-15)


def test_balanced_logged_propensity_is_half(config):
    assert np.array_equal(_batch(config).e_logged, np.full(N, 0.5))


def test_boundaries_and_permuted_row_ids_are_accepted(config):
    columns = _columns()
    columns["context"][:2, 0] = (0.0, 60.0)
    columns["R"][:2] = (np.nextafter(0.0, 1.0), np.nextafter(60.0, 0.0))
    columns["row_id"] = columns["row_id"][::-1]
    columns["A"] = columns["A"].astype(np.int64)
    batch = _batch(config, columns=columns)
    assert batch.row_id[0] == N - 1 and batch.R[0] == columns["R"][0]
    for name in BATCH_COLUMNS:
        assert np.array_equal(getattr(batch, name), columns[name])


def test_small_hand_fixture_is_allowed_by_direct_constructor(config):
    """Formula tests need tiny batches; only make_batch enforces the planned grid."""
    full = _fields(_batch(config, "eval"))
    full.update({name: full[name][:4] for name in BATCH_COLUMNS})
    full["row_id"] = np.arange(4)
    split = "design_v1:balanced:n0004:b0001:eval"
    full.update(
        n_train=4,
        n_eval=4,
        split_id=split,
        seed_lineage=tuple(
            dataclasses.replace(d, n=4, split_id=split, spawn_key=(100, 0, 4, 1, 1, i))
            for i, d in enumerate(full["seed_lineage"])
        ),
    )
    assert EvaluationBatch(**full).n == 4


# --- immutability --------------------------------------------------------------------


def test_batches_are_immutable_private_copies(config):
    columns = _columns()
    batch = _batch(config, columns=columns)
    columns["R"][0] = 59.0
    columns["e_logged"][0] = 0.1
    assert batch.R[0] == 10.0 and batch.e_logged[0] == 0.5
    for name in BATCH_COLUMNS:
        array = getattr(batch, name)
        assert not array.flags.writeable
        with pytest.raises(ValueError):
            array[0] = 0
        with pytest.raises(ValueError):
            array.setflags(write=True)
    for name in ("R", "split_role", "split_id"):
        with pytest.raises(dataclasses.FrozenInstanceError):
            setattr(batch, name, getattr(batch, name))


def test_replace_revalidates(config):
    batch = _batch(config)
    with pytest.raises(PositivityError):
        dataclasses.replace(batch, e_logged=np.full(N, 0.4))
    with pytest.raises(ProvenanceError):
        dataclasses.replace(batch, split_role="eval")


# --- TEST-020: propensity injection --------------------------------------------------


@pytest.mark.parametrize("name", ["e1", "e_logged"])
@pytest.mark.parametrize("value", [0.0, -0.5, 1.5, np.nan, np.inf, -np.inf])
def test_invalid_propensity_values_are_rejected(config, name, value):
    with pytest.raises(PositivityError, match=name):
        _batch(config, columns=_mutated(name, 3, value))


def test_e1_equal_to_one_is_rejected(config):
    with pytest.raises(PositivityError, match="e1"):
        _batch(config, columns=_mutated("e1", 0, 1.0))


@pytest.mark.parametrize("value", [0.4, 1.0, 0.5 + 1e-12])
def test_wrong_logged_propensity_is_rejected(config, value):
    with pytest.raises(PositivityError, match="1 row.*position 7"):
        _batch(config, columns=_mutated("e_logged", 7, value))


def test_using_e1_for_action_zero_is_rejected(level3_config):
    columns = _columns(scenario="unequal")
    columns["e_logged"] = columns["e1"].copy()
    with pytest.raises(PositivityError, match="e_logged"):
        _batch(level3_config, columns=columns, scenario="unequal")


def test_misaligned_propensity_rows_are_rejected(level3_config):
    columns = _columns(scenario="unequal")
    columns["e_logged"] = np.roll(columns["e_logged"], 1)
    with pytest.raises(PositivityError, match="e_logged"):
        _batch(level3_config, columns=columns, scenario="unequal")


@pytest.mark.parametrize("scenario", ["balanced", "unequal"])
def test_self_consistent_but_unknown_logger_is_rejected(level3_config, scenario):
    columns = _columns(scenario=scenario)
    columns["e1"] = np.full(N, 0.3)
    columns["e_logged"] = np.where(columns["A"] == 1, 0.3, 0.7)
    with pytest.raises(PositivityError, match="known"):
        _batch(level3_config, columns=columns, scenario=scenario)


def test_logger_from_other_scenario_is_rejected(level3_config):
    with pytest.raises(PositivityError, match="known"):
        _batch(level3_config, columns=_columns(scenario="unequal"), scenario="balanced")


# --- TEST-022: empty, shape, dtype, range and row-ID fixtures ------------------------


@pytest.mark.parametrize("name", BATCH_COLUMNS)
@pytest.mark.parametrize(
    "transform",
    [
        pytest.param(lambda a: a[:0], id="empty"),
        pytest.param(lambda a: a[:-1], id="short"),
        pytest.param(lambda a: np.concatenate([a, a[:1]]), id="long"),
        pytest.param(lambda a: a[..., np.newaxis], id="extra-dim"),
        pytest.param(lambda a: a[0], id="scalar-or-row"),
    ],
)
def test_misaligned_shapes_are_rejected(config, name, transform):
    columns = _columns()
    columns[name] = np.asarray(transform(columns[name]))
    with pytest.raises(SchemaError, match=f"{name}: shape"):
        _batch(config, columns=columns)


@pytest.mark.parametrize("shape", [(N, 2), (N, 4), (3, N)])
def test_wrong_context_columns_are_rejected(config, shape):
    columns = _columns()
    columns["context"] = np.zeros(shape)
    with pytest.raises(SchemaError, match="context: shape"):
        _batch(config, columns=columns)


@pytest.mark.parametrize(
    "name, dtype, error",
    [
        ("row_id", np.float64, SchemaError),
        ("row_id", bool, SchemaError),
        ("A", np.float64, SchemaError),
        ("A", bool, SchemaError),
        ("context", np.float32, SchemaError),
        ("context", np.int64, SchemaError),
        ("context", object, SchemaError),
        ("R", np.float32, SchemaError),
        ("R", np.int64, SchemaError),
        ("R", str, SchemaError),
        ("e1", np.float32, PositivityError),
        ("e_logged", object, PositivityError),
    ],
)
def test_wrong_dtypes_are_rejected_without_coercion(config, name, dtype, error):
    columns = _columns()
    columns[name] = columns[name].astype(dtype)
    with pytest.raises(error, match=f"{name}: dtype"):
        _batch(config, columns=columns)


@pytest.mark.parametrize("name", BATCH_COLUMNS)
@pytest.mark.parametrize(
    "convert",
    [
        pytest.param(lambda a: a.tolist(), id="list"),
        pytest.param(lambda a: None, id="none"),
        pytest.param(np.ma.masked_array, id="masked"),
    ],
)
def test_non_ndarray_columns_are_rejected(config, name, convert):
    columns = _columns()
    columns[name] = convert(columns[name])
    error = PositivityError if name in ("e1", "e_logged") else SchemaError
    with pytest.raises(error, match=f"{name}: must be a numpy.ndarray"):
        _batch(config, columns=columns)


@pytest.mark.parametrize(
    "name, position, value, message",
    [
        ("context", (0, 0), -1e-9, "C1"),
        ("context", (0, 0), 60.000001, "C1"),
        ("context", (0, 0), np.nan, "finite"),
        ("context", (0, 1), 2.0, "C2"),
        ("context", (0, 1), 0.5, "C2"),
        ("context", (0, 2), -1.0, "C3"),
        ("context", (0, 2), np.inf, "finite"),
        ("A", 0, 2, "A: values"),
        ("A", 0, -1, "A: values"),
        ("R", 0, 0.0, "R: values must lie"),
        ("R", 0, 60.0, "R: values must lie"),
        ("R", 0, -3.0, "R: values must lie"),
        ("R", 0, np.nan, "R: values must be finite"),
        ("R", 0, np.inf, "R: values must be finite"),
        ("row_id", 1, 0, "row_id"),
        ("row_id", 0, -1, "row_id"),
        ("row_id", 0, N, "row_id"),
    ],
)
def test_invalid_values_are_rejected(config, name, position, value, message):
    with pytest.raises(SchemaError, match=message):
        _batch(config, columns=_mutated(name, position, value))


def test_error_carries_run_context(config):
    with pytest.raises(SchemaError) as caught:
        _batch(config, columns=_mutated("R", 0, np.nan), replication_id=12)
    expected = {
        "experiment_id": "fixture-exp",
        "scenario": "balanced",
        "n": 500,
        "b": 12,
        "split_id": "design_v1:balanced:n0500:b0012:train",
    }
    assert caught.value.context == expected
    for value in expected.values():
        assert repr(value) in str(caught.value)


@pytest.mark.parametrize("name", BATCH_COLUMNS)
def test_missing_column_is_rejected(config, name):
    columns = _columns()
    del columns[name]
    with pytest.raises(SchemaError, match="columns"):
        _batch(config, columns=columns)


@pytest.mark.parametrize("extra", ["participant_id", "user_id", "mu", "true_mean"])
def test_participant_identity_and_extra_columns_are_rejected(config, extra):
    columns = {**_columns(), extra: np.arange(N)}
    with pytest.raises(SchemaError, match=extra):
        _batch(config, columns=columns)
    batch = _batch(config)
    assert extra not in _fields(batch)
    with pytest.raises(TypeError):
        TrainingBatch(**_fields(batch), **{extra: np.arange(N)})


# --- identity, role and seed-lineage barriers (TEST-013 subset) ----------------------


@pytest.mark.parametrize(
    "change, error",
    [
        ({"experiment_id": ""}, SchemaError),
        ({"experiment_id": "  "}, SchemaError),
        ({"experiment_id": None}, SchemaError),
        ({"design_version": "design_v2"}, ProvenanceError),
        ({"logging_scenario": "other"}, SchemaError),
        ({"logging_scenario": "unequal"}, ProvenanceError),
        ({"n_train": 1000}, SchemaError),
        ({"n_eval": 0}, SchemaError),
        ({"n_train": 500.0}, SchemaError),
        ({"n_train": 1000, "n_eval": 1000}, ProvenanceError),
        ({"replication_id": 0}, SchemaError),
        ({"replication_id": 1001}, SchemaError),
        ({"replication_id": True}, SchemaError),
        ({"replication_id": 2}, ProvenanceError),
        ({"split_role": "eval"}, ProvenanceError),
        ({"split_role": "test"}, ProvenanceError),
        ({"split_id": "design_v1:balanced:n0500:b0001:eval"}, ProvenanceError),
        ({"split_id": "design_v1:balanced:n0500:b0002:train"}, ProvenanceError),
        ({"split_id": ""}, ProvenanceError),
    ],
)
def test_mismatched_identity_is_rejected(config, change, error):
    with pytest.raises(error):
        TrainingBatch(**{**_fields(_batch(config)), **change})


def test_training_data_cannot_be_relabelled_across_types(config):
    with pytest.raises(ProvenanceError):
        EvaluationBatch(**_fields(_batch(config, "train")))
    with pytest.raises(ProvenanceError):
        TrainingBatch(**_fields(_batch(config, "eval")))


def test_base_and_spoofed_subclasses_cannot_be_built(config):
    batch = _batch(config)
    base = TrainingBatch.__mro__[1]

    class SpoofedTraining(TrainingBatch):
        pass

    for cls in (base, SpoofedTraining):
        with pytest.raises(ProvenanceError, match="exactly"):
            cls(**_fields(batch))


def _streams(config, **change):
    key = {"scenario": "balanced", "n": N, "replication_id": 1, "role": "train", **change}
    return tuple(split_stream_descriptors(config, **key).values())


@pytest.mark.parametrize(
    "lineage",
    [
        pytest.param(lambda c: (), id="missing"),
        pytest.param(lambda c: _streams(c)[:2], id="two-streams"),
        pytest.param(lambda c: list(_streams(c)), id="list"),
        pytest.param(lambda c: _streams(c)[::-1], id="stage-order"),
        pytest.param(lambda c: (_streams(c)[0],) * 3, id="repeated-stream"),
        pytest.param(lambda c: _streams(c, role="eval"), id="eval-streams"),
        pytest.param(lambda c: _streams(c, replication_id=2), id="other-replication"),
        pytest.param(lambda c: _streams(c, n=1000), id="other-size"),
        pytest.param(
            lambda c: _streams(c)[:2] + (dataclasses.replace(_streams(c)[2], base_seed=1),),
            id="mixed-seed",
        ),
        pytest.param(
            lambda c: _streams(c)[:2]
            + (dataclasses.replace(_streams(c)[2], spawn_key=(100, 0, 500, 1, 1, 2)),),
            id="forged-key",
        ),
        pytest.param(lambda c: tuple(d.to_dict() for d in _streams(c)), id="dicts"),
    ],
)
def test_invalid_seed_lineage_is_rejected(config, lineage):
    fields = {**_fields(_batch(config)), "seed_lineage": lineage(config)}
    with pytest.raises(ProvenanceError, match="seed_lineage"):
        TrainingBatch(**fields)


@pytest.mark.parametrize(
    "identity",
    [
        {"scenario": "unequal"},
        {"n": 750},
        {"replication_id": 1001},
        {"role": "test"},
    ],
)
def test_make_batch_rejects_unplanned_splits(config, identity):
    key = {"experiment_id": "x", "scenario": "balanced", "n": N, "replication_id": 1}
    key = {**key, "role": "train", **identity}
    with pytest.raises(ConfigError):
        make_batch(config, columns=_columns(), **key)


def test_role_barriers(config):
    train, evaluation = _batch(config, "train"), _batch(config, "eval")
    assert require_training_batch(train) is train
    assert require_evaluation_batch(evaluation) is evaluation
    for wrong in (evaluation, _columns(), None):
        with pytest.raises(ProvenanceError, match="expected TrainingBatch"):
            require_training_batch(wrong)
    with pytest.raises(ProvenanceError, match="expected EvaluationBatch") as caught:
        require_evaluation_batch(train)
    assert caught.value.context["split_id"] == train.split_id


def test_swapped_or_same_role_pairs_are_rejected(config):
    train, evaluation = _batch(config, "train"), _batch(config, "eval")
    for pair in ((evaluation, train), (train, train), (evaluation, evaluation)):
        with pytest.raises(ProvenanceError):
            validate_split_pair(*pair)


@pytest.mark.parametrize(
    "identity, name",
    [
        ({"experiment_id": "other"}, "experiment_id"),
        ({"replication_id": 2}, "replication_id"),
        ({"n": 1000}, "n_train"),
        ({"scenario": "unequal"}, "logging_scenario"),
    ],
)
def test_pair_from_different_runs_is_rejected(level3_config, identity, name):
    train = _batch(level3_config, "train")
    evaluation = _batch(level3_config, "eval", **identity)
    with pytest.raises(ProvenanceError, match=name):
        validate_split_pair(train, evaluation)


def test_pair_with_different_base_seed_is_rejected(config):
    train, evaluation = _batch(config, "train"), _batch(config, "eval")
    lineage = tuple(dataclasses.replace(d, base_seed=1) for d in evaluation.seed_lineage)
    other = dataclasses.replace(evaluation, seed_lineage=lineage)
    with pytest.raises(ProvenanceError, match="base_seed"):
        validate_split_pair(train, other)


def test_same_data_in_both_roles_is_rejected(config):
    train = _batch(config, "train")
    reused = _batch(config, "eval", columns=_columns("train"))
    with pytest.raises(ProvenanceError, match="identical"):
        validate_split_pair(train, reused)


@pytest.mark.parametrize(
    "error, base",
    [
        (SchemaError, ValueError),
        (ProvenanceError, ValueError),
        (PositivityError, ValueError),
        (NumericalFitError, ArithmeticError),
        (ExperimentIncompleteError, RuntimeError),
        (OutputCollisionError, FileExistsError),
    ],
)
def test_spec_error_hierarchy(error, base):
    assert issubclass(error, base)
    raised = error("boom", b=3)
    assert str(raised) == "boom [b=3]" and raised.context["b"] == 3
    assert str(error("boom")) == "boom"


def test_building_batches_writes_nothing(config, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    validate_split_pair(_batch(config, "train"), _batch(config, "eval"))
    assert list(tmp_path.iterdir()) == []


# --- T07: complete simulated batches (TEST-013/TEST-022 subsets, REQ-015) ------------


def _simulate(config, role="train", scenario="balanced", n=N, b=1, exp="exp-t07"):
    return simulate_batch(config, scenario, n, b, role, experiment_id=exp)


def test_simulated_pair_is_typed_valid_and_independent(config, record_property):
    train, evaluation = _simulate(config, "train"), _simulate(config, "eval")
    assert type(train) is TrainingBatch and type(evaluation) is EvaluationBatch
    validate_split_pair(train, evaluation)
    for batch in (train, evaluation):
        assert batch.context.shape == (N, 3) and batch.R.shape == (N,)
        assert ((batch.R > 0) & (batch.R < 60)).all()
        assert np.array_equal(batch.row_id, np.arange(N))
        assert np.array_equal(batch.e_logged, np.full(N, 0.5))
        assert set(np.unique(batch.A)) == {0, 1}
        ones = int(batch.A.sum())
        record_property(
            "screen",
            f"G1 sample {batch.split_id}: n={batch.n} A1={ones} A0={batch.n - ones} "
            f"mean(R)={batch.R.mean():.6f} min(R)={batch.R.min():.6f} "
            f"max(R)={batch.R.max():.6f} mean(C1)={batch.context[:, 0].mean():.6f} "
            f"keys={[d.spawn_key for d in batch.seed_lineage]}",
        )
    for name in ("context", "A", "R"):
        assert not np.array_equal(getattr(train, name), getattr(evaluation, name))


@pytest.mark.parametrize("role", ["train", "eval"])
def test_each_stage_uses_only_its_own_stream(config, role):
    batch = _simulate(config, role, b=7)

    def stream(stage):
        return make_stream(config, "balanced", N, 7, role, stage)

    context = sample_context(stream("context"), N)
    assignment = assign_actions(stream("action"), context, "balanced")
    rewards = draw_rewards(stream("reward"), context, assignment.actions)
    assert np.array_equal(batch.context, context)
    assert np.array_equal(batch.A, assignment.actions)
    assert np.array_equal(batch.e1, assignment.e1)
    assert np.array_equal(batch.R, rewards)


def test_same_key_replays_and_different_keys_differ(level3_config, tmp_path):
    first = _simulate(level3_config, "eval", "unequal", 1000, 3)
    again = _simulate(level3_config, "eval", "unequal", 1000, 3)
    for name in BATCH_COLUMNS:
        assert np.array_equal(getattr(first, name), getattr(again, name))
    assert first.descriptor() == again.descriptor()
    neighbours = [
        ("train", "unequal", 1000, 3),
        ("eval", "balanced", 1000, 3),
        ("eval", "unequal", 2000, 3),
        ("eval", "unequal", 1000, 4),
    ]
    for args in neighbours:
        other = _simulate(level3_config, *args)
        assert not np.array_equal(first.R, other.R[: first.n]), args
    raw = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    raw.update(level3_enabled=True, base_seed=1)
    path = tmp_path / "seed1.json"
    path.write_text(json.dumps(raw), encoding="utf-8")
    reseeded = _simulate(load_config(path, mode="final"), "eval", "unequal", 1000, 3)
    assert reseeded.base_seed == 1 and not np.array_equal(first.R, reseeded.R)


def test_unequal_batch_has_observed_action_propensities(level3_config):
    batch = _simulate(level3_config, scenario="unequal")
    for c2, action, expected in ((0, 0, 0.8), (0, 1, 0.2), (1, 0, 0.2), (1, 1, 0.8)):
        cell = (batch.context[:, 1] == c2) & (batch.A == action)
        assert cell.any()
        np.testing.assert_allclose(batch.e_logged[cell], expected, rtol=0, atol=1e-15)


@pytest.mark.parametrize(
    "args",
    [
        ("train", "unequal", N, 1),  # Level 3 not enabled
        ("train", "balanced", 750, 1),
        ("train", "balanced", N, 0),
        ("train", "balanced", N, 1001),
        ("test", "balanced", N, 1),
    ],
)
def test_unplanned_splits_are_rejected_before_drawing(config, args):
    with pytest.raises(ConfigError):
        _simulate(config, *args)


def test_smoke_config_only_simulates_planned_replications():
    smoke = load_config(CONFIG_PATH, mode="smoke")
    assert _simulate(smoke).n == N
    with pytest.raises(ConfigError, match="replication_id"):
        _simulate(smoke, b=2)


@pytest.mark.parametrize("exp", ["", "   ", None, 3])
def test_bad_experiment_id_is_rejected(config, exp):
    with pytest.raises(SchemaError, match="experiment_id"):
        _simulate(config, exp=exp)


def test_failed_reward_draw_raises_with_context_and_no_redraw(config, monkeypatch):
    calls = []

    class BadBeta(np.random.Generator):
        def beta(self, a, b, size=None):
            calls.append(1)
            return np.ones(np.shape(a))  # R = 60: outside the open support

    original = StreamDescriptor.generator

    def generator(self):
        if self.stage != "reward":
            return original(self)
        return BadBeta(np.random.PCG64(0))

    monkeypatch.setattr(StreamDescriptor, "generator", generator)
    with pytest.raises(SchemaError, match="outside") as caught:
        _simulate(config, "eval", b=5)
    assert calls == [1]
    assert caught.value.context["split_id"] == "design_v1:balanced:n0500:b0005:eval"


def test_simulation_writes_nothing_and_keeps_global_rng(config, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    np.random.seed(3)
    state = np.random.get_state()
    _simulate(config, "train", n=2000)
    after = np.random.get_state()
    assert np.array_equal(state[1], after[1]) and state[2:] == after[2:]
    assert list(tmp_path.iterdir()) == []


def test_simulate_batch_surface():
    assert hasattr(simulation, "simulate_batch")
    for name in ("clip", "redraw", "resample", "normal"):
        assert not any(name in attr.lower() for attr in dir(simulation)), name


@pytest.mark.parametrize("model_type", ["full", "reduced"])
def test_t11_reward_perturbation_and_lineage(config, model_type):
    from adaptivehealth.estimators import fit_ols, predict_counterfactual
    train = _simulate(config, "train", b=1)
    evaluation = _simulate(config, "eval", b=1)
    changed = dataclasses.replace(evaluation, R=60.0 - evaluation.R)
    first, second = fit_ols(train, model_type), fit_ols(train, model_type)
    a = predict_counterfactual(first, evaluation)
    b = predict_counterfactual(second, changed)
    np.testing.assert_array_equal(first.coefficients, second.coefficients)
    np.testing.assert_array_equal(a.m_hat_by_action, b.m_hat_by_action)
    np.testing.assert_array_equal(a.observed, b.observed)
    for policy in a.by_policy:
        np.testing.assert_array_equal(a.by_policy[policy], b.by_policy[policy])
    assert train.split_id != evaluation.split_id
    assert not ({d.spawn_key for d in train.seed_lineage} & {d.spawn_key for d in evaluation.seed_lineage})
    with pytest.raises(ProvenanceError):
        fit_ols(evaluation, model_type)
    with pytest.raises(ProvenanceError):
        predict_counterfactual(first, train)
    with pytest.raises(ProvenanceError):
        predict_counterfactual(first, _simulate(config, "eval", b=2))
    with pytest.raises(ProvenanceError):
        predict_counterfactual(dataclasses.replace(first, fit_seed_lineage=()), evaluation)
    altered_seed = tuple(dataclasses.replace(d, base_seed=d.base_seed + 1) for d in evaluation.seed_lineage)
    with pytest.raises(ProvenanceError):
        predict_counterfactual(first, dataclasses.replace(evaluation, seed_lineage=altered_seed))
