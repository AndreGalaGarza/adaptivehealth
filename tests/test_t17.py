"""T17 compliance tests: one saved smoke replication (9 rows, 2 fit records), failure
injection with context and artifact, collision/replay, invalid inputs, and the
fit-diagnostic out-of-range bound (counts span both action columns, so up to 2*n)."""

from __future__ import annotations

import copy
import dataclasses
import json
import logging
from pathlib import Path

import pytest

from adaptivehealth import outputs, run
from adaptivehealth.config import ConfigError, load_config
from adaptivehealth.outputs import read_run_outputs
from adaptivehealth.simulation import (
    ExperimentIncompleteError,
    NumericalFitError,
    SchemaError,
)

CONFIG = Path(__file__).resolve().parents[1] / "config" / "design_v1.json"
GIT = {"revision": "unavailable", "dirty": "unavailable"}
ENV = {"python": "x", "platform": "x", "packages": {}, "blas": "unavailable"}


def _cli(tmp_path: Path, name: str, seed: int = 20260101, *extra: str) -> tuple[int, Path]:
    out = tmp_path / name
    code = run.main(["--config", str(CONFIG), "--output-dir", str(out), "--seed", str(seed), "--smoke", *extra])
    return code, out


@pytest.fixture(scope="module")
def saved(tmp_path_factory):
    base = tmp_path_factory.mktemp("t17_saved")
    code, out = _cli(base, "t17_one")
    return code, out, read_run_outputs(out)


# --- CLI: exactly one saved replication -------------------------------------------------


def test_cli_saves_one_replication_9_rows_2_fits(saved):
    code, out, data = saved
    assert code == 0
    assert len(data["estimates"]) == 9
    assert len(data["fit_diagnostics"]) == 2
    keys = {(r["logging_scenario"], r["n_train"], r["replication_id"]) for r in data["estimates"]}
    assert keys == {("balanced", 500, 1)}
    assert data["manifest"]["run_status"] == "smoke_only"
    assert data["validation"]["status"] == "incomplete" and data["validation"]["tests"] == []


def test_cli_counts_keep_configured_and_planned_distinct(saved):
    counts = saved[2]["manifest"]["counts"]
    assert counts["estimates"] == 9 and counts["fit_diagnostics"] == 2
    assert counts["replications_present"] == 1 and counts["replications_planned"] == 1
    assert counts["estimates_planned"] == 9 and counts["fit_diagnostics_planned"] == 2
    # configured plan (3 smoke sizes x 1) is still reported, not rewritten
    assert counts["replications_expected"] == 3
    assert counts["estimates_expected"] == 27 and counts["fit_diagnostics_expected"] == 6


def test_cli_stdout_reports_actual_counts(tmp_path, capsys):
    code, _ = _cli(tmp_path, "t17_stdout")
    payload = json.loads(capsys.readouterr().out)
    assert code == 0 and payload["run_status"] == "smoke_only"
    assert payload["counts"]["estimates"] == 9


def test_full_smoke_fixture_still_supported(tmp_path):
    config = dataclasses.replace(load_config(CONFIG, mode="smoke"), base_seed=7)
    status, manifest = run.run_smoke(config, tmp_path / "t17_full", git_state=GIT, environment=ENV)
    assert status == "smoke_only"
    counts = manifest["counts"]
    assert counts["estimates"] == 27 and counts["fit_diagnostics"] == 6
    assert "replications_planned" not in counts
    read_run_outputs(tmp_path / "t17_full")


def test_reduced_plan_rejects_extra_or_missing_replications(saved):
    data = saved[2]
    cfg, eid = data["config"], "t17_one"
    args = (data["truths"], data["estimates"], data["fit_diagnostics"], None)
    outputs._check_tables(cfg, eid, "smoke_only", *args, 1)
    with pytest.raises(ExperimentIncompleteError):  # plan says 2 replications, only 1 stored
        outputs._check_tables(cfg, eid, "smoke_only", *args, 2)
    with pytest.raises(ExperimentIncompleteError):  # stored rows without a reduced plan
        outputs._check_tables(cfg, eid, "smoke_only", *args, None)


@pytest.mark.parametrize("planned", [0, -1, 4, True, 1.0])
def test_invalid_planned_count_rejected(saved, planned):
    data = saved[2]
    with pytest.raises(SchemaError):
        outputs._check_tables(
            data["config"], "t17_one", "smoke_only", data["truths"], data["estimates"],
            data["fit_diagnostics"], None, planned,
        )


