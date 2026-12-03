"""T18 single-run integration and failure-injection gate (G4 technical evidence).

SPEC TEST IDs exercised here (testable subset at T18):

* TEST-024  nine rows share one evaluation split; structural pairing audit of the real
            replication path (one train + one eval simulation, same objects everywhere).
* TEST-031  exact roundtrip of the saved smoke tables; malformed field/type/duplicate/
            NaN/version fixtures rejected.
* TEST-033  two separately identified runs; overwrite and mixed-run merge refused.
* TEST-035  validation.json honesty: mandatory IDs must be accounted for;
            unresolved core checks block ``complete_core``, while later deliverable
            checks can be explicitly deferred. Seeded stochastic screens remain T21.
* TEST-036  zero propensity, rank-deficient train fixture and a late estimator failure
            injected after earlier valid steps: run ``failed``, (s, n, b) captured,
            failures.json + contextual log, no partial replication, no complete label.
* TEST-047  CLI smoke in a clean directory; no half-written output after an injected
            commit failure. Final-mode (B=1000) plan/run is DEFERRED (T19+/T22).

Also: deterministic byte-level replay of the saved smoke ``evidence/t17-smoke-20261202``
and recomputation of all nine estimates from independently written IPW/DR/OLS
formulas against the fixed truths 16, 19, 19.5. No single-draw closeness to truth is
asserted. Nothing here is human G4 approval.
"""

from __future__ import annotations

import copy
import dataclasses
import errno
import hashlib
import logging
import math
import shutil
from pathlib import Path

import numpy as np
import pytest

from adaptivehealth import estimators, experiment, outputs, run
from adaptivehealth.config import ConfigError, load_config
from adaptivehealth.experiment import (
    EstimateRecord,
    FitDiagnosticRecord,
    record_failure,
    validate_estimate_rows,
)
from adaptivehealth.outputs import (
    RunOutput,
    decode_csv,
    encode_csv,
    read_run_outputs,
    write_run_outputs,
)
from adaptivehealth.simulation import (
    BATCH_COLUMNS,
    EvaluationBatch,
    ExperimentIncompleteError,
    NumericalFitError,
    OutputCollisionError,
    PositivityError,
    ProvenanceError,
    SchemaError,
    TrainingBatch,
    make_batch,
)

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "design_v1.json"
SAVED = ROOT / "evidence" / "t17-smoke-20261202"
SAVED_ID = SAVED.name
SAVED_SEED = 8302026
GIT = {"revision": "unavailable", "dirty": "unavailable"}
ENV = {"python": "x", "platform": "x", "packages": {}, "blas": "unavailable"}

# Hand-coded from SPEC (not imported from the implementation).
TRUTH = {"never": 16.0, "always": 19.0, "available": 19.5}
POLICIES = ("never", "always", "available")
ESTIMATORS = ("ipw", "dr_full", "dr_reduced")
EST_COLUMNS = (
    "experiment_id", "design_version", "logging_scenario", "n_train", "n_eval",
    "replication_id", "evaluation_split_id", "policy", "policy_version", "estimator",
    "estimate", "true_value", "error", "squared_error",
)


def _smoke(seed: int = SAVED_SEED):
    # mirrors run.main: load in smoke mode, then set the base seed (re-validated)
    return dataclasses.replace(load_config(CONFIG, mode="smoke"), base_seed=seed)


def _files(root: Path) -> list[str]:
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file())


# --- saved smoke and deterministic replay ------------------------------------------------


@pytest.fixture(scope="module")
def saved_run():
    return read_run_outputs(SAVED)  # verifies hashes, schemas, lineage and status honesty


@pytest.fixture(scope="module")
def replay_dir(tmp_path_factory, saved_run):
    manifest = saved_run["manifest"]
    root = tmp_path_factory.mktemp("t18_replay") / SAVED_ID
    status, _ = run.run_smoke(
        _smoke(manifest["base_seed"]), root,
        git_state=manifest["git"], environment=manifest["environment"],
        created_utc=manifest["created_utc"], max_replications=run.SAVED_SMOKE_REPLICATIONS,
    )
    assert status == "smoke_only"
    return root


