"""Full balanced Level 1 orchestration and certification gate (T22; SPEC §§14-19).

``python -m adaptivehealth.core_run --output-dir results/<experiment_id> [--config C]
[--seed S] [--evidence E] [--preflight]`` runs the frozen core: balanced logging,
``n_train = n_eval`` in {500, 1000, 2000}, B = 1000 each (3000 replications, 27,000 estimate
rows, 27 summaries, 6000 fit records, 3 analytic truths). It reuses T19 ``run_experiment``,
T20 ``summarize_estimates``, T21 seeded screens / TEST-048 and the T16 atomic writer; it
adds no statistics, estimator, policy or scientific option. Optional Level 2/3 configs are
refused.

Honest status rules (nothing is invented, retried, reseeded, dropped or normalized):

* ``complete_core`` is written only when every replication finished, every hard check passed
  and ``validation.json`` accounts for every mandatory TEST ID with real evidence
  (``outputs.check_validation`` is the final judge; a rejection downgrades the run).
* A replication error stops the run (no retry); the partial rows, ``failures.json`` and
  validation status ``fail`` are saved with run status ``failed``.
* A hard failed check (seeded screen, count/recompute check or supplied evidence) saves a
  ``failed`` run with validation ``fail``. If the screens hard-fail, the grid is not run.
* If the grid finished but evidence is missing or a stochastic flag has no recorded triage,
  the run is saved as ``failed`` (the only non-certified manifest status for final mode)
  with validation ``incomplete``, no failure log, and a note/warnings naming the exact gap.

Evidence for TEST IDs this module cannot execute itself (unit/negative-fixture suites, I/O
and CLI checks, ...) comes from ``--evidence`` (``evidence_v1`` JSON written from commands
actually executed; see :func:`load_evidence`). It must name the current git revision and
each entry needs the command and exit code; ``pass`` requires exit code 0. IDs executed here
(TEST-003/005/007 seeded screens, TEST-023 plan, TEST-032 actual counts + independent summary
recomputation, TEST-048, TEST-035 accounting) may not be supplied as evidence. Triage text
for stochastic ``review`` flags is likewise supplied, never generated.

Exit codes: 0 ``complete_core`` saved; 1 ``failed`` run saved (replication or hard check
failure); 4 grid saved as ``failed`` with validation ``incomplete`` (evidence/triage gap, or
``--preflight`` found a gap); 2 invalid usage/config/evidence/existing output; 3 not written.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import logging
import math
import os
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from adaptivehealth.config import ConfigError, ExperimentConfig, load_config
from adaptivehealth.experiment import (
    ROWS_PER_REPLICATION,
    EstimateRecord,
    ExperimentRun,
    run_experiment,
)
from adaptivehealth.metrics import (
    FAIL,
    PASS,
    REVIEW,
    ScreenResult,
    SummaryRecord,
    flagged_checks,
    run_assignment_screen,
    run_context_screen,
    run_reward_screen,
    screen_summaries,
    summarize_estimates,
)
from adaptivehealth.outputs import (
    _CORE_TEST_IDS,
    _POST_CORE_TEST_IDS,
    EXPERIMENT_ID_PATTERN,
    OUTPUT_SCHEMA_VERSION,
    RunOutput,
    collect_git_state,
    load_json,
    read_run_outputs,
    write_run_outputs,
)
from adaptivehealth.run import log_failure
from adaptivehealth.simulation import (
    ExperimentIncompleteError,
    OutputCollisionError,
    ProvenanceError,
    SchemaError,
    analytic_policy_value,
    truth_table,
)

LOGGER = logging.getLogger("adaptivehealth.core_run")

CORE_SIZES: tuple[int, ...] = (500, 1000, 2000)
CORE_B = 1000
EXPECTED = {"replications": 3000, "estimates": 27000, "summaries": 27, "fit_diagnostics": 6000, "truths": 3}
EVIDENCE_SCHEMA = "evidence_v1"
DEFAULT_CONFIG = Path(__file__).resolve().parents[2] / "config" / "design_v1.json"
MANDATORY_IDS = _CORE_TEST_IDS | _POST_CORE_TEST_IDS
RUNNER_OWNED_IDS = frozenset({"TEST-003", "TEST-005", "TEST-007", "TEST-023", "TEST-032",
                              "TEST-035", "TEST-048"})
RECOMPUTE_TOLERANCE = 1e-9  # relative, plus 1e-12 absolute; independent fsum recomputation
_STATUSES = ("pass", "fail", "review", "deferred")


# --- TEST-023: plan ---------------------------------------------------------------------


def check_core_plan(config: ExperimentConfig) -> dict[str, int]:
    """TEST-023: the configured plan is exactly the final balanced core (before simulating)."""
    if not isinstance(config, ExperimentConfig):
        raise ConfigError("config: expected ExperimentConfig")
    if config.is_smoke:
        raise ConfigError("core run requires a final-mode configuration, not smoke")
    if config.level2_enabled or config.level3_enabled:
        raise ConfigError("optional Level 2/3 are out of scope for the core run; disable them")
    keys = list(config.iter_replications())
    expected = [("balanced", n, b) for n in CORE_SIZES for b in range(1, CORE_B + 1)]
    if (
        config.scenarios != ("balanced",) or tuple(config.sample_sizes) != CORE_SIZES
        or config.replications_per_condition != CORE_B or not config.n_train_equals_n_eval
        or keys != expected or len(set(keys)) != EXPECTED["replications"]
    ):
        raise ConfigError("plan is not exactly balanced n in {500,1000,2000}, b=1..1000, n_train=n_eval")
    return {"replications": len(keys), "estimates": len(keys) * ROWS_PER_REPLICATION,
            "fit_diagnostics": 2 * len(keys)}


# --- supplied evidence and triage ---------------------------------------------------------


@dataclass(frozen=True)
class Evidence:
    tests: tuple[dict[str, Any], ...] = ()
    triage: tuple[tuple[str, str, str], ...] = ()  # (test_id, label, resolution)


def load_evidence(path: Path, git_revision: str) -> Evidence:
    """Parse an ``evidence_v1`` file; reject stale, malformed or runner-owned entries.

    ``{"schema_version": "evidence_v1", "git_revision": <40-hex HEAD>, "tests": [{"test_id",
    "kind", "status", "command", "exit_code", "detail", ["seed"], ["resolution"]}],
    "triage": [{"test_id", "label", "resolution"}]}``. Nothing is inferred or upgraded.
    """
    try:
        doc = load_json(Path(path).read_bytes(), "evidence")
    except OSError as error:
        raise SchemaError(f"evidence: cannot read {path}: {error}") from error
    if not isinstance(doc, dict) or not {"schema_version", "git_revision", "tests"} <= set(doc) <= {
        "schema_version", "git_revision", "tests", "triage"
    }:
        raise SchemaError("evidence: keys must be schema_version, git_revision, tests[, triage]")
    if doc["schema_version"] != EVIDENCE_SCHEMA:
        raise SchemaError(f"evidence: schema_version must be {EVIDENCE_SCHEMA!r}")
    if git_revision == "unavailable" or doc["git_revision"] != git_revision:
        raise ProvenanceError(
            f"evidence is for revision {doc['git_revision']!r}, current is {git_revision!r}; stale evidence rejected"
        )
    if not isinstance(doc["tests"], list):
        raise SchemaError("evidence: tests must be a list")
    tests = []
    for t in doc["tests"]:
        need = {"test_id", "kind", "status", "command", "exit_code", "detail"}
        if not isinstance(t, dict) or not need <= set(t) <= need | {"seed", "resolution"}:
            raise SchemaError(f"evidence: malformed entry {t!r}")
        tid = t["test_id"]
        if (
            type(tid) is not str or tid not in MANDATORY_IDS or t["kind"] not in ("exact", "stochastic")
            or t["status"] not in _STATUSES or type(t["command"]) is not str or not t["command"].strip()
            or type(t["exit_code"]) is not int or type(t["detail"]) is not str or not t["detail"].strip()
            or type(t.get("seed")) not in (int, type(None)) or type(t.get("resolution", "")) is not str
        ):
            raise SchemaError(f"evidence: invalid entry {t!r}")
        if tid in RUNNER_OWNED_IDS:
            raise ProvenanceError(f"evidence: {tid} is executed by this module and cannot be supplied")
        if t["status"] == "pass" and t["exit_code"] != 0:
            raise SchemaError(f"evidence: {tid} claims pass with exit code {t['exit_code']}")
        entry: dict[str, Any] = {
            "test_id": tid, "kind": t["kind"], "status": t["status"], "seed": t.get("seed"),
            "detail": f"[command: {t['command']}; exit_code: {t['exit_code']}] {t['detail']}",
        }
        if t.get("resolution"):
            entry["resolution"] = t["resolution"]
        tests.append(entry)
    triage = []
    for r in doc.get("triage", []):
        if (not isinstance(r, dict) or set(r) != {"test_id", "label", "resolution"}
                or any(type(v) is not str or not v.strip() for v in r.values())):
            raise SchemaError(f"evidence: malformed triage {r!r}")
        triage.append((r["test_id"], r["label"], r["resolution"]))
    return Evidence(tuple(tests), tuple(triage))


def missing_evidence(evidence: Evidence) -> list[str]:
    """Mandatory IDs that neither this module nor the evidence file can account for."""
    supplied = {t["test_id"] for t in evidence.tests if t["status"] != "deferred"}
    return sorted(MANDATORY_IDS - RUNNER_OWNED_IDS - _POST_CORE_TEST_IDS - supplied)


# --- independent summary recomputation and count checks (TEST-032) ------------------------


def recompute_summaries(
    estimates: tuple[EstimateRecord, ...], summaries: tuple[SummaryRecord, ...]
) -> tuple[float, list[str]]:
    """Recompute every cell with ``math.fsum`` straight from the rows; return (max rel diff, problems)."""
    errors: dict[tuple[str, int, str, str], dict[int, float]] = defaultdict(dict)
    for r in estimates:
        errors[(r.logging_scenario, r.n_eval, r.policy, r.estimator)][r.replication_id] = (
            r.estimate - analytic_policy_value(r.policy)
        )
    problems, worst = [], 0.0
    if {(s.logging_scenario, s.n_eval, s.policy, s.estimator) for s in summaries} != set(errors):
        return math.inf, ["summary cells differ from estimate cells"]
    for s in summaries:
        by_b = errors[(s.logging_scenario, s.n_eval, s.policy, s.estimator)]
        e = [by_b[b] for b in sorted(by_b)]
        b_count = len(e)
        bias = math.fsum(e) / b_count
        var = math.fsum((x - bias) ** 2 for x in e) / (b_count - 1)
        expected = {"bias": bias, "empirical_variance": var, "empirical_sd": math.sqrt(var),
                    "rmse": math.sqrt(math.fsum(x * x for x in e) / b_count),
                    "mcse_bias": math.sqrt(var) / math.sqrt(b_count)}
        if s.replications != b_count:
            problems.append(f"{s.logging_scenario} n={s.n_eval} {s.policy}/{s.estimator}: replications")
        for name, want in expected.items():
            got = getattr(s, name)
            diff = abs(got - want)
            worst = max(worst, diff / max(abs(want), 1e-300) if diff > 1e-12 else 0.0)
            if diff > 1e-12 + RECOMPUTE_TOLERANCE * abs(want):
                problems.append(f"{s.logging_scenario} n={s.n_eval} {s.policy}/{s.estimator} {name}: {got!r} vs {want!r}")
    return worst, problems


def count_check(run: ExperimentRun, summaries: tuple[SummaryRecord, ...] | None) -> tuple[str, str]:
    """TEST-032 on the actual rows: exact counts, unique finite keys, summary recomputation."""
    est, fits = run.estimates, run.fit_diagnostics
    problems: list[str] = []
    if not run.complete:
        problems.append(f"run incomplete: {len(run.completed_keys)}/{len(run.planned_keys)} replications")
    per_rep = Counter((r.logging_scenario, r.n_train, r.replication_id) for r in est)
    per_size = Counter((r.logging_scenario, r.n_train) for r in est)
    if len(est) != EXPECTED["estimates"]:
        problems.append(f"estimates {len(est)} != {EXPECTED['estimates']}")
    if len(per_rep) != EXPECTED["replications"] or any(c != ROWS_PER_REPLICATION for c in per_rep.values()):
        problems.append("replication/9-row accounting")
    if sorted(per_size.items()) != [(("balanced", n), 9000) for n in CORE_SIZES]:
        problems.append(f"rows per size {dict(per_size)}")
    if len({r.key for r in est}) != len(est):
        problems.append("duplicate estimate key")
    if not all(math.isfinite(v) for r in est for v in (r.estimate, r.error, r.squared_error)):
        problems.append("non-finite estimate value")
    if len(fits) != EXPECTED["fit_diagnostics"] or Counter(f.model_type for f in fits) != {"full": 3000, "reduced": 3000}:
        problems.append(f"fit diagnostics {len(fits)}")
    detail = (f"replications={len(per_rep)}/3000; estimates={len(est)}/27000; "
              f"fit_diagnostics={len(fits)}/6000; summaries={0 if summaries is None else len(summaries)}/27")
    if summaries is None:
        problems.append("summaries unavailable")
    else:
        if len(summaries) != EXPECTED["summaries"]:
            problems.append(f"summaries {len(summaries)}")
        worst, bad = recompute_summaries(est, summaries)
        problems += bad
        detail += f"; independent fsum recompute of all cells: max relative diff={worst!r}"
    status = "fail" if problems else "pass"
    return status, detail + (f"; PROBLEMS: {problems}" if problems else "")


# --- validation assembly -------------------------------------------------------------------


def _entry(test_id: str, kind: str, status: str, detail: str, seed: int | None = None) -> dict[str, Any]:
    return {"test_id": test_id, "kind": kind, "status": status, "seed": seed, "detail": detail}


def _unresolved(tests: list[dict[str, Any]]) -> list[str]:
    by_id: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for t in tests:
        by_id[t["test_id"]].append(t)
    out = []
    for tid in sorted(MANDATORY_IDS - {"TEST-035"}):
        if tid not in by_id:
            out.append(f"{tid}: no evidence recorded")
            continue
        for t in by_id[tid]:
            if t["status"] == "deferred" and tid in _CORE_TEST_IDS:
                out.append(f"{tid}: deferred")
            elif t["status"] == "review" and not t.get("resolution"):
                out.append(f"{tid}: review flag without recorded triage")
    return out


def _screen_entries(results: list[ScreenResult], triage: tuple[tuple[str, str, str], ...]) -> tuple[list[dict], list[str]]:
    unused = {(t, l): r for t, l, r in triage}
    entries, resolutions = [], []
    for res in results:
        e = res.as_validation_entry()
        text = unused.pop((res.test_id, res.label), None)
        if text is not None:
            if e["status"] != REVIEW:
                raise SchemaError(f"triage given for {res.test_id}/{res.label} which is {e['status']}, not review")
            e["resolution"] = text
            resolutions.append(f"{res.test_id}/{res.label}: {text}")
        entries.append(e)
    foreign = [k for k in unused if k[0] in {r.test_id for r in results} or k[0] not in MANDATORY_IDS]
    leftover = [k for k in unused if k not in foreign]
    if foreign:
        raise SchemaError(f"triage matches no executed screen: {sorted(foreign)}")
    for tid, label in leftover:  # triage for evidence-supplied IDs is recorded as-is
        resolutions.append(f"{tid}/{label}: {unused[(tid, label)]}")
    return entries, resolutions


def build_validation(
    experiment_id: str, run: ExperimentRun | None, screens: list[ScreenResult], evidence: Evidence,
    plan_detail: str, summaries: tuple[SummaryRecord, ...] | None, summary_error: str | None,
    extra_warnings: list[str], grid_skipped_reason: str | None,
) -> tuple[dict[str, Any], list[ScreenResult], list[str]]:
    """Assemble ``validation.json`` from executed evidence only; returns (doc, all screens, unresolved)."""
    results = list(screens)
    tests: list[dict[str, Any]] = []
    seed = screens[0].seed if screens else None
    tests.append(_entry("TEST-023", "exact", "pass", plan_detail))
    if run is None:
        tests.append(_entry("TEST-032", "exact", "fail", f"grid not run: {grid_skipped_reason}"))
        tests.append(_entry("TEST-048", "stochastic", "deferred", "not computed: no estimates"))
    else:
        status, detail = count_check(run, summaries)
        tests.append(_entry("TEST-032", "exact", status, detail))
        if summaries is not None and run.complete:
            results.append(screen_summaries(summaries, seed=seed, final=True))
        else:
            why = summary_error or "grid incomplete"
            tests.append(_entry("TEST-048", "stochastic", "deferred", f"not computed: {why}"))
    screen_entries, resolutions = _screen_entries(results, evidence.triage)
    tests = screen_entries + tests + [dict(t) for t in evidence.tests]
    have = {t["test_id"] for t in tests}
    for tid in sorted(_POST_CORE_TEST_IDS - have):
        tests.append(_entry(tid, "exact", "deferred",
                            "post-core deliverable check; not executed at T22 and not claimed"))
    unresolved = _unresolved(tests)
    failed = [t["test_id"] for t in tests if t["status"] == "fail"]
    if failed:
        status35, detail35 = "fail", f"hard failures: {sorted(set(failed))}"
    elif unresolved:
        status35, detail35 = "deferred", f"unaccounted mandatory checks: {unresolved}"
    else:
        status35, detail35 = "pass", "every mandatory TEST ID recorded; no failures or unresolved reviews"
    tests.append(_entry("TEST-035", "exact", status35, detail35))
    failing_keys: list[str] = []
    if run is not None and run.failure is not None:
        f = run.failure
        failing_keys = [f"{f.logging_scenario}:{f.n_train}:{f.replication_id}"]
    status = "fail" if (failed or failing_keys or run is None) else "incomplete" if unresolved else "pass"
    flagged = [f"{tid}/{label}: {check} -> {st}" for tid, label, check, st in flagged_checks(results)]
    doc = {
        "schema_version": OUTPUT_SCHEMA_VERSION,
        "experiment_id": experiment_id,
        "status": status,
        "tests": tests,
        "failing_run_keys": failing_keys,
        "warnings": extra_warnings + [f"flagged check: {x}" for x in flagged]
        + [f"unaccounted: {x}" for x in unresolved],
        "resolutions": resolutions,
        "optional_features": {"level2": "not_run", "level3": "not_run"},
    }
    return doc, results, unresolved


# --- orchestration --------------------------------------------------------------------------


@dataclass(frozen=True)
class CoreOutcome:
    run_status: str
    validation_status: str
    grid_failed: bool
    unresolved: tuple[str, ...]
    manifest: dict[str, Any]


def _progress(total: int):
    started, done = time.perf_counter(), [0]

    def sink(key: tuple[str, int, int], _result: Any) -> None:
        done[0] += 1
        if done[0] % 100 == 0 or done[0] == total:
            LOGGER.info("replications %d/%d (last %s) elapsed %.1fs", done[0], total, key,
                        time.perf_counter() - started)
    return sink


def execute_core(
    config: ExperimentConfig, output_dir: Path, *, evidence_path: Path | None = None,
    git_state: dict[str, Any] | None = None, environment: dict[str, Any] | None = None,
) -> CoreOutcome:
    """Run the full balanced core and save exactly one run directory (never overwritten)."""
    root = Path(output_dir)
    experiment_id = root.name
    if not EXPERIMENT_ID_PATTERN.fullmatch(experiment_id):
        raise SchemaError(f"experiment_id must match {EXPERIMENT_ID_PATTERN.pattern}, got {experiment_id!r}")
    if os.path.lexists(root):
        raise OutputCollisionError(f"{root} already exists; finalized runs are never overwritten",
                                   experiment_id=experiment_id)
    plan = check_core_plan(config)
    git = git_state if git_state is not None else collect_git_state()
    evidence = load_evidence(evidence_path, git["revision"]) if evidence_path else Evidence()
    warnings = []
    if git["dirty"] is not False:
        warnings.append(f"git dirty flag is {git['dirty']!r}: run may not match the committed revision")
    plan_detail = (f"final-mode balanced plan before simulation: n={list(CORE_SIZES)}, B={CORE_B}, "
                   f"n_train=n_eval; replications={plan['replications']}, estimate rows={plan['estimates']}, "
                   f"fit rows={plan['fit_diagnostics']}; level2/level3 disabled")

    screens = [run_context_screen(), run_assignment_screen("balanced"),
               run_assignment_screen("unequal"), run_reward_screen()]
    hard = [f for f in flagged_checks(screens) if f[3] == FAIL]
    run: ExperimentRun | None = None
    skipped = None
    if hard:
        skipped = f"seeded screens hard-failed: {hard}"
        LOGGER.error("%s; grid not run", skipped)
    else:
        run = run_experiment(config, experiment_id=experiment_id, sink=_progress(plan["replications"]))
        if run.failure is not None:
            log_failure(run.failure)

    summaries: tuple[SummaryRecord, ...] | None = None
    summary_error = None
    if run is not None and run.complete:
        try:
            summaries = summarize_estimates(run.estimates, truth_table(), final=True)
        except (SchemaError, ExperimentIncompleteError) as error:
            summary_error = f"{type(error).__name__}: {error}"

    def assemble(extra: list[str]) -> tuple[dict[str, Any], list[str]]:
        doc, _, unresolved = build_validation(
            experiment_id, run, screens, evidence, plan_detail, summaries, summary_error,
            warnings + extra, skipped)
        return doc, unresolved

    validation, unresolved = assemble([])
    summary_rows = None if summaries is None else tuple(dataclasses.asdict(s) for s in summaries)
    estimates = () if run is None else run.estimates
    fits = () if run is None else run.fit_diagnostics
    failures = () if run is None or run.failure is None else (run.failure,)

    def save(status: str, doc: dict[str, Any], note: str) -> dict[str, Any]:
        output = RunOutput(
            config=config, experiment_id=experiment_id, run_status=status, estimates=estimates,
            fit_diagnostics=fits, validation=doc, summaries=summary_rows, note=note, failures=failures)
        manifest = write_run_outputs(output, root, git_state=git, environment=environment)
        read_run_outputs(root, expected_experiment_id=experiment_id)  # independent re-verification
        return manifest

    if validation["status"] == "pass":
        note = "complete_core: balanced Level 1; interpretation is the student's"
        try:
            manifest = save("complete_core", validation, note)
            return CoreOutcome("complete_core", "pass", False, (), manifest)
        except (ExperimentIncompleteError, SchemaError, ProvenanceError) as error:
            # output validation rejected the claim: save the executed grid, uncertified
            validation, unresolved = assemble([f"complete_core rejected by output validation: {error}"])
            validation["status"] = "incomplete"
            unresolved = [*unresolved, f"output validation: {error}"]
    if validation["status"] == "fail":
        what = "replication failure" if failures else "hard check failure or grid not run"
        note = f"failed: {what}; see validation.json and failures.json; not a core result"
    else:
        note = ("NOT CERTIFIED: grid finished but validation is incomplete (" + "; ".join(unresolved)
                + "); run status 'failed' is the only uncertified final-mode status")
    manifest = save("failed", validation, note)
    return CoreOutcome("failed", validation["status"], bool(failures), tuple(unresolved), manifest)


def preflight(config: ExperimentConfig, output_dir: Path, evidence_path: Path | None) -> dict[str, Any]:
    """Validate plan, output path and evidence coverage without simulating or writing."""
    root = Path(output_dir)
    if not EXPERIMENT_ID_PATTERN.fullmatch(root.name):
        raise SchemaError(f"experiment_id must match {EXPERIMENT_ID_PATTERN.pattern}, got {root.name!r}")
    if os.path.lexists(root):
        raise OutputCollisionError(f"{root} already exists", experiment_id=root.name)
    plan = check_core_plan(config)
    git = collect_git_state()
    evidence = load_evidence(evidence_path, git["revision"]) if evidence_path else Evidence()
    return {"plan": plan, "git": git, "missing_evidence": missing_evidence(evidence),
            "triage_entries": len(evidence.triage)}


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="python -m adaptivehealth.core_run", allow_abbrev=False,
        description="Run and save the full balanced Level 1 core (design_v1, B=1000 x 3 sizes).")
    p.add_argument("--output-dir", required=True, help="new run directory; its name is the experiment ID")
    p.add_argument("--config", default=str(DEFAULT_CONFIG), help="design_v1 JSON (final mode)")
    p.add_argument("--seed", type=int, default=None, help="base seed (default: the config's base_seed)")
    p.add_argument("--evidence", default=None, help="evidence_v1 JSON from actually executed checks")
    p.add_argument("--preflight", action="store_true", help="check plan/evidence only; no simulation or write")
    return p


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    logging.basicConfig(stream=sys.stderr, level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    started = time.perf_counter()
    root = Path(args.output_dir)
    evidence = Path(args.evidence) if args.evidence else None
    try:
        config = load_config(Path(args.config), mode="final")
        if args.seed is not None:
            config = dataclasses.replace(config, base_seed=args.seed)  # re-validated on construction
        if args.preflight:
            info = preflight(config, root, evidence)
            print(json.dumps(info, sort_keys=True))
            return 4 if info["missing_evidence"] else 0
        outcome = execute_core(config, root, evidence_path=evidence)
    except (ConfigError, SchemaError, ProvenanceError, OutputCollisionError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    except (OSError, ValueError, RuntimeError, ArithmeticError) as error:
        print(f"error: run could not be written: {type(error).__name__}: {error}", file=sys.stderr)
        return 3
    print(json.dumps({
        "experiment_id": root.name, "run_status": outcome.run_status,
        "validation_status": outcome.validation_status, "counts": outcome.manifest["counts"],
        "unresolved": list(outcome.unresolved), "output_dir": str(root),
        "runtime_seconds": round(time.perf_counter() - started, 3),
        "storage_bytes": sum(p.stat().st_size for p in root.rglob("*") if p.is_file()),
    }, sort_keys=True))
    if outcome.run_status == "complete_core":
        return 0
    return 1 if outcome.validation_status == "fail" else 4


if __name__ == "__main__":
    sys.exit(main())
