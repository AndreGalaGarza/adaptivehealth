"""T19 tests: repeated-replication runner with fail-closed accounting.

Covers TEST-023/025/032/036 intent: final-plan counts from the plan only (the B=1000 grid
is never executed), a small real smoke run, independent split streams, exact per-replication
9-estimate / 2-fit accounting, an injected middle failure (no retry, no later calls, no
partial replication), malformed / duplicate / split-lineage rejections and sink failures.
"""

from __future__ import annotations

import dataclasses
from pathlib import Path

import pytest

from adaptivehealth import experiment
from adaptivehealth.config import (
    ESTIMATOR_IDS,
    POLICY_IDS,
    ConfigError,
    load_config,
)
from adaptivehealth.experiment import (
    ROWS_PER_REPLICATION,
    run_experiment,
    run_replication,
)
from adaptivehealth.simulation import (
    ExperimentIncompleteError,
    NumericalFitError,
    ProvenanceError,
)

CONFIG = Path(__file__).resolve().parents[1] / "config" / "design_v1.json"
EXP = "t19_test"
B = 3  # small smoke B; 3 sizes x 3 = 9 planned replications


def _smoke(b: int = B, seed: int | None = None):
    config = load_config(CONFIG, mode="smoke")
    changes = {"replications_per_condition": b}
    if seed is not None:
        changes["base_seed"] = seed
    return dataclasses.replace(config, **changes)


@pytest.fixture(scope="module")
def smoke_run():
    """One real small run, collecting sink calls in order."""
    config = _smoke()
    calls: list = []
    run = run_experiment(config, experiment_id=EXP, sink=lambda key, res: calls.append((key, res)))
    return config, run, calls


# --- plan-only counts (no simulation) -------------------------------------------------------