def test_saved_smoke_verifies_and_claims_no_validation(saved_run):
    manifest, validation = saved_run["manifest"], saved_run["validation"]
    assert manifest["run_status"] == "smoke_only" and manifest["mode"] == "smoke"
    assert manifest["base_seed"] == SAVED_SEED
    assert manifest["validation_status"] == validation["status"] == "incomplete"
    assert validation["tests"] == [] and validation["failing_run_keys"] == []
    assert "failures" not in saved_run and "summaries" not in saved_run
    counts = manifest["counts"]
    assert (counts["estimates"], counts["fit_diagnostics"], counts["replications_present"]) == (9, 2, 1)
    assert counts["replications_planned"] == 1 and counts["replications_expected"] == 3


def test_saved_smoke_replays_byte_identically(saved_run, replay_dir, record_property):
    saved_env = saved_run["manifest"]["environment"]
    env = outputs.collect_environment()
    if env["packages"]["numpy"] != saved_env["packages"]["numpy"] or env["blas"] != saved_env["blas"]:
        pytest.skip(
            f"replay contract is same-environment only: numpy/BLAS {env['packages']['numpy']}/"
            f"{env['blas']} differ from saved {saved_env['packages']['numpy']}/{saved_env['blas']}"
        )
    files = _files(SAVED)
    assert files == _files(replay_dir)
    for rel in files:
        assert (replay_dir / rel).read_bytes() == (SAVED / rel).read_bytes(), rel
    estimates = read_run_outputs(replay_dir)["estimates"]
    record_property("screen", f"T18 replay of {SAVED_ID}: {len(files)} files byte-identical; " + "; ".join(
        f"{r['policy']}/{r['estimator']}={r['estimate']!r}" for r in estimates))


# --- TEST-024 pairing and lineage audit on the real replication path ---------------------

_SPIED = ("simulate_batch", "fit_ols", "predict_counterfactual", "estimate_ipw", "estimate_dr")


def _spy(mp) -> list[tuple[str, tuple, dict]]:
    calls: list[tuple[str, tuple, dict]] = []
    for name in _SPIED:
        real = getattr(experiment, name)

        def wrapper(*args, _real=real, _name=name, **kwargs):
            calls.append((_name, args, kwargs))
            return _real(*args, **kwargs)

        mp.setattr(experiment, name, wrapper)
    return calls


def _args(calls, name):
    return [a for n, a, _ in calls if n == name]


def _pairing_problems(calls) -> list[str]:
    """Structural TEST-024 audit: one train and one eval split, reused everywhere."""
    problems = []
    roles = [a[4] for a in _args(calls, "simulate_batch")]
    if roles != ["train", "eval"]:
        problems.append(f"simulate_batch roles {roles}")
    evals = {id(a[0]) for a in _args(calls, "estimate_ipw") + _args(calls, "estimate_dr")}
    evals |= {id(a[1]) for a in _args(calls, "predict_counterfactual")}
    trains = {id(a[0]) for a in _args(calls, "fit_ols")}
    if len(evals) != 1:
        problems.append(f"{len(evals)} distinct evaluation batch objects")
    if len(trains) != 1:
        problems.append(f"{len(trains)} distinct training batch objects")
    if evals & trains:
        problems.append("one batch used for both fitting and evaluation")
    return problems


@pytest.fixture(scope="module")
def audited():
    config = _smoke()
    with pytest.MonkeyPatch.context() as mp:
        calls = _spy(mp)
        result = experiment.run_replication(config, "balanced", 500, 1, experiment_id="t18_audit")
    train = _args(calls, "fit_ols")[0][0]
    evaluation = _args(calls, "estimate_ipw")[0][0]
    return config, result, calls, train, evaluation


