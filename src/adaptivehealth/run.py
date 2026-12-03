"""Minimal CLI and saved smoke run (T17; SPEC §17 ``run.py``, TEST-033/047, TEST-022).

``python -m adaptivehealth.run --config C --output-dir D --seed S --smoke`` runs exactly
ONE planned replication, the first of the canonical plan (balanced, n=500, b=1: 9
estimate rows and 2 fit records), then commits it through
:func:`adaptivehealth.outputs.write_run_outputs` with status ``smoke_only``. The manifest
records the configured counts (``*_expected``) and the actually planned counts
(``*_planned``) separately. :func:`run_smoke` itself still runs the full smoke plan
(27 rows, 6 fit records for sizes 500/1000/2000) unless ``max_replications`` is given.

* Only ``--config``, ``--output-dir``, ``--seed`` and ``--smoke`` exist; there is no
  flag for any scientific constant. ``--smoke`` is mandatory: final B=1000 runs are not
  part of T17.
* The last component of ``--output-dir`` is the experiment ID; an existing path is never
  overwritten.
* If a replication raises, the run stops (no retry, redraw, reseed or skip). Replications
  finished before it are kept, the failure is logged with experiment, scenario, n and b
  and saved as ``diagnostics/failures.json`` in a ``failed`` run, and the exit code is 1.
* A smoke run is never certified: validation status is ``incomplete`` with no TEST
  recorded as passed, and no single-run error is interpreted scientifically.

Exit codes: 0 smoke_only run saved; 1 failed run saved; 2 invalid usage, configuration,
experiment ID or existing output; 3 the run could not be written.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import logging
import os
import sys
import time
from pathlib import Path
from typing import Any

from adaptivehealth.config import ConfigError, ExperimentConfig, load_config
from adaptivehealth.experiment import ReplicationFailure, record_failure, run_replication
from adaptivehealth.outputs import EXPERIMENT_ID_PATTERN, RunOutput, write_run_outputs
from adaptivehealth.simulation import OutputCollisionError, SchemaError

LOGGER = logging.getLogger("adaptivehealth.run")
SAVED_SMOKE_REPLICATIONS = 1  # PLAN T17: one saved smoke replication (9 rows, 2 fit records)
SMOKE_NOTE ="smoke_only: pipeline check; not a core result and not evidence about estimator performance"


def _validation(experiment_id: str, failures: list[ReplicationFailure]) -> dict[str, Any]:
    failed = bool(failures)
    return {
        "schema_version": "output_v1",
        "experiment_id": experiment_id,
        "status": "fail" if failed else "incomplete",
        "tests": [],  # a smoke run itself certifies no TEST ID
        "failing_run_keys": [
            f"{f.logging_scenario}:{f.n_train}:{f.replication_id}" for f in failures
        ],
        "warnings": ["smoke run: validation not certified; see failures.json"] if failed
        else ["smoke run: validation not certified"],
        "resolutions": [],
        "optional_features": {"level2": "not_run", "level3": "not_run"},
    }


def log_failure(failure: ReplicationFailure) -> None:
    """Log one failure with the actual experiment, scenario, n and b (TEST-022)."""
    LOGGER.error(
        "replication failed: experiment_id=%s scenario=%s n=%d b=%d error_type=%s message=%s",
        failure.experiment_id, failure.logging_scenario, failure.n_train,
        failure.replication_id, failure.error_type, failure.message,
    )


def run_smoke(
    config: ExperimentConfig,
    output_dir: Path,
    *,
    git_state: dict[str, Any] | None = None,
    environment: dict[str, Any] | None = None,
    created_utc: str | None = None,
    max_replications: int | None = None,
) -> tuple[str, dict[str, Any]]:
    """Run and save one smoke experiment; return ``(run_status, manifest)``.

    ``max_replications=None`` runs every configured replication. A smaller positive
    value runs only that many leading replications of the canonical plan and records
    it as the planned count (configured counts stay recorded separately).
    """
    if not config.is_smoke:
        raise ConfigError("run_smoke requires a configuration loaded in smoke mode")
    plan = list(config.iter_replications())
    if max_replications is not None and (
        type(max_replications) is not int or max_replications < 1
    ):
        raise ConfigError(f"max_replications must be a positive integer, got {max_replications!r}")
    reduced = max_replications is not None and max_replications < len(plan)
    if reduced:
        plan = plan[:max_replications]
    root = Path(output_dir)
    experiment_id = root.name
    if not EXPERIMENT_ID_PATTERN.fullmatch(experiment_id):
        raise SchemaError(
            f"experiment_id (last output-dir component) must match "
            f"{EXPERIMENT_ID_PATTERN.pattern}, got {experiment_id!r}"
        )
    if os.path.lexists(root):
        raise OutputCollisionError(
            f"{root} already exists; finalized runs are never overwritten", experiment_id=experiment_id
        )

    estimates, fits = [], []
    failures: list[ReplicationFailure] = []
    for scenario, n, b in plan:
        try:
            result = run_replication(config, scenario, n, b, experiment_id=experiment_id)
        except Exception as error:  # noqa: BLE001 - recorded, logged, and the run stops (fail closed)
            failure = record_failure(
                error, config, experiment_id=experiment_id, scenario=scenario, n=n, replication_id=b
            )
            log_failure(failure)
            failures.append(failure)
            break
        estimates.extend(result.estimates)
        fits.extend(result.fit_diagnostics)

    status = "failed" if failures else "smoke_only"
    run = RunOutput(
        config=config, experiment_id=experiment_id, run_status=status,
        estimates=tuple(estimates), fit_diagnostics=tuple(fits),
        validation=_validation(experiment_id, failures), note=SMOKE_NOTE,
        failures=tuple(failures),
        planned_replications=len(plan) if reduced else None,
    )
    manifest = write_run_outputs(
        run, root, git_state=git_state, environment=environment, created_utc=created_utc
    )
    return status, manifest


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m adaptivehealth.run",
        description="Run and save one smoke_only AdaptiveHealth experiment (design_v1).",
        allow_abbrev=False,
    )
    parser.add_argument("--config", required=True, help="path to the design_v1 JSON configuration")
    parser.add_argument("--output-dir", required=True, help="new run directory; its name is the experiment ID")
    parser.add_argument("--seed", required=True, type=int, help="non-negative base seed")
    parser.add_argument("--smoke", action="store_true", help="required: smoke_only run (final runs are not part of T17)")
    return parser


def _storage_bytes(root: Path) -> int:
    return sum(p.stat().st_size for p in root.rglob("*") if p.is_file())


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    if not args.smoke:
        parser.error("--smoke is required; final (B=1000) runs are not implemented in T17")
    logging.basicConfig(stream=sys.stderr, level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

    started = time.perf_counter()
    root = Path(args.output_dir)
    try:
        config = load_config(Path(args.config), mode="smoke")
        config = dataclasses.replace(config, base_seed=args.seed)  # re-validated on construction
        status, manifest = run_smoke(config, root, max_replications=SAVED_SMOKE_REPLICATIONS)
    except (ConfigError, SchemaError, OutputCollisionError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    except (OSError, ValueError, RuntimeError, ArithmeticError) as error:
        print(f"error: run could not be written: {type(error).__name__}: {error}", file=sys.stderr)
        return 3

    print(json.dumps({
        "experiment_id": manifest["experiment_id"],
        "run_status": status,
        "output_dir": str(root),
        "counts": manifest["counts"],
        "runtime_seconds": round(time.perf_counter() - started, 3),
        "storage_bytes": _storage_bytes(root),
    }, sort_keys=True))
    return 0 if status == "smoke_only" else 1


if __name__ == "__main__":
    sys.exit(main())