def test_final_plan_counts_without_executing_grid(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("plan_counts must not simulate or run replications")

    monkeypatch.setattr(experiment, "run_replication", forbidden)
    monkeypatch.setattr(experiment, "simulate_batch", forbidden)
    config = load_config(CONFIG, mode="final")
    counts = experiment.plan_counts(config)
    assert counts["replications"] == 3000
    assert counts["estimate_rows"] == 27000
    assert counts["fit_diagnostic_rows"] == 6000
    assert set(counts["estimate_rows_per_condition"]) == {
        ("balanced", 500), ("balanced", 1000), ("balanced", 2000)
    }
    assert all(v == 9000 for v in counts["estimate_rows_per_condition"].values())
    assert all(v == 2000 for v in counts["fit_diagnostic_rows_per_condition"].values())


def test_final_plan_keys_ordered_unique_and_unpaired_by_size():
    keys = list(load_config(CONFIG, mode="final").iter_replications())
    assert len(keys) == len(set(keys)) == 3000
    assert keys == sorted(keys, key=lambda k: ({500: 0, 1000: 1, 2000: 2}[k[1]], k[2]))
    for n in (500, 1000, 2000):
        assert [b for _, m, b in keys if m == n] == list(range(1, 1001))


def test_smoke_plan_counts_match_runner_expectation():
    counts = experiment.plan_counts(_smoke())
    assert (counts["replications"], counts["estimate_rows"], counts["fit_diagnostic_rows"]) == (9, 81, 18)


def test_smoke_config_cannot_reach_final_b():
    with pytest.raises(ConfigError):
        _smoke(1000)


# --- small smoke run: exact accounting ------------------------------------------------------


def test_smoke_run_complete_and_counts(smoke_run):
    config, run, _ = smoke_run
    assert run.complete and run.failure is None and run.status == "all_replications_completed"
    assert run.planned_keys == tuple(config.iter_replications())
    assert run.completed_keys == run.planned_keys
    assert len(run.estimates) == 9 * ROWS_PER_REPLICATION == 81
    assert len(run.fit_diagnostics) == 18


def test_exact_per_replication_9_estimates_and_2_fits(smoke_run):
    _, run, _ = smoke_run
    expected_cells = {(p, e) for p in POLICY_IDS for e in ESTIMATOR_IDS}
    assert len(expected_cells) == 9
    for scenario, n, b in run.planned_keys:
        rows = [r for r in run.estimates if (r.logging_scenario, r.n_train, r.replication_id) == (scenario, n, b)]
        assert len(rows) == 9
        assert {(r.policy, r.estimator) for r in rows} == expected_cells
        assert {r.n_eval for r in rows} == {n}
        assert len({r.evaluation_split_id for r in rows}) == 1  # shared eval batch within b
        fits = [d for d in run.fit_diagnostics if (d.logging_scenario, d.n_train, d.replication_id) == (scenario, n, b)]
        assert sorted(d.model_type for d in fits) == ["full", "reduced"]
        assert {d.evaluation_split_id for d in fits} == {rows[0].evaluation_split_id}


def test_no_cross_size_pooling_and_all_primary_keys_unique(smoke_run):
    _, run, _ = smoke_run
    assert len({r.key for r in run.estimates}) == len(run.estimates)
    for n in (500, 1000, 2000):
        assert sum(r.n_train == n for r in run.estimates) == 9 * B
        assert sorted({r.replication_id for r in run.estimates if r.n_train == n}) == list(range(1, B + 1))
        assert sum(d.n_train == n for d in run.fit_diagnostics) == 2 * B


def test_run_rows_in_strict_plan_order(smoke_run):
    _, run, _ = smoke_run
    order = []
    for r in run.estimates:
        k = (r.logging_scenario, r.n_train, r.replication_id)
        if not order or order[-1] != k:
            order.append(k)
    assert tuple(order) == run.planned_keys


def test_runner_rows_equal_direct_run_replication(smoke_run):
    config, run, _ = smoke_run
    key = ("balanced", 1000, 2)
    direct = run_replication(config, *key, experiment_id=EXP)
    got = tuple(r for r in run.estimates if (r.logging_scenario, r.n_train, r.replication_id) == key)
    assert got == direct.estimates  # no state leaks across replications


# --- independent streams --------------------------------------------------------------------


def test_split_ids_unique_across_every_replication_and_role(smoke_run):
    _, run, calls = smoke_run
    ids = []
    for _, res in calls:
        assert res.train_split_id != res.evaluation_split_id
        ids += [res.train_split_id, res.evaluation_split_id]
    assert len(ids) == 2 * len(run.planned_keys) == len(set(ids))


def test_fit_split_is_train_and_eval_split_matches_rows(smoke_run):
    _, _, calls = smoke_run
    for _, res in calls:
        assert {d.fit_split_id for d in res.fit_diagnostics} == {res.train_split_id}
        assert {d.evaluation_split_id for d in res.fit_diagnostics} == {res.evaluation_split_id}
        assert {r.evaluation_split_id for r in res.estimates} == {res.evaluation_split_id}


def test_replications_are_unpaired_estimates_differ(smoke_run):
    _, run, _ = smoke_run
    by_rep = {}
    for r in run.estimates:
        if (r.policy, r.estimator) == ("never", "ipw"):
            by_rep[(r.n_train, r.replication_id)] = r.estimate
    assert len(by_rep) == 9 and len(set(by_rep.values())) == 9


def test_same_seed_replays_and_different_seed_changes():
    a = run_experiment(_smoke(1, seed=11), experiment_id=EXP)
    b = run_experiment(_smoke(1, seed=11), experiment_id=EXP)
    c = run_experiment(_smoke(1, seed=12), experiment_id=EXP)
    assert a.estimates == b.estimates and a.fit_diagnostics == b.fit_diagnostics
    assert [r.estimate for r in a.estimates] != [r.estimate for r in c.estimates]


# --- injected middle failure ----------------------------------------------------------------


def _inject(monkeypatch, fail_key, error):
    real = experiment.run_replication
    called: list = []

    def wrapper(config, scenario, n, b, *, experiment_id):
        key = (scenario, n, b)
        called.append(key)
        if key == fail_key:
            raise error
        return real(config, scenario, n, b, experiment_id=experiment_id)

    monkeypatch.setattr(experiment, "run_replication", wrapper)
    return called


def test_middle_failure_stops_without_retry_or_later_calls(monkeypatch):
    config = _smoke()
    planned = list(config.iter_replications())
    fail_key = planned[4]  # ("balanced", 1000, 2): strictly in the middle
    called = _inject(
        monkeypatch, fail_key,
        NumericalFitError("injected", experiment_id=EXP, scenario=fail_key[0], n=fail_key[1], b=fail_key[2]),
    )
    sunk: list = []
    run = run_experiment(config, experiment_id=EXP, sink=lambda k, r: sunk.append(k))

    assert called == planned[:5]  # attempted exactly once; nothing after the failure
    assert called.count(fail_key) == 1
    assert not run.complete and run.status == "incomplete"
    assert run.completed_keys == tuple(planned[:4])
    assert sunk == planned[:4]
    # no partial replication: only whole 9/2 blocks of completed keys
    assert len(run.estimates) == 4 * 9 and len(run.fit_diagnostics) == 4 * 2
    assert {(r.logging_scenario, r.n_train, r.replication_id) for r in run.estimates} == set(planned[:4])
    assert fail_key not in {(r.logging_scenario, r.n_train, r.replication_id) for r in run.estimates}

    f = run.failure
    assert f is not None and f.error_type == "NumericalFitError" and f.project_error
    assert (f.experiment_id, f.logging_scenario, f.n_train, f.n_eval, f.replication_id) == (
        EXP, "balanced", 1000, 1000, 2
    )
    assert f.design_version == config.design_version
    assert f.error_context["b"] == 2 and f.error_context["n"] == 1000
    assert f.error_context["experiment_id"] == EXP


def test_unexpected_exception_is_recorded_as_non_project_failure(monkeypatch):
    config = _smoke(2)
    planned = list(config.iter_replications())
    called = _inject(monkeypatch, planned[2], ZeroDivisionError("boom"))
    run = run_experiment(config, experiment_id=EXP)
    assert called == planned[:3]
    assert run.failure is not None
    assert run.failure.error_type == "ZeroDivisionError" and not run.failure.project_error
    assert run.failure.replication_id == planned[2][2]
    assert not run.complete


def test_failure_on_first_replication_yields_empty_incomplete_run(monkeypatch):
    config = _smoke(2)
    planned = list(config.iter_replications())
    called = _inject(monkeypatch, planned[0], RuntimeError("first"))
    run = run_experiment(config, experiment_id=EXP)
    assert called == [planned[0]]
    assert run.estimates == () and run.fit_diagnostics == () and run.completed_keys == ()
    assert not run.complete


def test_keyboard_interrupt_is_not_swallowed(monkeypatch):
    config = _smoke(2)
    _inject(monkeypatch, list(config.iter_replications())[1], KeyboardInterrupt())
    with pytest.raises(KeyboardInterrupt):
        run_experiment(config, experiment_id=EXP)


# --- malformed / duplicate / split-lineage rejections ---------------------------------------


@pytest.fixture(scope="module")
def one_result():
    config = _smoke(1)
    return config, run_replication(config, "balanced", 500, 1, experiment_id=EXP)


def _check(result, config, key=("balanced", 500, 1), seen=None):
    experiment._check_replication_identity(
        result, config, *key, EXP, set() if seen is None else seen
    )


def test_valid_result_passes_identity_check_and_records_splits(one_result):
    config, result = one_result
    seen: set[str] = set()
    _check(result, config, seen=seen)
    assert seen == {result.train_split_id, result.evaluation_split_id}


def test_wrong_row_or_fit_count_rejected(one_result):
    config, result = one_result
    with pytest.raises(ExperimentIncompleteError):
        _check(dataclasses.replace(result, estimates=result.estimates[:-1]), config)
    with pytest.raises(ExperimentIncompleteError):
        _check(dataclasses.replace(result, estimates=result.estimates + result.estimates[:1]), config)
    with pytest.raises(ExperimentIncompleteError):
        _check(dataclasses.replace(result, fit_diagnostics=result.fit_diagnostics[:1]), config)


def test_foreign_replication_key_rejected(one_result):
    config, result = one_result
    with pytest.raises(ProvenanceError):
        _check(result, config, key=("balanced", 500, 2))  # result belongs to b=1
    with pytest.raises(ProvenanceError):
        _check(result, config, key=("balanced", 1000, 1))  # cross-size pooling
    bad_row = dataclasses.replace(result.estimates[0], replication_id=99)
    with pytest.raises(ProvenanceError):
        _check(dataclasses.replace(result, estimates=(bad_row,) + result.estimates[1:]), config)
    bad_fit = dataclasses.replace(result.fit_diagnostics[0], experiment_id="other")
    with pytest.raises(ProvenanceError):
        _check(dataclasses.replace(result, fit_diagnostics=(bad_fit,) + result.fit_diagnostics[1:]), config)


def test_train_eval_split_lineage_collision_rejected(one_result):
    config, result = one_result
    same = dataclasses.replace(result, evaluation_split_id=result.train_split_id)
    with pytest.raises(ProvenanceError):
        _check(same, config)


def test_reused_split_id_across_replications_rejected(one_result):
    config, result = one_result
    for reused in (result.train_split_id, result.evaluation_split_id):
        with pytest.raises(ProvenanceError):
            _check(result, config, seen={reused})


def test_duplicate_primary_keys_rejected_by_row_validator(one_result):
    _, result = one_result
    rows = result.estimates
    with pytest.raises(ExperimentIncompleteError):
        experiment.validate_estimate_rows(rows[:8] + (rows[0],))  # duplicate cell, one missing
    with pytest.raises(ExperimentIncompleteError):
        experiment.validate_estimate_rows(rows + (rows[0],))
    with pytest.raises(ExperimentIncompleteError):
        experiment.validate_estimate_rows(rows[:8])
    experiment.validate_estimate_rows(rows)  # control: valid set accepted


def test_runner_rejects_replayed_result_as_split_reuse(monkeypatch):
    """A runner returning an identical result for two keys must fail closed on the second."""
    config = _smoke(2)
    planned = list(config.iter_replications())
    real = experiment.run_replication
    cache: dict = {}

    def wrapper(cfg, scenario, n, b, *, experiment_id):
        res = real(cfg, "balanced", 500, 1, experiment_id=experiment_id) if "r" not in cache else cache["r"]
        cache["r"] = res
        if (scenario, n, b) == planned[0]:
            return res
        # relabel keys to the requested one but keep the old split IDs
        rows = tuple(dataclasses.replace(r, n_train=n, n_eval=n, replication_id=b) for r in res.estimates)
        fits = tuple(dataclasses.replace(d, n_train=n, n_eval=n, replication_id=b) for d in res.fit_diagnostics)
        return dataclasses.replace(res, estimates=rows, fit_diagnostics=fits)

    monkeypatch.setattr(experiment, "run_replication", wrapper)
    sunk: list = []
    run = run_experiment(config, experiment_id=EXP, sink=lambda k, r: sunk.append(k))
    assert run.completed_keys == (planned[0],) and sunk == [planned[0]]
    assert run.failure is not None and run.failure.error_type == "ProvenanceError"
    assert run.failure.replication_id == planned[1][2] and not run.complete


def test_runner_rejects_result_with_wrong_counts(monkeypatch):
    config = _smoke(1)
    planned = list(config.iter_replications())
    real = experiment.run_replication

    def wrapper(cfg, scenario, n, b, *, experiment_id):
        res = real(cfg, scenario, n, b, experiment_id=experiment_id)
        if (scenario, n, b) == planned[1]:
            return dataclasses.replace(res, estimates=res.estimates[:8])
        return res

    monkeypatch.setattr(experiment, "run_replication", wrapper)
    run = run_experiment(config, experiment_id=EXP)
    assert run.completed_keys == (planned[0],)
    assert run.failure.error_type == "ExperimentIncompleteError"
    assert len(run.estimates) == 9 and len(run.fit_diagnostics) == 2
    assert not run.complete


def test_replication_outside_plan_rejected():
    config = _smoke(1)
    with pytest.raises(ConfigError):
        run_replication(config, "balanced", 750, 1, experiment_id=EXP)
    with pytest.raises(ConfigError):
        run_replication(config, "balanced", 500, 2, experiment_id=EXP)  # b beyond B=1
    with pytest.raises(ConfigError):
        run_replication(config, "unequal", 500, 1, experiment_id=EXP)  # Level 3 not enabled


# --- sink failures --------------------------------------------------------------------------


def test_sink_receives_ordered_validated_results(smoke_run):
    _, run, calls = smoke_run
    assert tuple(k for k, _ in calls) == run.planned_keys
    assert all(len(res.estimates) == 9 and len(res.fit_diagnostics) == 2 for _, res in calls)


def test_sink_failure_is_a_failure_and_stops_run():
    config = _smoke()
    planned = list(config.iter_replications())
    seen: list = []

    def sink(key, result):
        seen.append(key)
        if len(seen) == 3:
            raise OSError("disk full")

    run = run_experiment(config, experiment_id=EXP, sink=sink)
    assert seen == planned[:3]  # no sink call after the failing one
    assert run.failure is not None and run.failure.error_type == "OSError"
    assert not run.failure.project_error and "disk full" in run.failure.message
    assert (run.failure.logging_scenario, run.failure.n_train, run.failure.replication_id) == planned[2]
    # the replication whose sink write failed is not counted as completed or returned
    assert run.completed_keys == tuple(planned[:2])
    assert len(run.estimates) == 2 * 9 and len(run.fit_diagnostics) == 2 * 2
    assert not run.complete and run.status == "incomplete"


def test_sink_failure_does_not_trigger_retry_of_replication(monkeypatch):
    config = _smoke(2)
    planned = list(config.iter_replications())
    called = _inject(monkeypatch, ("never", 0, 0), RuntimeError("unused"))  # counting wrapper only

    def sink(key, result):
        raise OSError("sink down")

    run = run_experiment(config, experiment_id=EXP, sink=sink)
    assert called == [planned[0]]  # attempted once, never retried or continued
    assert run.completed_keys == () and run.estimates == ()
    assert run.failure.error_type == "OSError"


def test_no_sink_run_still_complete_and_explicit_none_equivalent():
    config = _smoke(1)
    a = run_experiment(config, experiment_id=EXP)
    b = run_experiment(config, experiment_id=EXP, sink=None)
    assert a.complete and b.complete and a.estimates == b.estimates
