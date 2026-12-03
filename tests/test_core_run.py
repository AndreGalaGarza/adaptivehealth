"""T22 core_run tests (SPEC TEST-023, TEST-032, TEST-035, TEST-048 plumbing, TEST-022 failure path).

Everything here uses mocks and synthetic, precomputed rows. The real 3000-replication grid is
NEVER executed: an autouse fixture replaces ``core_run.run_experiment`` (and the library
original) with a stand-in that returns synthetic rows shaped exactly like a finished or partial
``ExperimentRun``, and replaces the four seeded N=100000 screens by cheap hand-built
``ScreenResult`` objects. Hence these tests exercise orchestration, evidence strictness,
status honesty, summary recomputation and output safety -- not scientific validity of any
simulated estimate. Synthetic noise is test data only, not a simulation result.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import logging
import math
import os
from pathlib import Path

import numpy as np
import pytest

from adaptivehealth import core_run, experiment
from adaptivehealth.config import ConfigError, load_config
from adaptivehealth.core_run import (
    CORE_SIZES,
    DEFAULT_CONFIG,
    MANDATORY_IDS,
    RUNNER_OWNED_IDS,
    Evidence,
    build_validation,
    check_core_plan,
    count_check,
    execute_core,
    load_evidence,
    main,
    missing_evidence,
    recompute_summaries,
)
from adaptivehealth.estimators import MODEL_TYPES, MODEL_VERSION
from adaptivehealth.experiment import (
    EstimateRecord,
    ExperimentRun,
    FitDiagnosticRecord,
    ReplicationFailure,
)
from adaptivehealth.metrics import FAIL, PASS, REVIEW, ScreenCheck, ScreenResult, summarize_estimates
from adaptivehealth.outputs import _POST_CORE_TEST_IDS, read_run_outputs
from adaptivehealth.policies import POLICY_IDS, POLICY_VERSION
from adaptivehealth.config import ESTIMATOR_IDS
from adaptivehealth.simulation import (
    DESIGN_VERSION,
    OutputCollisionError,
    ProvenanceError,
    SchemaError,
    analytic_policy_value,
    truth_table,
)

REV = "0123456789abcdef0123456789abcdef01234567"
GIT = {"revision": REV, "dirty": False}
PLAN_KEYS = tuple(("balanced", n, b) for n in CORE_SIZES for b in range(1, 1001))
EXEC_IDS = sorted(MANDATORY_IDS - RUNNER_OWNED_IDS - _POST_CORE_TEST_IDS)  # evidence-supplied IDs


# --- synthetic fixtures --------------------------------------------------------------------


def _config():
    return load_config(DEFAULT_CONFIG, mode="final")


_NOISE: dict[tuple[str, int, int, str, str], float] = {}


def _noise_table() -> np.ndarray:
    """Seeded test-only noise; sd 20/sqrt(n) keeps sqrt(n)*sd flat so TEST-048 has no flags."""
    rng = np.random.default_rng(20261202)
    return rng.standard_normal((len(PLAN_KEYS), len(POLICY_IDS), len(ESTIMATOR_IDS)))


_TABLE = None


def synthetic_run(experiment_id: str, *, completed: int | None = None, failure_at: int | None = None) -> ExperimentRun:
    """Rows for the first ``completed`` planned replications (default all); optional typed failure."""
    global _TABLE
    if _TABLE is None:
        _TABLE = _noise_table()
    total = len(PLAN_KEYS) if completed is None else completed
    estimates, fits = [], []
    for i, (s, n, b) in enumerate(PLAN_KEYS[:total]):
        split = f"{DESIGN_VERSION}:{s}:n{n:04d}:b{b:04d}"
        for pi, policy in enumerate(POLICY_IDS):
            truth = analytic_policy_value(policy)
            for ei, est in enumerate(ESTIMATOR_IDS):
                value = truth + float(_TABLE[i, pi, ei]) * 20.0 / math.sqrt(n)
                error = value - truth
                estimates.append(EstimateRecord(
                    experiment_id, DESIGN_VERSION, s, n, n, b, f"{split}:eval", policy, POLICY_VERSION,
                    est, value, truth, error, error ** 2))
        for model in MODEL_TYPES:
            fits.append(FitDiagnosticRecord(
                experiment_id, DESIGN_VERSION, s, n, n, b, model, MODEL_VERSION, f"{split}:train",
                f"{split}:eval", 7 if model == "full" else 5, 10.0, False, 0))
    failure = None
    if failure_at is not None:
        s, n, b = PLAN_KEYS[failure_at]
        failure = ReplicationFailure(
            experiment_id, DESIGN_VERSION, s, n, n, b, "NumericalFitError", True,
            "injected rank deficiency", {"logging_scenario": s, "n": n, "replication_id": b})
    return ExperimentRun(experiment_id, PLAN_KEYS, PLAN_KEYS[:total], tuple(estimates), tuple(fits), failure)


def _screen(test_id: str, label: str, *checks: ScreenCheck) -> ScreenResult:
    return ScreenResult(test_id, label, 12345, (("test_stream", (1,)),), 10,
                        checks or (ScreenCheck("ok", "exact", PASS),))


def _passing_screens():
    return {
        "run_context_screen": lambda: _screen("TEST-003", "context"),
        "run_assignment_screen": lambda scenario: _screen("TEST-005", scenario),
        "run_reward_screen": lambda: _screen("TEST-007", "reward"),
    }


def _evidence_entry(tid: str, **over):
    entry = {"test_id": tid, "kind": "exact", "status": "pass", "command": f"pytest -k {tid}",
             "exit_code": 0, "detail": "executed in test fixture"}
    entry.update(over)
    return entry


def _write_evidence(path: Path, tests=None, *, revision=REV, triage=None, **top) -> Path:
    doc = {"schema_version": "evidence_v1", "git_revision": revision,
           "tests": [_evidence_entry(t) for t in EXEC_IDS] if tests is None else tests}
    if triage is not None:
        doc["triage"] = triage
    doc.update(top)
    path.write_text(json.dumps(doc))
    return path


class Harness:
    def __init__(self):
        self.grid_calls = 0
        self.run_kwargs: dict = {}


@pytest.fixture(autouse=True)
def harness(monkeypatch):
    h = Harness()

    def fake_run(config, *, experiment_id, sink=None):
        h.grid_calls += 1
        run = h.run_kwargs.get("factory", synthetic_run)(experiment_id)
        return run

    def forbidden(*args, **kwargs):
        raise AssertionError("the real experiment grid must never run in tests")

    monkeypatch.setattr(core_run, "run_experiment", fake_run)
    monkeypatch.setattr(experiment, "run_experiment", forbidden)
    for name, fn in _passing_screens().items():
        monkeypatch.setattr(core_run, name, fn)
    monkeypatch.setattr(core_run, "collect_git_state", lambda *a, **k: dict(GIT))
    h.git = dict(GIT)
    return h


@pytest.fixture(scope="module")
def run_and_summaries():
    run = synthetic_run("fixture-run")
    return run, summarize_estimates(run.estimates, truth_table(), final=True)


def _tamper(summaries, index, **changes):
    out = list(summaries)
    out[index] = dataclasses.replace(out[index], **changes)
    return tuple(out)


def _tree_hash(root: Path) -> dict[str, str]:
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file()}


def _validation(root: Path) -> dict:
    return json.loads((root / "diagnostics" / "validation.json").read_text())


def _status_of(doc: dict, test_id: str) -> list[str]:
    return [t["status"] for t in doc["tests"] if t["test_id"] == test_id]


# --- the fixture itself must not be a full-grid run ------------------------------------------


def test_synthetic_fixture_shape_and_real_grid_is_blocked(run_and_summaries, harness):
    run, summaries = run_and_summaries
    assert (len(run.estimates), len(run.fit_diagnostics), len(summaries)) == (27000, 6000, 27)
    assert run.complete
    with pytest.raises(AssertionError, match="real experiment grid"):
        experiment.run_experiment(_config(), experiment_id="x")
    assert harness.grid_calls == 0


# --- TEST-023: plan --------------------------------------------------------------------------


def test_plan_accepts_exact_core_and_reports_counts():
    assert check_core_plan(_config()) == {"replications": 3000, "estimates": 27000, "fit_diagnostics": 6000}


@pytest.mark.parametrize("change", [
    {"sample_sizes": (500, 1000)},
    {"sample_sizes": (500, 1000, 2000, 4000)},
    {"sample_sizes": (2000, 1000, 500)},
    {"replications_per_condition": 999},
    {"level2_enabled": True},
    {"level3_enabled": True},
    {"n_train_equals_n_eval": False},
])
def test_plan_rejects_any_deviation_before_simulating(change, tmp_path, harness):
    with pytest.raises(ConfigError):  # replace() re-validates or check_core_plan refuses; either is ConfigError
        config = dataclasses.replace(_config(), **change)
        execute_core(config, tmp_path / "run-a", git_state=GIT)
    assert harness.grid_calls == 0 and not (tmp_path / "run-a").exists()


def test_plan_rejects_non_config_object():
    with pytest.raises(ConfigError):
        check_core_plan({"sample_sizes": CORE_SIZES})


# --- evidence strictness ---------------------------------------------------------------------


def test_evidence_roundtrip_keeps_command_exit_code_and_status(tmp_path):
    path = _write_evidence(tmp_path / "e.json", [_evidence_entry("TEST-001", status="fail", exit_code=1,
                                                                detail="boom", seed=7)])
    ev = load_evidence(path, REV)
    assert len(ev.tests) == 1
    t = ev.tests[0]
    assert t["status"] == "fail" and t["seed"] == 7  # never upgraded
    assert "command: pytest -k TEST-001" in t["detail"] and "exit_code: 1" in t["detail"]


def test_stale_or_unavailable_revision_rejected(tmp_path):
    path = _write_evidence(tmp_path / "e.json")
    with pytest.raises(ProvenanceError):
        load_evidence(path, "f" * 40)
    with pytest.raises(ProvenanceError):
        load_evidence(path, "unavailable")
    unavailable = _write_evidence(tmp_path / "u.json", revision="unavailable")
    with pytest.raises(ProvenanceError):
        load_evidence(unavailable, "unavailable")


@pytest.mark.parametrize("tid", sorted(RUNNER_OWNED_IDS))
def test_runner_owned_ids_cannot_be_supplied(tid, tmp_path):
    path = _write_evidence(tmp_path / "e.json", [_evidence_entry(tid)])
    with pytest.raises(ProvenanceError, match="cannot be supplied"):
        load_evidence(path, REV)


@pytest.mark.parametrize("entry", [
    _evidence_entry("TEST-001", exit_code=1),                      # pass with nonzero exit
    _evidence_entry("TEST-001", exit_code=True),                   # bool is not an int exit code
    _evidence_entry("TEST-001", exit_code="0"),
    _evidence_entry("TEST-001", command="   "),
    _evidence_entry("TEST-001", command=None),
    _evidence_entry("TEST-001", detail=""),
    _evidence_entry("TEST-001", status="passed"),
    _evidence_entry("TEST-001", status="skipped"),
    _evidence_entry("TEST-001", kind="approximate"),
    _evidence_entry("TEST-999"),
    _evidence_entry("test-001"),
    _evidence_entry("TEST-001", seed="7"),
    _evidence_entry("TEST-001", resolution=5),
    {k: v for k, v in _evidence_entry("TEST-001").items() if k != "command"},
    {**_evidence_entry("TEST-001"), "approved_by": "me"},
    "TEST-001",
])
def test_malformed_or_overclaiming_entries_rejected(entry, tmp_path):
    path = _write_evidence(tmp_path / "e.json", [entry])
    with pytest.raises(SchemaError):
        load_evidence(path, REV)


@pytest.mark.parametrize("top", [
    {"schema_version": "evidence_v2"},
    {"tests": {"TEST-001": "pass"}},
    {"unexpected": 1},
])
def test_malformed_document_rejected(top, tmp_path):
    path = _write_evidence(tmp_path / "e.json", **top)
    with pytest.raises(SchemaError):
        load_evidence(path, REV)


def test_missing_key_unreadable_and_duplicate_key_documents_rejected(tmp_path):
    no_tests = tmp_path / "n.json"
    no_tests.write_text(json.dumps({"schema_version": "evidence_v1", "git_revision": REV}))
    with pytest.raises(SchemaError):
        load_evidence(no_tests, REV)
    with pytest.raises(SchemaError):
        load_evidence(tmp_path / "absent.json", REV)
    dup = tmp_path / "d.json"
    dup.write_text('{"schema_version":"evidence_v1","schema_version":"evidence_v1",'
                   f'"git_revision":"{REV}","tests":[]}}')
    with pytest.raises(ValueError):
        load_evidence(dup, REV)
    garbage = tmp_path / "g.json"
    garbage.write_text("{not json")
    with pytest.raises(ValueError):
        load_evidence(garbage, REV)


@pytest.mark.parametrize("triage", [
    [{"test_id": "TEST-003", "label": "context"}],
    [{"test_id": "TEST-003", "label": "context", "resolution": "  "}],
    [{"test_id": "TEST-003", "label": "context", "resolution": 1}],
    [{"test_id": "TEST-003", "label": "context", "resolution": "x", "extra": "y"}],
    ["TEST-003"],
])
def test_malformed_triage_rejected(triage, tmp_path):
    path = _write_evidence(tmp_path / "e.json", triage=triage)
    with pytest.raises(SchemaError):
        load_evidence(path, REV)


def test_missing_evidence_lists_exactly_what_is_unaccounted(tmp_path):
    assert missing_evidence(Evidence()) == EXEC_IDS
    full = load_evidence(_write_evidence(tmp_path / "e.json"), REV)
    assert missing_evidence(full) == []
    one_short = load_evidence(_write_evidence(tmp_path / "s.json", [_evidence_entry(t) for t in EXEC_IDS[1:]]), REV)
    assert missing_evidence(one_short) == [EXEC_IDS[0]]
    deferred = [_evidence_entry(t, status="deferred", exit_code=0) for t in EXEC_IDS]
    assert missing_evidence(load_evidence(_write_evidence(tmp_path / "d.json", deferred), REV)) == EXEC_IDS


# --- count check and summary recomputation / tampering (TEST-032) ----------------------------


def test_recompute_matches_library_and_independent_numpy(run_and_summaries):
    run, summaries = run_and_summaries
    worst, problems = recompute_summaries(run.estimates, summaries)
    assert problems == [] and worst < 1e-9
    cell = summaries[0]
    errs = np.array([r.error for r in run.estimates
                     if (r.n_eval, r.policy, r.estimator) == (cell.n_eval, cell.policy, cell.estimator)])
    assert len(errs) == 1000
    assert cell.bias == pytest.approx(errs.mean(), rel=1e-9, abs=1e-12)
    assert cell.empirical_variance == pytest.approx(errs.var(ddof=1), rel=1e-9)
    assert cell.rmse == pytest.approx(math.sqrt(np.mean(errs ** 2)), rel=1e-9)
    assert cell.mcse_bias == pytest.approx(errs.std(ddof=1) / math.sqrt(1000), rel=1e-9)


@pytest.mark.parametrize("field,delta", [
    ("bias", 1e-3), ("empirical_variance", 1e-3), ("empirical_sd", 1e-3), ("rmse", 1e-3),
    ("mcse_bias", 1e-3), ("rmse", -1e-3),
])
def test_tampered_summary_value_detected(field, delta, run_and_summaries):
    run, summaries = run_and_summaries
    index = 13
    bad = _tamper(summaries, index, **{field: getattr(summaries[index], field) + delta})
    _, problems = recompute_summaries(run.estimates, bad)
    assert problems and field in " ".join(problems)
    status, detail = count_check(run, bad)
    assert status == "fail" and "PROBLEMS" in detail


def test_sub_tolerance_difference_is_not_flagged_but_documented_tolerance_is_tight(run_and_summaries):
    run, summaries = run_and_summaries
    ok = _tamper(summaries, 0, bias=summaries[0].bias + 1e-14)
    assert recompute_summaries(run.estimates, ok)[1] == []
    bad = _tamper(summaries, 0, bias=summaries[0].bias + 1e-6)
    assert recompute_summaries(run.estimates, bad)[1]


def test_wrong_replication_count_or_missing_or_extra_cell_detected(run_and_summaries):
    run, summaries = run_and_summaries
    assert recompute_summaries(run.estimates, _tamper(summaries, 3, replications=999))[1]
    worst, problems = recompute_summaries(run.estimates, summaries[:-1])
    assert worst == math.inf and "cells differ" in problems[0]
    renamed = _tamper(summaries, 0, estimator="ipw_clipped")
    assert recompute_summaries(run.estimates, renamed)[0] == math.inf


def test_tampered_estimate_row_is_not_matched_by_original_summaries(run_and_summaries):
    run, summaries = run_and_summaries
    rows = list(run.estimates)
    r = rows[100]
    shifted = dataclasses.replace(r, estimate=r.estimate + 0.5, error=r.error + 0.5,
                                  squared_error=(r.error + 0.5) ** 2)
    rows[100] = shifted
    assert recompute_summaries(tuple(rows), summaries)[1]


def test_count_check_passes_on_complete_data_and_reports_actual_counts(run_and_summaries):
    run, summaries = run_and_summaries
    status, detail = count_check(run, summaries)
    assert status == "pass"
    for text in ("replications=3000/3000", "estimates=27000/27000", "fit_diagnostics=6000/6000", "summaries=27/27"):
        assert text in detail


def test_count_check_failures(run_and_summaries):
    run, summaries = run_and_summaries
    assert count_check(run, None)[0] == "fail"                                # summaries unavailable
    assert count_check(run, summaries[:-1])[0] == "fail"
    short = dataclasses.replace(run, estimates=run.estimates[:-1])
    assert count_check(short, summaries)[0] == "fail"
    dup = dataclasses.replace(run, estimates=run.estimates[:-1] + (run.estimates[0],))
    assert count_check(dup, summaries)[0] == "fail"
    bad = dataclasses.replace(run.estimates[5], estimate=float("nan"), error=float("nan"),
                              squared_error=float("nan"))
    nonfinite = dataclasses.replace(run, estimates=run.estimates[:5] + (bad,) + run.estimates[6:])
    assert count_check(nonfinite, summaries)[0] == "fail"
    assert count_check(dataclasses.replace(run, fit_diagnostics=run.fit_diagnostics[:-2]), summaries)[0] == "fail"
    partial = synthetic_run("partial", completed=10, failure_at=10)
    status, detail = count_check(partial, None)
    assert status == "fail" and "run incomplete: 10/3000" in detail


# --- validation assembly: no fabricated pass --------------------------------------------------


def _assemble(run, summaries, evidence, screens=None, summary_error=None):
    screens = screens if screens is not None else [
        _screen("TEST-003", "context"), _screen("TEST-005", "balanced"),
        _screen("TEST-005", "unequal"), _screen("TEST-007", "reward")]
    return build_validation("run-x", run, screens, evidence, "plan detail", summaries, summary_error, [], None)


def _full_evidence(tmp_path, **kw):
    return load_evidence(_write_evidence(tmp_path / "full.json", **kw), REV)


def test_no_evidence_never_passes_and_names_every_gap(run_and_summaries):
    run, summaries = run_and_summaries
    doc, _, unresolved = _assemble(run, summaries, Evidence())
    assert doc["status"] == "incomplete"
    assert _status_of(doc, "TEST-035") == ["deferred"]
    assert [u.split(":")[0] for u in unresolved if "no evidence" in u] == EXEC_IDS
    assert all(f"unaccounted: {u}" in doc["warnings"] for u in unresolved)
    # executed-here checks are real; nothing else is claimed
    assert _status_of(doc, "TEST-023") == ["pass"] and _status_of(doc, "TEST-032") == ["pass"]
    assert {t["test_id"] for t in doc["tests"] if t["status"] == "pass"} == {
        "TEST-003", "TEST-005", "TEST-007", "TEST-023", "TEST-032", "TEST-048"}


def test_full_evidence_passes_and_post_core_ids_stay_deferred(run_and_summaries, tmp_path):
    run, summaries = run_and_summaries
    doc, _, unresolved = _assemble(run, summaries, _full_evidence(tmp_path))
    assert doc["status"] == "pass" and unresolved == []
    assert _status_of(doc, "TEST-035") == ["pass"]
    for tid in _POST_CORE_TEST_IDS:
        assert _status_of(doc, tid) == ["deferred"]
    assert {t["test_id"] for t in doc["tests"]} >= MANDATORY_IDS


def test_deferred_or_unresolved_review_evidence_blocks_pass(run_and_summaries, tmp_path):
    run, summaries = run_and_summaries
    deferred = [_evidence_entry(t) for t in EXEC_IDS[1:]] + [_evidence_entry(EXEC_IDS[0], status="deferred")]
    doc, _, unresolved = _assemble(run, summaries, _full_evidence(tmp_path, tests=deferred))
    assert doc["status"] == "incomplete" and unresolved == [f"{EXEC_IDS[0]}: deferred"]
    review = [_evidence_entry(t) for t in EXEC_IDS[1:]] + [
        _evidence_entry(EXEC_IDS[0], kind="stochastic", status="review")]
    doc, _, unresolved = _assemble(run, summaries, _full_evidence(tmp_path, tests=review))
    assert doc["status"] == "incomplete" and "review flag without recorded triage" in unresolved[0]
    resolved = [_evidence_entry(t) for t in EXEC_IDS[1:]] + [
        _evidence_entry(EXEC_IDS[0], kind="stochastic", status="review", resolution="triaged: documented")]
    doc, _, unresolved = _assemble(run, summaries, _full_evidence(tmp_path, tests=resolved))
    assert doc["status"] == "pass" and unresolved == []


def test_supplied_failure_makes_validation_fail(run_and_summaries, tmp_path):
    run, summaries = run_and_summaries
    tests = [_evidence_entry(t) for t in EXEC_IDS[1:]] + [
        _evidence_entry(EXEC_IDS[0], status="fail", exit_code=1)]
    doc, _, _ = _assemble(run, summaries, _full_evidence(tmp_path, tests=tests))
    assert doc["status"] == "fail" and _status_of(doc, "TEST-035") == ["fail"]


def test_stochastic_screen_review_needs_supplied_triage(run_and_summaries, tmp_path):
    run, summaries = run_and_summaries
    flagged = [_screen("TEST-003", "context", ScreenCheck("mean_c1", "stochastic", REVIEW, 31.0, 30.0, 0.5)),
               _screen("TEST-005", "balanced"), _screen("TEST-005", "unequal"), _screen("TEST-007", "reward")]
    doc, _, unresolved = _assemble(run, summaries, _full_evidence(tmp_path), flagged)
    assert doc["status"] == "incomplete" and "TEST-003: review flag without recorded triage" in unresolved
    assert any("flagged check: TEST-003/context" in w for w in doc["warnings"])
    triaged = _full_evidence(tmp_path, triage=[{"test_id": "TEST-003", "label": "context",
                                               "resolution": "within 6 SE after replay; seed unchanged"}])
    doc, _, unresolved = _assemble(run, summaries, triaged, flagged)
    assert doc["status"] == "pass" and doc["resolutions"] == [
        "TEST-003/context: within 6 SE after replay; seed unchanged"]


def test_triage_for_passing_or_unknown_screen_is_rejected(run_and_summaries, tmp_path):
    run, summaries = run_and_summaries
    for triage in ([{"test_id": "TEST-003", "label": "context", "resolution": "x"}],  # screen passed
                   [{"test_id": "TEST-003", "label": "other", "resolution": "x"}],    # no such label
                   [{"test_id": "TEST-999", "label": "x", "resolution": "x"}]):
        with pytest.raises(SchemaError):
            _assemble(run, summaries, _full_evidence(tmp_path, triage=triage))


def test_hard_screen_failure_or_missing_summaries_never_pass(run_and_summaries, tmp_path):
    run, summaries = run_and_summaries
    failing = [_screen("TEST-003", "context", ScreenCheck("exact_support", "exact", FAIL)),
               _screen("TEST-005", "balanced")]
    doc, _, _ = _assemble(run, summaries, _full_evidence(tmp_path), failing)
    assert doc["status"] == "fail"
    doc, _, _ = _assemble(run, None, _full_evidence(tmp_path), summary_error="SchemaError: bad")
    assert doc["status"] == "fail" and _status_of(doc, "TEST-048") == ["deferred"]
    doc, results, _ = _assemble(None, None, _full_evidence(tmp_path))
    assert doc["status"] == "fail" and _status_of(doc, "TEST-032") == ["fail"]


# --- end-to-end orchestration on mocked data ---------------------------------------------------


def test_complete_core_saved_only_with_full_evidence(tmp_path, harness):
    evidence = _write_evidence(tmp_path / "e.json")
    root = tmp_path / "core-ok"
    outcome = execute_core(_config(), root, evidence_path=evidence, git_state=GIT)
    assert (outcome.run_status, outcome.validation_status, outcome.grid_failed) == ("complete_core", "pass", False)
    assert outcome.unresolved == () and harness.grid_calls == 1
    counts = outcome.manifest["counts"]
    assert (counts["estimates"], counts["summaries"], counts["fit_diagnostics"], counts["truths"]) == (27000, 27, 6000, 3)
    assert _validation(root)["status"] == "pass"
    assert not (root / "diagnostics" / "failures.json").exists()
    read_run_outputs(root, expected_experiment_id="core-ok")  # independent re-verification


def test_without_evidence_grid_is_saved_uncertified(tmp_path, harness):
    root = tmp_path / "core-noevidence"
    outcome = execute_core(_config(), root, git_state=GIT)
    assert outcome.run_status == "failed" and outcome.validation_status == "incomplete"
    assert not outcome.grid_failed and outcome.unresolved
    doc = _validation(root)
    assert doc["status"] == "incomplete" and _status_of(doc, "TEST-035") == ["deferred"]
    assert not (root / "diagnostics" / "failures.json").exists()
    assert "complete_core" not in json.dumps(outcome.manifest.get("counts", {}))
    read_run_outputs(root, expected_experiment_id="core-noevidence")


def test_dirty_git_state_is_warned_not_hidden(tmp_path):
    root = tmp_path / "core-dirty"
    execute_core(_config(), root, evidence_path=_write_evidence(tmp_path / "e.json"),
                 git_state={"revision": REV, "dirty": True})
    assert any("git dirty flag" in w for w in _validation(root)["warnings"])


def test_stale_evidence_aborts_before_simulation_and_writes_nothing(tmp_path, harness):
    stale = _write_evidence(tmp_path / "e.json", revision="a" * 40)
    with pytest.raises(ProvenanceError):
        execute_core(_config(), tmp_path / "core-stale", evidence_path=stale, git_state=GIT)
    assert harness.grid_calls == 0 and not (tmp_path / "core-stale").exists()


def test_runner_owned_evidence_aborts_before_simulation(tmp_path, harness):
    path = _write_evidence(tmp_path / "e.json", [_evidence_entry("TEST-048")])
    with pytest.raises(ProvenanceError):
        execute_core(_config(), tmp_path / "core-owned", evidence_path=path, git_state=GIT)
    assert harness.grid_calls == 0 and not (tmp_path / "core-owned").exists()


def test_tampered_summaries_are_caught_by_independent_recompute(tmp_path, monkeypatch):
    real = core_run.summarize_estimates

    def tampered(rows, truths, final):
        return _tamper(real(rows, truths, final=final), 4, bias=real(rows, truths, final=final)[4].bias + 1e-3)

    monkeypatch.setattr(core_run, "summarize_estimates", tampered)
    root = tmp_path / "core-tamper"
    outcome = execute_core(_config(), root, evidence_path=_write_evidence(tmp_path / "e.json"), git_state=GIT)
    assert outcome.run_status == "failed" and outcome.validation_status == "fail"
    doc = _validation(root)
    assert _status_of(doc, "TEST-032") == ["fail"] and _status_of(doc, "TEST-035") == ["fail"]


def test_dropped_estimate_rows_never_certify(tmp_path, harness):
    def short(experiment_id):
        run = synthetic_run(experiment_id)
        return dataclasses.replace(run, estimates=run.estimates[:-1])

    harness.run_kwargs["factory"] = short
    root = tmp_path / "core-short"
    outcome = execute_core(_config(), root, evidence_path=_write_evidence(tmp_path / "e.json"), git_state=GIT)
    assert outcome.run_status == "failed" and outcome.validation_status == "fail"
    assert _status_of(_validation(root), "TEST-032") == ["fail"]


def test_output_validation_rejection_downgrades_complete_core(tmp_path, monkeypatch):
    real = core_run.write_run_outputs

    def picky(output, root, **kwargs):
        if output.run_status == "complete_core":
            raise SchemaError("injected output rejection")
        return real(output, root, **kwargs)

    monkeypatch.setattr(core_run, "write_run_outputs", picky)
    root = tmp_path / "core-downgrade"
    outcome = execute_core(_config(), root, evidence_path=_write_evidence(tmp_path / "e.json"), git_state=GIT)
    assert (outcome.run_status, outcome.validation_status) == ("failed", "incomplete")
    assert any("injected output rejection" in u for u in outcome.unresolved)
    doc = _validation(root)
    assert doc["status"] == "incomplete"
    assert any("rejected by output validation" in w for w in doc["warnings"])


def test_screen_review_without_triage_blocks_and_with_triage_certifies(tmp_path, monkeypatch):
    review = _screen("TEST-003", "context", ScreenCheck("mean_c1", "stochastic", REVIEW, 31.0, 30.0, 0.5))
    monkeypatch.setattr(core_run, "run_context_screen", lambda: review)
    out = execute_core(_config(), tmp_path / "rv-1", evidence_path=_write_evidence(tmp_path / "e1.json"),
                       git_state=GIT)
    assert (out.run_status, out.validation_status) == ("failed", "incomplete")
    triage = [{"test_id": "TEST-003", "label": "context", "resolution": "reviewed; consistent with chance"}]
    out = execute_core(_config(), tmp_path / "rv-2",
                       evidence_path=_write_evidence(tmp_path / "e2.json", triage=triage), git_state=GIT)
    assert (out.run_status, out.validation_status) == ("complete_core", "pass")
    assert _validation(tmp_path / "rv-2")["resolutions"] == ["TEST-003/context: reviewed; consistent with chance"]


def test_hard_screen_failure_skips_grid_and_saves_failed(tmp_path, monkeypatch, harness):
    monkeypatch.setattr(core_run, "run_reward_screen",
                        lambda: _screen("TEST-007", "reward", ScreenCheck("exact_bounds", "exact", FAIL)))
    root = tmp_path / "core-screenfail"
    outcome = execute_core(_config(), root, evidence_path=_write_evidence(tmp_path / "e.json"), git_state=GIT)
    assert harness.grid_calls == 0
    assert (outcome.run_status, outcome.validation_status) == ("failed", "fail")
    doc = _validation(root)
    assert _status_of(doc, "TEST-007") == ["fail"] and _status_of(doc, "TEST-032") == ["fail"]
    assert "grid not run" in json.dumps(doc)


# --- failure injection (TEST-022 / TEST-036) ---------------------------------------------------


def test_replication_failure_stops_run_logs_context_and_saves_partial(tmp_path, harness, caplog):
    harness.run_kwargs["factory"] = lambda eid: synthetic_run(eid, completed=1500, failure_at=1500)
    root = tmp_path / "core-fail"
    with caplog.at_level(logging.ERROR):
        outcome = execute_core(_config(), root, evidence_path=_write_evidence(tmp_path / "e.json"), git_state=GIT)
    assert harness.grid_calls == 1  # no retry
    assert (outcome.run_status, outcome.validation_status, outcome.grid_failed) == ("failed", "fail", True)
    messages = " ".join(r.getMessage() for r in caplog.records)
    assert "experiment_id=core-fail" in messages and "scenario=balanced n=1000 b=501" in messages
    doc = _validation(root)
    assert doc["failing_run_keys"] == ["balanced:1000:501"] and doc["status"] == "fail"
    failures = json.loads((root / "diagnostics" / "failures.json").read_text())
    assert [(f["logging_scenario"], f["n_train"], f["replication_id"]) for f in failures["failures"]] == [
        ("balanced", 1000, 501)]
    assert outcome.manifest["counts"]["estimates"] == 1500 * 9  # partial rows kept, failed replication absent
    assert outcome.manifest["counts"]["summaries"] == 0
    assert _status_of(doc, "TEST-048") == ["deferred"]  # not computed on a partial grid


def test_failure_in_first_replication_saves_empty_failed_run(tmp_path, harness):
    harness.run_kwargs["factory"] = lambda eid: synthetic_run(eid, completed=0, failure_at=0)
    outcome = execute_core(_config(), tmp_path / "core-first", git_state=GIT)
    assert (outcome.run_status, outcome.validation_status) == ("failed", "fail")
    assert outcome.manifest["counts"]["estimates"] == 0


# --- no overwrite -------------------------------------------------------------------------------


def test_existing_directory_is_never_overwritten(tmp_path, harness):
    root = tmp_path / "core-exists"
    root.mkdir()
    sentinel = root / "keep.txt"
    sentinel.write_text("precious")
    with pytest.raises(OutputCollisionError):
        execute_core(_config(), root, evidence_path=_write_evidence(tmp_path / "e.json"), git_state=GIT)
    assert sentinel.read_text() == "precious" and list(root.iterdir()) == [sentinel]
    assert harness.grid_calls == 0


def test_dangling_symlink_counts_as_existing(tmp_path, harness):
    link = tmp_path / "core-link"
    os.symlink(tmp_path / "nowhere", link)
    with pytest.raises(OutputCollisionError):
        execute_core(_config(), link, git_state=GIT)
    assert os.path.islink(link) and harness.grid_calls == 0


def test_second_run_into_saved_run_leaves_bytes_unchanged(tmp_path):
    evidence = _write_evidence(tmp_path / "e.json")
    root = tmp_path / "core-twice"
    execute_core(_config(), root, evidence_path=evidence, git_state=GIT)
    before = _tree_hash(root)
    with pytest.raises(OutputCollisionError):
        execute_core(_config(), root, evidence_path=evidence, git_state=GIT)
    assert _tree_hash(root) == before


@pytest.mark.parametrize("name", ["bad name", "-leading", "", "a" * 65, "semi;colon"])
def test_invalid_experiment_id_rejected_before_anything(name, tmp_path, harness, monkeypatch):
    # An empty final component only exists for Path("."): tmp_path itself has a valid name
    # and would be refused as a collision instead of an invalid ID.
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SchemaError):
        execute_core(_config(), tmp_path / name if name else Path("."), git_state=GIT)
    assert harness.grid_calls == 0 and not any(tmp_path.iterdir())


# --- CLI exit codes (preflight and main; mocked grid) -----------------------------------------


def _cli(tmp_path, *extra, name="cli-run"):
    return main(["--output-dir", str(tmp_path / name), *extra])


def test_cli_complete_core_exit_zero_and_summary_json(tmp_path, capsys):
    evidence = _write_evidence(tmp_path / "e.json")
    assert _cli(tmp_path, "--evidence", str(evidence)) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["run_status"] == "complete_core" and out["validation_status"] == "pass"
    assert out["counts"]["estimates"] == 27000 and out["unresolved"] == []


def test_cli_incomplete_exit_four_failed_exit_one(tmp_path, harness, capsys):
    assert _cli(tmp_path, name="cli-incomplete") == 4
    assert json.loads(capsys.readouterr().out)["run_status"] == "failed"
    harness.run_kwargs["factory"] = lambda eid: synthetic_run(eid, completed=3, failure_at=3)
    assert _cli(tmp_path, name="cli-failed") == 1


def test_cli_usage_errors_exit_two_and_existing_output_untouched(tmp_path, capsys):
    (tmp_path / "cli-exists").mkdir()
    assert _cli(tmp_path, name="cli-exists") == 2
    assert list((tmp_path / "cli-exists").iterdir()) == []
    stale = _write_evidence(tmp_path / "stale.json", revision="b" * 40)
    assert _cli(tmp_path, "--evidence", str(stale), name="cli-stale") == 2
    assert not (tmp_path / "cli-stale").exists()
    assert _cli(tmp_path, "--evidence", str(tmp_path / "missing.json"), name="cli-missing") == 2
    capsys.readouterr()


def test_preflight_reports_gaps_without_simulating_or_writing(tmp_path, harness, capsys):
    assert _cli(tmp_path, "--preflight", name="pf-1") == 4
    info = json.loads(capsys.readouterr().out)
    assert info["missing_evidence"] == EXEC_IDS and info["plan"]["replications"] == 3000
    assert _cli(tmp_path, "--preflight", "--evidence", str(_write_evidence(tmp_path / "e.json")), name="pf-2") == 0
    assert json.loads(capsys.readouterr().out)["missing_evidence"] == []
    assert harness.grid_calls == 0 and not (tmp_path / "pf-1").exists() and not (tmp_path / "pf-2").exists()
    (tmp_path / "pf-3").mkdir()
    assert _cli(tmp_path, "--preflight", name="pf-3") == 2


def test_cli_seed_override_cannot_change_plan_and_level_configs_refused(tmp_path, harness):
    assert _cli(tmp_path, "--preflight", "--seed", "99", name="pf-seed") == 4  # plan still valid; evidence gap only
    level2 = tmp_path / "level2.json"
    raw = json.loads(Path(DEFAULT_CONFIG).read_text())
    raw["level2_enabled"] = True
    level2.write_text(json.dumps(raw))
    assert _cli(tmp_path, "--config", str(level2), "--preflight", name="pf-l2") == 2
    assert harness.grid_calls == 0