def test_final_mode_cannot_use_reduced_plan(saved):
    data = saved[2]
    cfg = copy.deepcopy(data["config"])
    cfg["mode"] = "final"
    with pytest.raises(ExperimentIncompleteError):
        outputs._check_tables(
            cfg, "t17_one", "complete_core", data["truths"], data["estimates"],
            data["fit_diagnostics"], None, 1,
        )
    with pytest.raises(ExperimentIncompleteError):  # final-mode completeness is unchanged
        outputs._check_tables(
            cfg, "t17_one", "complete_core", data["truths"], data["estimates"],
            data["fit_diagnostics"], None,
        )


def test_run_smoke_rejects_bad_max_replications(tmp_path):
    config = load_config(CONFIG, mode="smoke")
    for bad in (0, -2, True, 1.5):
        with pytest.raises(ConfigError):
            run.run_smoke(config, tmp_path / "t17_bad", max_replications=bad)
    assert not (tmp_path / "t17_bad").exists()


# --- out-of-range prediction bound ------------------------------------------------------


def test_out_of_range_count_allows_up_to_2n(saved):
    data = saved[2]
    fits = copy.deepcopy(data["fit_diagnostics"])
    n = fits[0]["n_train"]

    def check(value):
        fits[0]["outside_reward_range_prediction_count"] = value
        outputs._check_tables(
            data["config"], "t17_one", "smoke_only", data["truths"], data["estimates"], fits, None, 1
        )

    check(n + 1)  # above n but within the two-column bound
    check(2 * n)
    for bad in (2 * n + 1, -1):
        with pytest.raises(SchemaError):
            check(bad)


# --- failure injection ------------------------------------------------------------------


def _boom(*args, **kwargs):
    raise NumericalFitError("injected rank failure", experiment_id="t17_fail", scenario="balanced", n=500, b=1)


def test_cli_failure_logged_with_context_and_saved(tmp_path, monkeypatch, caplog):
    monkeypatch.setattr(run, "run_replication", _boom)
    with caplog.at_level(logging.ERROR, logger="adaptivehealth.run"):
        code, out = _cli(tmp_path, "t17_fail")
    assert code == 1
    text = caplog.text
    for piece in ("experiment_id=t17_fail", "scenario=balanced", "n=500", "b=1", "NumericalFitError"):
        assert piece in text
    data = read_run_outputs(out)
    assert data["manifest"]["run_status"] == "failed"
    assert data["manifest"]["counts"]["estimates"] == 0
    assert data["manifest"]["counts"]["replications_planned"] == 1
    assert data["validation"]["status"] == "fail"
    assert data["validation"]["failing_run_keys"] == ["balanced:500:1"]
    (failure,) = data["failures"]["failures"]
    assert failure["error_type"] == "NumericalFitError" and failure["project_error"] is True
    assert failure["n_train"] == failure["n_eval"] == 500 and failure["replication_id"] == 1
    assert failure["error_context"]["experiment_id"] == "t17_fail"
    assert failure["error_context"]["scenario"] == "balanced"
    assert failure["error_context"]["n"] == 500 and failure["error_context"]["b"] == 1


def test_failure_after_success_keeps_finished_and_stops(tmp_path, monkeypatch):
    real = run.run_replication
    calls = []

    def flaky(config, scenario, n, b, *, experiment_id):
        calls.append(n)
        if n == 1000:
            raise NumericalFitError("injected", experiment_id=experiment_id, scenario=scenario, n=n, b=b)
        return real(config, scenario, n, b, experiment_id=experiment_id)

    monkeypatch.setattr(run, "run_replication", flaky)
    config = dataclasses.replace(load_config(CONFIG, mode="smoke"), base_seed=11)
    status, manifest = run.run_smoke(config, tmp_path / "t17_partial", git_state=GIT, environment=ENV)
    assert status == "failed" and calls == [500, 1000]  # stops: no retry, no n=2000
    assert manifest["counts"]["estimates"] == 9 and manifest["counts"]["fit_diagnostics"] == 2
    data = read_run_outputs(tmp_path / "t17_partial")
    assert [f["n_train"] for f in data["failures"]["failures"]] == [1000]
    assert data["validation"]["failing_run_keys"] == ["balanced:1000:1"]


def test_unexpected_exception_also_recorded(tmp_path, monkeypatch):
    def bad(*args, **kwargs):
        raise KeyError("injected")

    monkeypatch.setattr(run, "run_replication", bad)
    code, out = _cli(tmp_path, "t17_keyerr")
    assert code == 1
    (failure,) = read_run_outputs(out)["failures"]["failures"]
    assert failure["error_type"] == "KeyError" and failure["project_error"] is False
    assert failure["error_context"] == {}