def test_nine_rows_reference_one_evaluation_split(audited):
    _, result, calls, train, evaluation = audited
    assert _pairing_problems(calls) == []
    rows = result.estimates
    assert len(rows) == 9
    assert [(r.policy, r.estimator) for r in rows] == [(p, e) for p in POLICIES for e in ESTIMATORS]
    assert {r.evaluation_split_id for r in rows} == {"design_v1:balanced:n0500:b0001:eval"}
    assert result.evaluation_split_id == evaluation.split_id == "design_v1:balanced:n0500:b0001:eval"
    assert result.train_split_id == train.split_id == "design_v1:balanced:n0500:b0001:train"
    assert {(r.experiment_id, r.logging_scenario, r.n_train, r.n_eval, r.replication_id) for r in rows} == {
        ("t18_audit", "balanced", 500, 500, 1)}
    assert np.array_equal(evaluation.row_id, np.arange(500))
    # call counts: 3 IPW, 6 DR, 2 fits, 2 prediction passes (one per model)
    assert [len(_args(calls, n)) for n in _SPIED] == [2, 2, 2, 3, 6]
    # every estimator saw the target actions of its policy on the SAME eval rows, in order
    c2 = evaluation.context[:, 1]
    hand = {"never": np.zeros(500), "always": np.ones(500), "available": (c2 == 1.0).astype(float)}
    for policy, args in zip(POLICIES, _args(calls, "estimate_ipw")):
        assert np.array_equal(args[1], hand[policy])
    dr = _args(calls, "estimate_dr")
    assert [a[2].model_type for a in dr] == ["full", "reduced"] * 3
    for i, args in enumerate(dr):
        assert np.array_equal(args[1], hand[POLICIES[i // 2]])


def _design(context: np.ndarray, actions: np.ndarray, full: bool) -> np.ndarray:
    c1, c2, c3 = context[:, 0], context[:, 1], context[:, 2]
    a = actions.astype(np.float64)
    columns = [np.ones(len(a)), c1, c2, c3, a] + ([a * c2, a * c3] if full else [])
    return np.column_stack(columns)


def test_nine_estimates_match_independent_formulas_and_fixed_truth(audited, record_property):
    _, result, _, train, evaluation = audited
    n = evaluation.n
    rows = np.arange(n)
    A, R, e = evaluation.A.astype(np.int64), evaluation.R, evaluation.e_logged
    # balanced known logger: P(observed A | C) = 0.5 for both A=1 and A=0
    assert np.array_equal(e, np.full(n, 0.5)) and np.array_equal(train.e_logged, np.full(n, 0.5))
    targets = {"never": np.zeros(n, np.int64), "always": np.ones(n, np.int64),
               "available": (evaluation.context[:, 1] == 1.0).astype(np.int64)}
    expected = {(p, "ipw"): float(np.mean((A == t) * R / e)) for p, t in targets.items()}
    for full, name in ((True, "dr_full"), (False, "dr_reduced")):
        beta = np.linalg.lstsq(_design(train.context, train.A, full), train.R, rcond=None)[0]
        m = np.column_stack([_design(evaluation.context, np.full(n, a), full) @ beta for a in (0, 1)])
        for p, t in targets.items():
            expected[(p, name)] = float(np.mean(m[rows, t] + (A == t) * (R - m[rows, A]) / e))
    screens = []
    for r in result.estimates:
        assert r.true_value == TRUTH[r.policy]  # analytic population truth, never sample-based
        assert math.isfinite(r.estimate)
        assert r.estimate == pytest.approx(expected[(r.policy, r.estimator)], rel=0, abs=1e-9)
        assert r.error == r.estimate - r.true_value and r.squared_error == r.error ** 2
        screens.append(f"{r.policy}/{r.estimator}={r.estimate:.6f} (independent "
                       f"{expected[(r.policy, r.estimator)]:.6f}, truth {r.true_value})")
    record_property("screen", "T18 one-draw audit (no closeness claimed): " + "; ".join(screens))


def test_nuisance_fits_use_train_only_and_streams_are_independent(audited):
    _, result, calls, train, evaluation = audited
    assert type(train) is TrainingBatch and type(evaluation) is EvaluationBatch
    fits = _args(calls, "fit_ols")
    assert [a[1] for a in fits] == ["full", "reduced"] and all(a[0] is train for a in fits)
    assert all(a[1] is evaluation for a in _args(calls, "predict_counterfactual"))
    assert all(a[0] is evaluation for a in _args(calls, "estimate_ipw") + _args(calls, "estimate_dr"))
    assert {d.spawn_key for d in train.seed_lineage} == {(100, 0, 500, 1, 0, s) for s in (0, 1, 2)}
    assert {d.spawn_key for d in evaluation.seed_lineage} == {(100, 0, 500, 1, 1, s) for s in (0, 1, 2)}
    assert not np.array_equal(train.context, evaluation.context)
    for diag in result.fit_diagnostics:
        assert diag.fit_split_id == train.split_id and diag.evaluation_split_id == evaluation.split_id
        assert diag.rank == {"full": 7, "reduced": 5}[diag.model_type]
    # fitted DR has no route to the true conditional mean
    assert not hasattr(estimators, "mu") and not hasattr(estimators, "reward_moments")
    with pytest.raises(ProvenanceError):
        estimators.fit_ols(evaluation, "full")


def test_pairing_audit_detects_regenerated_evaluation_data(audited):
    """Negative fixture: rows alone cannot reveal a regenerated (identical) eval split."""
    config, reference, _, _, _ = audited
    with pytest.MonkeyPatch.context() as mp:
        calls = _spy(mp)
        sim, ipw = experiment.simulate_batch, experiment.estimate_ipw

        def regenerating_ipw(evaluation, targets):
            fresh = sim(config, evaluation.logging_scenario, evaluation.n,
                        evaluation.replication_id, "eval", experiment_id=evaluation.experiment_id)
            return ipw(fresh, targets)

        mp.setattr(experiment, "estimate_ipw", regenerating_ipw)
        result = experiment.run_replication(config, "balanced", 500, 1, experiment_id="t18_audit")
    problems = _pairing_problems(calls)
    assert any("simulate_batch roles" in p for p in problems)
    assert any("distinct evaluation batch objects" in p for p in problems)
    # deterministic streams make the values identical, hence the structural audit
    assert [r.estimate for r in result.estimates] == [r.estimate for r in reference.estimates]


def test_rows_from_another_split_or_cell_are_rejected(audited):
    rows = list(audited[1].estimates)
    validate_estimate_rows(tuple(rows))
    other_split = rows[:]
    other_split[4] = dataclasses.replace(rows[4], evaluation_split_id="design_v1:balanced:n0500:b0002:eval")
    with pytest.raises(ProvenanceError):
        validate_estimate_rows(tuple(other_split))
    with pytest.raises(ExperimentIncompleteError):
        validate_estimate_rows(tuple(rows[:8]))
    with pytest.raises(ExperimentIncompleteError):
        validate_estimate_rows(tuple(rows[:8] + [rows[0]]))
    with pytest.raises(SchemaError):
        validate_estimate_rows(tuple(rows[:8] + [dataclasses.replace(rows[8], estimator="dm")]))
    shifted = rows[0].true_value + 0.5  # e.g. a sample-based "truth"
    err = rows[0].estimate - shifted
    wrong_truth = dataclasses.replace(rows[0], true_value=shifted, error=err, squared_error=err ** 2)
    with pytest.raises(SchemaError):
        validate_estimate_rows(tuple([wrong_truth] + rows[1:]))


# --- TEST-036 failure injection after earlier valid steps --------------------------------


def _rebuild(config, batch, mutate):
    """Rebuild a real batch through the real constructor after mutating its columns."""
    columns = {name: np.array(getattr(batch, name)) for name in BATCH_COLUMNS}
    mutate(columns)
    return make_batch(
        config, experiment_id=batch.experiment_id, scenario=batch.logging_scenario, n=batch.n,
        replication_id=batch.replication_id, role=batch.split_role, columns=columns,
    )


def _zero_propensity(columns):
    columns["e_logged"][0] = 0.0


def _constant_c2(columns):
    columns["context"][:, 1] = 0.0  # C2 and A*C2 columns become identically zero


def _inject(mp, role, at_n, mutate, log):
    real = experiment.simulate_batch

    def patched(config, scenario, n, b, split_role, *, experiment_id):
        log.append((n, split_role))
        batch = real(config, scenario, n, b, split_role, experiment_id=experiment_id)
        if split_role == role and n == at_n:
            return _rebuild(config, batch, mutate)
        return batch

    mp.setattr(experiment, "simulate_batch", patched)


def _assert_failed_run(root, caplog, *, eid, n_failed, error_type, persisted):
    data = read_run_outputs(root)
    manifest, validation = data["manifest"], data["validation"]
    assert manifest["run_status"] == "failed" and manifest["validation_status"] == "fail"
    assert validation["status"] == "fail" and validation["tests"] == []
    assert validation["failing_run_keys"] == [f"balanced:{n_failed}:1"]
    assert "summaries" not in data
    (failure,) = data["failures"]["failures"]
    assert (failure["experiment_id"], failure["design_version"], failure["logging_scenario"],
            failure["n_train"], failure["n_eval"], failure["replication_id"]) == (
        eid, "design_v1", "balanced", n_failed, n_failed, 1)
    assert failure["error_type"] == error_type
    assert sorted({r["n_train"] for r in data["estimates"]}) == persisted
    assert sorted({r["n_train"] for r in data["fit_diagnostics"]}) == persisted
    counts = manifest["counts"]
    assert counts["estimates"] == 9 * len(persisted) and counts["fit_diagnostics"] == 2 * len(persisted)
    assert counts["replications_expected"] == 3  # configured plan stays recorded
    assert (f"experiment_id={eid} scenario=balanced n={n_failed} b=1 error_type={error_type}"
            in caplog.text)
    return data, failure


def test_zero_propensity_after_valid_replication_fails_closed(tmp_path, monkeypatch, caplog, record_property):
    config, eid = _smoke(), "t18_zero_e"
    reference = experiment.run_replication(config, "balanced", 500, 1, experiment_id=eid)
    sims: list = []
    _inject(monkeypatch, "eval", 1000, _zero_propensity, sims)
    with caplog.at_level(logging.ERROR, logger="adaptivehealth.run"):
        status, _ = run.run_smoke(config, tmp_path / eid, git_state=GIT, environment=ENV)
    assert status == "failed"
    # no retry, redraw or reseed; n=2000 is never attempted
    assert sims == [(500, "train"), (500, "eval"), (1000, "train"), (1000, "eval")]
    data, failure = _assert_failed_run(tmp_path / eid, caplog, eid=eid, n_failed=1000,
                                       error_type="PositivityError", persisted=[500])
    assert failure["project_error"] is True and "e_logged" in failure["message"]
    assert failure["error_context"] == {"experiment_id": eid, "scenario": "balanced", "n": 1000,
                                        "b": 1, "split_id": "design_v1:balanced:n1000:b0001:eval"}
    persisted = {(r["policy"], r["estimator"]): r["estimate"] for r in data["estimates"]}
    assert persisted == {(r.policy, r.estimator): r.estimate for r in reference.estimates}
    record_property("screen", f"T18 zero-e injection: failed key balanced:1000:1, {failure['message']}")


def test_rank_deficient_train_fixture_late_in_plan_fails_closed(tmp_path, monkeypatch, caplog, record_property):
    config, eid = _smoke(), "t18_rank"
    sims: list = []
    _inject(monkeypatch, "train", 2000, _constant_c2, sims)
    with caplog.at_level(logging.ERROR, logger="adaptivehealth.run"):
        status, _ = run.run_smoke(config, tmp_path / eid, git_state=GIT, environment=ENV)
    assert status == "failed"
    assert sims == [(n, role) for n in (500, 1000, 2000) for role in ("train", "eval")]
    _, failure = _assert_failed_run(tmp_path / eid, caplog, eid=eid, n_failed=2000,
                                    error_type="NumericalFitError", persisted=[500, 1000])
    assert failure["project_error"] is True
    assert "numerical rank 5 < p=7" in failure["message"]
    assert failure["error_context"] == {"experiment_id": eid, "scenario": "balanced", "n": 2000,
                                        "b": 1, "split_id": "design_v1:balanced:n2000:b0001:train"}
    record_property("screen", f"T18 rank injection: failed key balanced:2000:1, {failure['message']}")


def test_late_estimator_failure_discards_partial_replication(tmp_path, monkeypatch, caplog):
    config, eid = _smoke(), "t18_late_dr"
    real_dr, seen = experiment.estimate_dr, []

    def failing_dr(evaluation, targets, model, m_hat):
        if evaluation.n == 2000:
            seen.append(model.model_type)
            if len(seen) == 6:  # last cell: available / dr_reduced, after 8 computed rows
                raise NumericalFitError("injected nonfinite DR score or estimate")
        return real_dr(evaluation, targets, model, m_hat)

    monkeypatch.setattr(experiment, "estimate_dr", failing_dr)
    with caplog.at_level(logging.ERROR, logger="adaptivehealth.run"):
        status, _ = run.run_smoke(config, tmp_path / eid, git_state=GIT, environment=ENV)
    assert status == "failed" and seen == ["full", "reduced"] * 3
    _, failure = _assert_failed_run(tmp_path / eid, caplog, eid=eid, n_failed=2000,
                                    error_type="NumericalFitError", persisted=[500, 1000])
    # an estimator error carries no identity itself; the runner's (s, n, b) is recorded
    assert set(failure["error_context"].values()) == {None}


def test_failed_replication_cannot_be_relabelled_or_omitted(tmp_path, monkeypatch):
    config, eid = _smoke(), "t18_relabel"
    first = experiment.run_replication(config, "balanced", 500, 1, experiment_id=eid)
    _inject(monkeypatch, "eval", 1000, _zero_propensity, [])
    with pytest.raises(PositivityError) as caught:
        experiment.run_replication(config, "balanced", 1000, 1, experiment_id=eid)
    failure = record_failure(caught.value, config, experiment_id=eid, scenario="balanced",
                             n=1000, replication_id=1)
    base = RunOutput(
        config=config, experiment_id=eid, run_status="failed", estimates=first.estimates,
        fit_diagnostics=first.fit_diagnostics, validation=run._validation(eid, [failure]),
        note=run.SMOKE_NOTE, failures=(failure,),
    )
    out = tmp_path / eid

    def attempt(error, **changes):
        with pytest.raises(error):
            write_run_outputs(dataclasses.replace(base, **changes), out, git_state=GIT, environment=ENV)
        assert not out.exists()

    attempt(ConfigError, run_status="complete_core")
    attempt(ExperimentIncompleteError, run_status="smoke_only")
    attempt(ExperimentIncompleteError, run_status="smoke_only", planned_replications=1)
    attempt(ProvenanceError, failures=())  # failure log silently dropped
    attempt(ProvenanceError, validation={**base.validation, "status": "incomplete"})
    fabricated = tuple(
        dataclasses.replace(r, n_train=1000, n_eval=1000,
                            evaluation_split_id="design_v1:balanced:n1000:b0001:eval")
        for r in first.estimates
    )
    attempt(ProvenanceError, estimates=first.estimates + fabricated)
    write_run_outputs(base, out, git_state=GIT, environment=ENV)
    assert read_run_outputs(out)["manifest"]["run_status"] == "failed"


# --- TEST-035 validation.json honesty ----------------------------------------------------


def _validation(status, tests, failing=()):
    return {"schema_version": "output_v1", "experiment_id": "t18_v", "status": status,
            "tests": tests, "failing_run_keys": list(failing), "warnings": [],
            "resolutions": [], "optional_features": {}}


def _t(test_id, status, **extra):
    return {"test_id": test_id, "kind": "exact", "status": status, **extra}


@pytest.mark.parametrize("doc, error", [
    (_validation("incomplete", []), ExperimentIncompleteError),
    (_validation("fail", [_t("TEST-024", "fail")]), ExperimentIncompleteError),
    (_validation("pass", []), ExperimentIncompleteError),
    (_validation("pass", [_t("TEST-024", "pass"), _t("TEST-036", "fail")]), ExperimentIncompleteError),
    (_validation("pass", [_t("TEST-024", "pass"), _t("TEST-048", "deferred")]), ExperimentIncompleteError),
    (_validation("pass", [_t("TEST-024", "review")]), ExperimentIncompleteError),
    (_validation("pass", [_t("TEST-024", "pass")], ["balanced:500:1"]), ExperimentIncompleteError),
    (_validation("pass", [_t("TEST-024", "passed")]), SchemaError),
    (_validation("pass", [_t("T-24", "pass")]), SchemaError),
], ids=["incomplete", "fail", "no-tests", "failing-test", "deferred-test", "unresolved-review",
        "failing-run", "bad-status", "bad-id"])
def test_unresolved_checks_block_complete_core(doc, error):
    with pytest.raises(error):
        outputs.check_validation(doc, "t18_v", "complete_core")


def test_validation_status_consistency():
    core = [{"test_id": f"TEST-{i:03d}", "kind": "exact", "status": "pass"}
            for i in (*range(1, 34), 35, 36, 45, 46, 47, 48)]
    post = [{"test_id": f"TEST-{i:03d}", "kind": "exact", "status": "deferred"}
            for i in (34, 37, 38, 39, 49)]
    core[-1] = {"test_id": "TEST-048", "kind": "stochastic", "status": "review", "resolution": "MCSE-aware triage"}
    resolved = _validation("pass", core + post)
    outputs.check_validation(resolved, "t18_v", "complete_core")  # synthetic schema fixture only
    with pytest.raises(SchemaError):
        outputs.check_validation(resolved, "t18_v", "failed")
    with pytest.raises(ProvenanceError):
        outputs.check_validation(resolved, "other_run", "complete_core")
    # the smoke writer never records a TEST as passed
    assert run._validation("x", [])["status"] == "incomplete" and run._validation("x", [])["tests"] == []


def test_complete_core_requires_every_mandatory_test_id():
    partial = _validation("pass", [_t("TEST-024", "pass")])
    with pytest.raises((ExperimentIncompleteError, SchemaError)):
        outputs.check_validation(partial, "t18_v", "complete_core")


# --- TEST-031 roundtrip and malformed-table rejection ------------------------------------


@pytest.mark.parametrize("name", ["estimates", "fit_diagnostics"])
def test_saved_tables_roundtrip_exactly(name):
    schema = outputs.SCHEMAS[name]
    data = (SAVED / schema.filename).read_bytes()
    rows = decode_csv(name, data)
    assert encode_csv(name, rows) == data
    texts = [line.split(",") for line in data.decode("utf-8").splitlines()[1:]]
    for row, fields in zip(rows, texts):
        for (column, kind), text in zip(schema.columns, fields):
            if kind == "float":
                assert type(row[column]) is float and repr(row[column]) == text
                assert float(text) == row[column]  # float64 roundtrip, no truncation


def _corrupt(data: bytes, fn) -> bytes:
    lines = [line.split(",") for line in data.decode("utf-8").splitlines()]
    fn(lines)
    return ("\n".join(",".join(line) for line in lines) + "\n").encode("utf-8")


def _set(row, col, value):
    def fn(lines):
        lines[row][EST_COLUMNS.index(col)] = value
    return fn


@pytest.mark.parametrize("fn", [
    lambda lines: [line.pop() for line in lines],              # missing field
    lambda lines: lines[0].__setitem__(10, "value"),           # renamed column
    _set(1, "estimate", "abc"),                                # wrong type
    _set(1, "replication_id", "1.0"),
    _set(1, "estimate", "nan"),
    _set(1, "estimate", "inf"),
    _set(1, "estimate", ""),                                   # NULL
    _set(1, "estimator", "dm"),                                # unapproved enum
    lambda lines: lines.append(list(lines[1])),                # duplicate key
    lambda lines: lines.__setitem__(slice(1, 3), [lines[2], lines[1]]),  # unsorted
], ids=["missing-field", "renamed-column", "type", "int-type", "nan", "inf", "null",
        "enum", "duplicate", "unsorted"])
def test_malformed_estimates_rejected(fn):
    data = (SAVED / "estimates.csv").read_bytes()
    with pytest.raises(SchemaError):
        decode_csv("estimates", _corrupt(data, fn))


@pytest.mark.parametrize("column, value, error", [
    ("policy_version", "policy_v2", SchemaError),
    ("design_version", "design_v2", SchemaError),
    ("experiment_id", "other_run", ProvenanceError),
    ("evaluation_split_id", "design_v1:balanced:n0500:b0001:train", ProvenanceError),
    ("true_value", 16.5, SchemaError),
])
def test_version_and_lineage_drift_rejected(saved_run, column, value, error):
    estimates = copy.deepcopy(saved_run["estimates"])
    estimates[0][column] = value
    with pytest.raises(error):
        outputs._check_tables(saved_run["config"], SAVED_ID, "smoke_only", saved_run["truths"],
                              estimates, saved_run["fit_diagnostics"], None, 1)


def test_manifest_version_and_null_fields_rejected(saved_run):
    manifest = saved_run["manifest"]
    with pytest.raises(SchemaError):
        outputs._check_manifest({**manifest, "schema_version": "output_v2"}, SAVED_ID)
    with pytest.raises(SchemaError):
        outputs._check_manifest({**manifest, "config_sha256": None}, SAVED_ID)


# --- TEST-033 separately identified runs, overwrite and mixed-run merge -------------------


def test_two_runs_hash_match_and_mixing_is_refused(replay_dir, tmp_path):
    other = tmp_path / "t18_other"
    status, _ = run.run_smoke(_smoke(), other, git_state=GIT, environment=ENV, max_replications=1)
    assert status == "smoke_only"
    a, b = read_run_outputs(replay_dir), read_run_outputs(other)
    for data, root in ((a, replay_dir), (b, other)):
        manifest = data["manifest"]
        assert all(v is not None for v in manifest.values())
        assert set(manifest["files"]) | {"run_manifest.json"} == set(_files(root))
        for rel, info in manifest["files"].items():
            blob = (root / rel).read_bytes()
            assert hashlib.sha256(blob).hexdigest() == info["sha256"] and len(blob) == info["bytes"]
    assert a["manifest"]["experiment_id"] != b["manifest"]["experiment_id"]
    assert a["manifest"]["config_sha256"] == b["manifest"]["config_sha256"]

    # in-memory merge: run B's directory with run A's rows
    merged = RunOutput(
        config=_smoke(), experiment_id="t18_other", run_status="smoke_only",
        estimates=tuple(EstimateRecord(**r) for r in a["estimates"]),
        fit_diagnostics=tuple(FitDiagnosticRecord(**r) for r in b["fit_diagnostics"]),
        validation=run._validation("t18_other", []), note=run.SMOKE_NOTE, planned_replications=1,
    )
    with pytest.raises(ProvenanceError):
        write_run_outputs(merged, tmp_path / "merge" / "t18_other", git_state=GIT, environment=ENV)
    assert not (tmp_path / "merge" / "t18_other").exists()

    # on-disk merge: replaced or extra file from another run
    for mutate in (
        lambda root: shutil.copyfile(replay_dir / "estimates.csv", root / "estimates.csv"),
        lambda root: shutil.copyfile(replay_dir / "estimates.csv", root / "estimates_a.csv"),
    ):
        copy_root = tmp_path / f"copy{id(mutate)}" / "t18_other"
        shutil.copytree(other, copy_root)
        mutate(copy_root)
        with pytest.raises(ProvenanceError):
            read_run_outputs(copy_root)

    before = {rel: (other / rel).read_bytes() for rel in _files(other)}
    with pytest.raises(OutputCollisionError):
        run.run_smoke(_smoke(1), other, git_state=GIT, environment=ENV, max_replications=1)
    assert before == {rel: (other / rel).read_bytes() for rel in _files(other)}


# --- TEST-047 CLI smoke and no half-written outputs --------------------------------------


def test_cli_smoke_in_clean_directory(tmp_path):
    out = tmp_path / "clean" / "t18_cli"
    code = run.main(["--config", str(CONFIG), "--output-dir", str(out), "--seed", str(SAVED_SEED), "--smoke"])
    assert code == 0
    data = read_run_outputs(out)
    assert data["manifest"]["run_status"] == "smoke_only" and data["manifest"]["mode"] == "smoke"
    assert data["manifest"]["note"].startswith("smoke_only")
    assert data["validation"]["status"] == "incomplete"
    assert _files(out) == ["config_resolved.json", "diagnostics/fit_diagnostics.csv",
                           "diagnostics/validation.json", "estimates.csv", "run_manifest.json",
                           "truths.csv"]
    assert [p.name for p in out.parent.iterdir()] == ["t18_cli"]  # no staging leftovers


def test_cli_final_mode_is_not_available(tmp_path):
    out = tmp_path / "t18_final"
    with pytest.raises(SystemExit) as exc:
        run.main(["--config", str(CONFIG), "--output-dir", str(out), "--seed", "1"])
    assert exc.value.code == 2 and not out.exists()


def _fail_rename(src, dst):
    raise OSError(errno.EIO, "injected commit failure")


def _fail_verify(*args, **kwargs):
    raise ProvenanceError("injected staged-verification failure")


@pytest.mark.parametrize("target, replacement, code", [
    ("_rename_noreplace", _fail_rename, 2),
    ("read_run_outputs", _fail_verify, 3),
], ids=["commit", "verify"])
def test_interrupted_commit_leaves_no_partial_output(tmp_path, monkeypatch, target, replacement, code):
    monkeypatch.setattr(outputs, target, replacement)
    parent = tmp_path / "half"
    out = parent / "t18_half"
    assert run.main(["--config", str(CONFIG), "--output-dir", str(out), "--seed", "1", "--smoke"]) == code
    assert not out.exists()
    assert (list(parent.iterdir()) if parent.exists() else []) == []