# --- collision and replay ---------------------------------------------------------------


def test_existing_output_is_never_overwritten(saved, tmp_path, capsys):
    _, out, _ = saved
    before = {p.name: p.read_bytes() for p in out.rglob("*") if p.is_file()}
    code = run.main(["--config", str(CONFIG), "--output-dir", str(out), "--seed", "1", "--smoke"])
    assert code == 2
    assert "already exists" in capsys.readouterr().err
    assert before == {p.name: p.read_bytes() for p in out.rglob("*") if p.is_file()}
    empty = tmp_path / "t17_empty"
    empty.mkdir()
    assert run.main(["--config", str(CONFIG), "--output-dir", str(empty), "--seed", "1", "--smoke"]) == 2
    assert list(empty.iterdir()) == []


def test_replay_same_seed_reproduces_estimates_and_other_seed_differs(saved, tmp_path):
    _, out, _ = saved
    code, again = _cli(tmp_path, "t17_replay")
    assert code == 0
    name = "estimates.csv"
    first = next(out.rglob(name)).read_bytes()
    second = next(again.rglob(name)).read_bytes()
    # experiment_id is a column, so compare the numeric payload with it neutralised
    assert first.replace(b"t17_one", b"X") == second.replace(b"t17_replay", b"X")
    code, other = _cli(tmp_path, "t17_other", 99)
    assert code == 0
    assert next(other.rglob(name)).read_bytes().replace(b"t17_other", b"X") != first.replace(b"t17_one", b"X")


# --- invalid inputs ---------------------------------------------------------------------


def test_smoke_flag_is_mandatory(tmp_path):
    with pytest.raises(SystemExit) as exc:
        run.main(["--config", str(CONFIG), "--output-dir", str(tmp_path / "t17_x"), "--seed", "1"])
    assert exc.value.code == 2
    assert not (tmp_path / "t17_x").exists()


@pytest.mark.parametrize("flag", ["--replications", "--n", "--bootstrap-draws"])
def test_no_flag_for_scientific_constants(tmp_path, flag):
    with pytest.raises(SystemExit) as exc:
        run.main(["--config", str(CONFIG), "--output-dir", str(tmp_path / "t17_x"), "--seed", "1",
                  "--smoke", flag, "5"])
    assert exc.value.code == 2


def test_negative_and_nonnumeric_seed(tmp_path, capsys):
    code, out = _cli(tmp_path, "t17_negseed", -1)
    assert code == 2 and not out.exists()
    with pytest.raises(SystemExit) as exc:
        run.main(["--config", str(CONFIG), "--output-dir", str(tmp_path / "t17_y"), "--seed", "abc", "--smoke"])
    assert exc.value.code == 2


def test_missing_and_malformed_config(tmp_path):
    out = tmp_path / "t17_nocfg"
    assert run.main(["--config", str(tmp_path / "missing.json"), "--output-dir", str(out), "--seed", "1", "--smoke"]) == 2
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    assert run.main(["--config", str(bad), "--output-dir", str(out), "--seed", "1", "--smoke"]) == 2
    assert not out.exists()


def test_scientific_constant_tampering_rejected(tmp_path):
    raw = json.loads(CONFIG.read_text(encoding="utf-8"))
    raw["reward"]["kappa"] = 21
    bad = tmp_path / "tampered.json"
    bad.write_text(json.dumps(raw), encoding="utf-8")
    out = tmp_path / "t17_tamper"
    assert run.main(["--config", str(bad), "--output-dir", str(out), "--seed", "1", "--smoke"]) == 2
    assert not out.exists()


@pytest.mark.parametrize("name", ["bad name", ".hidden", "a/../..", ""])
def test_invalid_experiment_id_rejected(tmp_path, name):
    # Empty normalizes to the existing tmp_path; traversal has final component '..'.
    # Both must fail without touching the existing directory or its contents.
    sentinel = tmp_path / "sentinel"
    sentinel.write_text("keep", encoding="utf-8")
    code = run.main(["--config", str(CONFIG), "--output-dir", str(tmp_path / name), "--seed", "1", "--smoke"])
    assert code == 2
    assert sentinel.read_text(encoding="utf-8") == "keep"
    assert list(tmp_path.iterdir()) == [sentinel]


def test_run_smoke_requires_smoke_config(tmp_path):
    final = load_config(CONFIG, mode="final")
    with pytest.raises(ConfigError):
        run.run_smoke(final, tmp_path / "t17_final")
