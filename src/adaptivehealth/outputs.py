"""Primary output schemas and collision-safe persistence (T16; SPEC §§16, 17, 21).

Strictly versioned (``output_v1``) CSV/JSON contracts for ``truths.csv``,
``estimates.csv``, ``summaries.csv``, ``diagnostics/fit_diagnostics.csv``,
``diagnostics/validation.json``, ``config_resolved.json`` and ``run_manifest.json``.

* Tables are serialised canonically: exact column order, rows in documented enum order
  (not alphabetical), ``repr`` floats (shortest string that round-trips float64
  exactly), ``\\n`` line ends. A decoder rejects NULLs, NaN/inf, wrong types, enums,
  duplicate keys, unsorted rows and non-canonical text.
* :func:`write_run_outputs` is the only committer. It stages every file in a private
  sibling directory, re-reads and fully verifies the staged bytes, then renames the
  directory into place. An existing run directory is never overwritten or merged.
* A ``complete_*`` or ``smoke_only`` claim requires the complete planned row set;
  only ``failed`` may hold a partial set. Nothing is repaired, dropped or redrawn.

Not covered here (later tasks): computing summaries (T19), Level 2/3 diagnostic tables,
figures, and checking that ``validation.json`` lists every mandatory TEST ID (T22/T23).
"""

from __future__ import annotations

import csv
import dataclasses
import hashlib
import io
import json
import math
import os
import platform
import re
import shutil
import subprocess
import tempfile
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path
from typing import Any

import numpy as np

from adaptivehealth.config import (
    _NON_SCIENTIFIC_KEYS,
    BIT_GENERATOR,
    DGP_NAMESPACE,
    ESTIMATOR_IDS,
    POLICY_IDS,
    RNG_MAPPING_VERSION,
    ROLE_CODES,
    SCENARIO_CODES,
    STAGE_CODES,
    ExperimentConfig,
    _sha256,
)
from adaptivehealth.estimators import MODEL_TYPES
from adaptivehealth.experiment import (
    ROWS_PER_REPLICATION,
    EstimateRecord,
    FitDiagnosticRecord,
    ReplicationFailure,
)
from adaptivehealth.policies import POLICY_VERSION
from adaptivehealth.simulation import (
    DESIGN_VERSION,
    ExperimentIncompleteError,
    OutputCollisionError,
    ProvenanceError,
    SchemaError,
    TruthRecord,
    analytic_policy_value,
    truth_table,
    validate_truth_table,
)

OUTPUT_SCHEMA_VERSION = "output_v1"
RUN_STATUSES = ("complete_core", "complete_core_plus_extensions", "failed", "smoke_only")
VALIDATION_STATUSES = ("pass", "fail", "incomplete")
MANIFEST_NAME = "run_manifest.json"
CONFIG_NAME = "config_resolved.json"
VALIDATION_NAME = "diagnostics/validation.json"
FAILURES_NAME = "diagnostics/failures.json"  # only in a ``failed`` run (TEST-022)
EXPERIMENT_ID_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")

# Documented enum order; this (not alphabetical order) defines the row sort.
ENUMS: dict[str, tuple[str, ...]] = {
    "logging_scenario": ("balanced", "unequal"),
    "policy": tuple(POLICY_IDS),
    "estimator": tuple(ESTIMATOR_IDS),
    "model_type": tuple(MODEL_TYPES),
}


@dataclass(frozen=True)
class TableSchema:
    name: str
    filename: str
    columns: tuple[tuple[str, str], ...]  # (column, "str"|"int"|"float"|"bool")
    key: tuple[str, ...]  # unique primary key; also the canonical sort order

    @property
    def column_names(self) -> tuple[str, ...]:
        return tuple(c for c, _ in self.columns)


_RUN_KEY = ("experiment_id", "design_version", "logging_scenario", "n_train", "n_eval")
SCHEMAS: dict[str, TableSchema] = {
    "truths": TableSchema(
        "truths", "truths.csv",
        (("design_version", "str"), ("policy", "str"), ("policy_version", "str"),
         ("true_value", "float"), ("truth_method", "str"), ("reference_mcse", "float")),
        ("design_version", "policy"),
    ),
    "estimates": TableSchema(
        "estimates", "estimates.csv",
        (("experiment_id", "str"), ("design_version", "str"), ("logging_scenario", "str"),
         ("n_train", "int"), ("n_eval", "int"), ("replication_id", "int"),
         ("evaluation_split_id", "str"), ("policy", "str"), ("policy_version", "str"),
         ("estimator", "str"), ("estimate", "float"), ("true_value", "float"),
         ("error", "float"), ("squared_error", "float")),
        (*_RUN_KEY, "replication_id", "policy", "estimator"),
    ),
    "summaries": TableSchema(
        "summaries", "summaries.csv",
        (("experiment_id", "str"), ("design_version", "str"), ("logging_scenario", "str"),
         ("n_train", "int"), ("n_eval", "int"), ("policy", "str"), ("policy_version", "str"),
         ("estimator", "str"), ("true_value", "float"), ("replications", "int"),
         ("bias", "float"), ("empirical_variance", "float"), ("empirical_sd", "float"),
         ("rmse", "float"), ("mcse_bias", "float")),
        (*_RUN_KEY, "policy", "estimator"),
    ),
    "fit_diagnostics": TableSchema(
        "fit_diagnostics", "diagnostics/fit_diagnostics.csv",
        (("experiment_id", "str"), ("design_version", "str"), ("logging_scenario", "str"),
         ("n_train", "int"), ("n_eval", "int"), ("replication_id", "int"),
         ("model_type", "str"), ("model_version", "str"), ("fit_split_id", "str"),
         ("evaluation_split_id", "str"), ("rank", "int"), ("condition_number", "float"),
         ("conditioning_warning", "bool"), ("outside_reward_range_prediction_count", "int")),
        (*_RUN_KEY, "replication_id", "model_type"),
    ),
}


# --- table encoding / decoding -------------------------------------------------------


def _schema(name: str) -> TableSchema:
    if name not in SCHEMAS:
        raise SchemaError(f"unknown table {name!r}; known: {list(SCHEMAS)}")
    return SCHEMAS[name]


def _coerce_row(row: dict[str, Any]) -> dict[str, Any]:
    """Convert NumPy scalars to Python scalars; nothing else is converted."""
    return {k: (v.item() if isinstance(v, np.generic) else v) for k, v in row.items()}


def _check_cell(schema: TableSchema, column: str, kind: str, value: Any) -> None:
    ok = {
        "str": lambda v: type(v) is str and v != "",
        "int": lambda v: type(v) is int,
        "bool": lambda v: type(v) is bool,
        "float": lambda v: type(v) is float and math.isfinite(v),
    }[kind](value)
    if not ok:
        raise SchemaError(f"{schema.name}.{column}: invalid or non-finite {kind} value {value!r}")
    if column in ENUMS and value not in ENUMS[column]:
        raise SchemaError(f"{schema.name}.{column}: {value!r} not in {list(ENUMS[column])}")


def _sort_key(schema: TableSchema, row: dict[str, Any]) -> tuple[Any, ...]:
    return tuple(
        ENUMS[f].index(row[f]) if f in ENUMS else row[f] for f in schema.key
    )


def normalize_rows(name: str, rows: Any, *, require_sorted: bool = False) -> list[dict[str, Any]]:
    """Validate cells, enums and key uniqueness; return rows in canonical order.

    With ``require_sorted`` the input order itself must already be canonical.
    """
    schema = _schema(name)
    if not isinstance(rows, (list, tuple)):
        raise SchemaError(f"{name}: rows must be a list")
    clean = []
    for row in rows:
        if not isinstance(row, dict):
            raise SchemaError(f"{name}: each row must be a dict")
        row = _coerce_row(row)
        if set(row) != set(schema.column_names):
            raise SchemaError(
                f"{name}: missing columns {sorted(set(schema.column_names) - set(row))}, "
                f"extra columns {sorted(set(row) - set(schema.column_names))}"
            )
        for column, kind in schema.columns:
            _check_cell(schema, column, kind, row[column])
        clean.append({c: row[c] for c in schema.column_names})
    keys = [tuple(r[f] for f in schema.key) for r in clean]
    if len(set(keys)) != len(keys):
        duplicate = next(k for k, c in Counter(keys).items() if c > 1)
        raise SchemaError(f"{name}: duplicate primary key {duplicate}")
    ordered = sorted(clean, key=lambda r: _sort_key(schema, r))
    if require_sorted and ordered != clean:
        raise SchemaError(f"{name}: rows are not in canonical enum-ordered key order")
    return ordered


def _encode_cell(kind: str, value: Any) -> str:
    if kind == "float":
        return repr(value)  # shortest string that round-trips float64 exactly
    if kind == "bool":
        return "true" if value else "false"
    return str(value)


def encode_csv(name: str, rows: Any) -> bytes:
    """Canonical UTF-8 CSV bytes of a validated table."""
    schema = _schema(name)
    ordered = normalize_rows(name, rows)
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(schema.column_names)
    for row in ordered:
        writer.writerow([_encode_cell(kind, row[c]) for c, kind in schema.columns])
    return buffer.getvalue().encode("utf-8")


_INT_RE = re.compile(r"-?[0-9]+")
_FLOAT_RE = re.compile(r"[-+]?([0-9]+\.?[0-9]*|\.[0-9]+)([eE][-+]?[0-9]+)?|[-+]?(inf|nan)")


def _decode_cell(schema: TableSchema, column: str, kind: str, text: str) -> Any:
    if text == "":
        raise SchemaError(f"{schema.name}.{column}: empty (NULL) value")
    if kind == "int" and _INT_RE.fullmatch(text):
        return int(text)
    if kind == "float" and _FLOAT_RE.fullmatch(text):
        return float(text)
    if kind == "bool" and text in ("true", "false"):
        return text == "true"
    if kind == "str":
        return text
    raise SchemaError(f"{schema.name}.{column}: cannot parse {text!r} as {kind}")


def decode_csv(name: str, data: bytes) -> list[dict[str, Any]]:
    """Parse and strictly validate canonical CSV bytes; return rows in file order."""
    schema = _schema(name)
    try:
        text = data.decode("utf-8")
        records = list(csv.reader(io.StringIO(text, newline=""), strict=True))
    except (UnicodeDecodeError, csv.Error) as error:
        raise SchemaError(f"{name}: unreadable CSV: {error}") from error
    if not records or tuple(records[0]) != schema.column_names:
        raise SchemaError(
            f"{name}: header must be exactly {list(schema.column_names)}, "
            f"got {records[0] if records else 'an empty file'}"
        )
    rows = []
    for line, record in enumerate(records[1:], start=2):
        if len(record) != len(schema.columns):
            raise SchemaError(f"{name}: line {line} has {len(record)} fields")
        rows.append({
            c: _decode_cell(schema, c, kind, text) for (c, kind), text in zip(schema.columns, record)
        })
    rows = normalize_rows(name, rows, require_sorted=True)
    if encode_csv(name, rows) != data:
        raise SchemaError(f"{name}: text is not in canonical serialization")
    return rows


# --- JSON helpers --------------------------------------------------------------------


def canonical_json(obj: Any) -> bytes:
    """Deterministic JSON bytes: sorted keys, finite numbers only, ``repr`` floats."""
    try:
        text = json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False)
    except (TypeError, ValueError) as error:
        raise SchemaError(f"JSON serialization failed: {error}") from error
    return (text + "\n").encode("utf-8")


def _no_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise SchemaError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def _reject_constant(name: str) -> Any:
    raise SchemaError(f"non-finite JSON constant {name!r}")


def load_json(data: bytes, what: str) -> Any:
    try:
        return json.loads(
            data.decode("utf-8"), object_pairs_hook=_no_duplicates, parse_constant=_reject_constant
        )
    except (UnicodeDecodeError, ValueError) as error:
        if isinstance(error, SchemaError):
            raise
        raise SchemaError(f"{what}: unreadable JSON: {error}") from error


# --- validation.json -----------------------------------------------------------------

_TEST_REQUIRED = {"test_id", "kind", "status"}
_TEST_OPTIONAL = {"seed", "detail", "resolution"}

# Core simulation checks precede complete_core. Figures, documentation and the
# student-owned submission checks follow the core and must be accounted for, but
# may honestly remain deferred at that earlier milestone (SPEC §§19–21).
_CORE_TEST_IDS = frozenset(f"TEST-{i:03d}" for i in (*range(1, 34), 35, 36, 45, 46, 47, 48))
_POST_CORE_TEST_IDS = frozenset({"TEST-034", "TEST-037", "TEST-038", "TEST-039", "TEST-049"})


def check_validation(validation: Any, experiment_id: str, run_status: str) -> None:
    """Schema and consistency check of ``diagnostics/validation.json`` (SPEC §16.7).

    Complete runs require every mandatory ID to be accounted for; core scientific
    checks must pass or have a documented stochastic review resolution. Post-core
    figure, documentation and student-owned deliverable checks may be deferred.
    This validates the recorded evidence structure, not the truth of its claims.
    """
    keys = {"schema_version", "experiment_id", "status", "tests", "failing_run_keys",
            "warnings", "resolutions", "optional_features"}
    if not isinstance(validation, dict) or set(validation) != keys:
        raise SchemaError(f"validation.json: keys must be exactly {sorted(keys)}")
    if validation["schema_version"] != OUTPUT_SCHEMA_VERSION:
        raise SchemaError(f"validation.json: schema_version must be {OUTPUT_SCHEMA_VERSION!r}")
    if validation["experiment_id"] != experiment_id:
        raise ProvenanceError("validation.json: experiment_id does not match the run")
    status = validation["status"]
    if status not in VALIDATION_STATUSES:
        raise SchemaError(f"validation.json: status must be one of {list(VALIDATION_STATUSES)}")
    if not isinstance(validation["tests"], list):
        raise SchemaError("validation.json: tests must be a list")
    for test in validation["tests"]:
        if not isinstance(test, dict) or not _TEST_REQUIRED <= set(test) <= _TEST_REQUIRED | _TEST_OPTIONAL:
            raise SchemaError(f"validation.json: malformed test entry {test!r}")
        if (
            type(test["test_id"]) is not str or not re.fullmatch(r"TEST-[0-9]{3}", test["test_id"])
            or test["kind"] not in ("exact", "stochastic")
            or test["status"] not in ("pass", "fail", "review", "deferred")
            or type(test.get("seed")) not in (int, type(None))
            or type(test.get("detail", "")) is not str
            or type(test.get("resolution", "")) is not str
        ):
            raise SchemaError(f"validation.json: invalid test entry {test!r}")
    for key in ("failing_run_keys", "warnings", "resolutions"):
        if not isinstance(validation[key], list):
            raise SchemaError(f"validation.json: {key} must be a list")
    features = validation["optional_features"]
    if not isinstance(features, dict) or not all(
        type(k) is str and type(v) is str for k, v in features.items()
    ):
        raise SchemaError("validation.json: optional_features must map strings to strings")
    if run_status == "failed" and status == "pass":
        raise SchemaError("validation.json: a failed run cannot have validation status 'pass'")
    if status == "pass":
        tests = validation["tests"]
        if (
            not tests
            or validation["failing_run_keys"]
            or any(t["status"] == "fail" or (t["status"] == "deferred"
                   and (not run_status.startswith("complete") or t["test_id"] not in _POST_CORE_TEST_IDS))
                   for t in tests)
            or any(t["status"] == "review" and (t["kind"] != "stochastic" or not t.get("resolution")) for t in tests)
        ):
            raise ExperimentIncompleteError(
                "validation.json: 'pass' needs recorded tests, no failure or deferral, "
                "and a resolution for each review", experiment_id=experiment_id,
            )
    if run_status.startswith("complete") and status != "pass":
        raise ExperimentIncompleteError(
            f"validation status {status!r} cannot support {run_status!r}",
            experiment_id=experiment_id,
        )
    if run_status.startswith("complete"):
        recorded = {t["test_id"] for t in validation["tests"]}
        missing = (_CORE_TEST_IDS | _POST_CORE_TEST_IDS) - recorded
        if missing:
            raise ExperimentIncompleteError(
                f"validation.json: mandatory test IDs missing: {sorted(missing)}",
                experiment_id=experiment_id,
            )
        for test in validation["tests"]:
            if test["test_id"] in _CORE_TEST_IDS and test["status"] not in ("pass", "review"):
                raise ExperimentIncompleteError(
                    f"validation.json: core check {test['test_id']} is not resolved",
                    experiment_id=experiment_id,
                )


# --- run contents and cross-table checks ---------------------------------------------


@dataclass(frozen=True)
class RunOutput:
    """Everything one run persists. ``summaries`` are rows of the §16.6 schema."""

    config: ExperimentConfig
    experiment_id: str
    run_status: str
    estimates: tuple[EstimateRecord, ...]
    fit_diagnostics: tuple[FitDiagnosticRecord, ...]
    validation: dict[str, Any]
    truths: tuple[TruthRecord, ...] | None = None  # default: the analytic truth table
    summaries: tuple[dict[str, Any], ...] | None = None
    note: str = ""
    failures: tuple[ReplicationFailure, ...] = ()  # typed failure log; ``failed`` runs only
    # Smoke only: number of replications actually planned (a prefix of the configured
    # canonical order). ``None`` means the full configured plan.
    planned_replications: int | None = None


# --- typed failure artifact (TEST-022) -------------------------------------------------

_FAILURES_KEYS = {"schema_version", "experiment_id", "failures"}
_FAILURE_KEYS = {
    "experiment_id", "design_version", "logging_scenario", "n_train", "n_eval",
    "replication_id", "error_type", "project_error", "message", "error_context",
}


def _failure_sort_key(row: dict[str, Any]) -> tuple[int, int, int]:
    return (ENUMS["logging_scenario"].index(row["logging_scenario"]), row["n_train"], row["replication_id"])


def build_failures_doc(experiment_id: str, failures: Any) -> dict[str, Any]:
    """JSON document for ``diagnostics/failures.json``, in canonical (scenario, n, b) order."""
    if not isinstance(failures, (tuple, list)) or not all(type(f) is ReplicationFailure for f in failures):
        raise SchemaError("failures: must be a sequence of ReplicationFailure", experiment_id=experiment_id)
    rows = [dataclasses.asdict(f) for f in failures]
    if any(r["logging_scenario"] not in ENUMS["logging_scenario"] for r in rows):
        raise SchemaError("failures: unknown logging_scenario", experiment_id=experiment_id)
    rows.sort(key=_failure_sort_key)
    return {"schema_version": OUTPUT_SCHEMA_VERSION, "experiment_id": experiment_id, "failures": rows}


def check_failures(
    doc: Any, cfg: dict[str, Any], experiment_id: str, status: str,
    estimates: list[dict[str, Any]], validation: dict[str, Any],
) -> None:
    """Validate the failure log against the run (``None`` means no failure file).

    A failure log is only allowed in a ``failed`` run; it must name planned, unique
    replications, appear in canonical order, agree with ``validation.failing_run_keys``
    and never coexist with persisted estimates for the same replication.
    """
    if doc is None:
        # TEST-036: failing replications named in validation.json need their typed
        # failure record; the failure log can never be silently omitted.
        if validation["failing_run_keys"]:
            raise ProvenanceError(
                f"validation.json names failing replications but {FAILURES_NAME} is absent",
                experiment_id=experiment_id,
            )
        return
    if status != "failed":
        raise ExperimentIncompleteError(
            f"{FAILURES_NAME} is only permitted for a failed run, not {status!r}", experiment_id=experiment_id
        )
    if not isinstance(doc, dict) or set(doc) != _FAILURES_KEYS:
        raise SchemaError(f"{FAILURES_NAME}: keys must be exactly {sorted(_FAILURES_KEYS)}")
    if doc["schema_version"] != OUTPUT_SCHEMA_VERSION:
        raise SchemaError(f"{FAILURES_NAME}: schema_version must be {OUTPUT_SCHEMA_VERSION!r}")
    if doc["experiment_id"] != experiment_id:
        raise ProvenanceError(f"{FAILURES_NAME}: experiment_id does not match the run")
    rows = doc["failures"]
    if not isinstance(rows, list) or not rows:
        raise SchemaError(f"{FAILURES_NAME}: failures must be a nonempty list")
    scenarios, sizes, last = _plan(cfg)
    for r in rows:
        if not isinstance(r, dict) or set(r) != _FAILURE_KEYS:
            raise SchemaError(f"{FAILURES_NAME}: malformed failure record {r!r}")
        if (
            any(type(r[k]) is not str or not r[k] for k in
                ("experiment_id", "design_version", "logging_scenario", "error_type", "message"))
            or any(type(r[k]) is not int for k in ("n_train", "n_eval", "replication_id"))
            or type(r["project_error"]) is not bool
            or not isinstance(r["error_context"], dict)
            or not all(type(k) is str and (v is None or type(v) in (str, int))
                       for k, v in r["error_context"].items())
        ):
            raise SchemaError(f"{FAILURES_NAME}: invalid field types in {r!r}")
        if r["experiment_id"] != experiment_id:
            raise ProvenanceError(f"{FAILURES_NAME}: mixed experiment IDs ({r['experiment_id']!r})")
        if r["design_version"] != cfg["design_version"]:
            raise SchemaError(f"{FAILURES_NAME}: design_version {r['design_version']!r}")
        if (
            r["logging_scenario"] not in scenarios or r["n_train"] not in sizes
            or r["n_eval"] != r["n_train"] or not 1 <= r["replication_id"] <= last
        ):
            raise SchemaError(f"{FAILURES_NAME}: replication outside the planned design: {r}")
    keys = [(r["logging_scenario"], r["n_train"], r["replication_id"]) for r in rows]
    if len(set(keys)) != len(keys):
        raise SchemaError(f"{FAILURES_NAME}: duplicate failed replication")
    if rows != sorted(rows, key=_failure_sort_key):
        raise SchemaError(f"{FAILURES_NAME}: failures are not in canonical order")
    persisted = {(r["logging_scenario"], r["n_train"], r["replication_id"]) for r in estimates}
    if persisted & set(keys):
        raise ProvenanceError(
            f"{FAILURES_NAME}: a failed replication also has persisted estimates", experiment_id=experiment_id
        )
    if validation["status"] != "fail" or validation["failing_run_keys"] != [f"{s}:{n}:{b}" for s, n, b in keys]:
        raise ProvenanceError(
            "validation.json must be status 'fail' with failing_run_keys equal to the failure log",
            experiment_id=experiment_id,
        )


def _split(design: str, scenario: str, n: int, b: int, role: str) -> str:
    return f"{design}:{scenario}:n{n:04d}:b{b:04d}:{role}"  # mirrors config.split_id


def _plan(cfg: dict[str, Any]) -> tuple[tuple[str, ...], tuple[int, ...], int]:
    scenarios = ("balanced", "unequal") if cfg["level3_enabled"] else ("balanced",)
    return scenarios, tuple(cfg["sample_sizes"]), cfg["replications_per_condition"]


def _allowed_statuses(cfg: dict[str, Any]) -> tuple[str, ...]:
    if cfg["mode"] == "smoke":
        return ("smoke_only", "failed")
    if cfg["level2_enabled"] or cfg["level3_enabled"]:
        return ("complete_core", "complete_core_plus_extensions", "failed")
    return ("complete_core", "failed")


def _check_common(cfg: dict[str, Any], plan: tuple, rows: list[dict], name: str, experiment_id: str) -> None:
    scenarios, sizes, last = plan
    for r in rows:
        if r["experiment_id"] != experiment_id:
            raise ProvenanceError(f"{name}: mixed experiment IDs ({r['experiment_id']!r} in run {experiment_id!r})")
        if r["design_version"] != cfg["design_version"]:
            raise SchemaError(f"{name}: design_version {r['design_version']!r} is not {cfg['design_version']!r}")
        if r["logging_scenario"] not in scenarios or r["n_train"] not in sizes or r["n_eval"] != r["n_train"]:
            raise SchemaError(f"{name}: condition outside the planned design: {r}")
        if "replication_id" in r and not 1 <= r["replication_id"] <= last:
            raise SchemaError(f"{name}: replication_id outside 1..{last}: {r['replication_id']}")


def _check_tables(
    cfg: dict[str, Any], experiment_id: str, status: str, truths: list[dict],
    estimates: list[dict], fits: list[dict], summaries: list[dict] | None,
    planned: int | None = None,
) -> None:
    plan = _plan(cfg)
    scenarios, sizes, last = plan
    configured = len(scenarios) * len(sizes) * last
    if planned is not None:
        if type(planned) is not int or not 1 <= planned <= configured:
            raise SchemaError(f"planned replications must be an integer in 1..{configured}, got {planned!r}")
        if cfg["mode"] != "smoke" or status not in ("smoke_only", "failed"):
            raise ExperimentIncompleteError(
                "a reduced replication plan is only permitted for smoke_only or failed smoke runs",
                experiment_id=experiment_id,
            )
        if summaries is not None and planned < configured:
            raise SchemaError("summaries: not permitted for a reduced smoke plan")
    # truths: exactly the analytic table (never a sample-based value)
    records = tuple(TruthRecord(**r) for r in truths)
    expected_truth = validate_truth_table(records)
    if any(r["true_value"] != analytic_policy_value(r["policy"]) for r in truths):
        raise SchemaError("truths: true_value differs from the exact analytic lookup")
    if any(r["design_version"] != cfg["design_version"] for r in truths):
        raise SchemaError("truths: design_version mismatch")

    _check_common(cfg, plan, estimates, "estimates", experiment_id)
    for r in estimates:
        s, n, b = r["logging_scenario"], r["n_train"], r["replication_id"]
        if r["evaluation_split_id"] != _split(cfg["design_version"], s, n, b, "eval"):
            raise ProvenanceError(f"estimates: evaluation_split_id lineage mismatch: {r}")
        if r["policy_version"] != cfg["policy_version"]:
            raise SchemaError(f"estimates: policy_version {r['policy_version']!r}")
        if r["true_value"] != expected_truth[r["policy"]]:
            raise SchemaError(f"estimates: true_value is not the fixed truth for {r['policy']!r}")
        if r["error"] != r["estimate"] - r["true_value"] or r["squared_error"] != r["error"] ** 2:
            raise SchemaError(f"estimates: error fields are inconsistent: {r}")

    _check_common(cfg, plan, fits, "fit_diagnostics", experiment_id)
    features = {"full": len(cfg["ols"]["full_features"]), "reduced": len(cfg["ols"]["reduced_features"])}
    for r in fits:
        s, n, b = r["logging_scenario"], r["n_train"], r["replication_id"]
        if (
            r["fit_split_id"] != _split(cfg["design_version"], s, n, b, "train")
            or r["evaluation_split_id"] != _split(cfg["design_version"], s, n, b, "eval")
            or r["fit_split_id"] == r["evaluation_split_id"]
        ):
            raise ProvenanceError(f"fit_diagnostics: split lineage mismatch: {r}")
        if r["model_version"] != cfg["ols"]["model_version"]:
            raise SchemaError(f"fit_diagnostics: model_version {r['model_version']!r}")
        if r["rank"] != features.get(r["model_type"]) or r["condition_number"] < 1.0:
            raise SchemaError(f"fit_diagnostics: rank/condition number invalid: {r}")
        # predictions are counted across both action columns (2 per evaluation row)
        if not 0 <= r["outside_reward_range_prediction_count"] <= 2 * n:
            raise SchemaError(f"fit_diagnostics: out-of-range count invalid: {r}")

    if summaries is not None:
        _check_common(cfg, plan, summaries, "summaries", experiment_id)
        for r in summaries:
            if (
                r["policy_version"] != cfg["policy_version"]
                or r["true_value"] != expected_truth[r["policy"]]
                or r["replications"] != last
                or min(r["empirical_variance"], r["empirical_sd"], r["rmse"], r["mcse_bias"]) < 0.0
            ):
                raise SchemaError(f"summaries: invalid row: {r}")

    if status == "failed":
        return  # a failed run may hold a partial set; it is never certified
    reps = {(s, n, b) for s in scenarios for n in sizes for b in range(1, last + 1)}
    if planned is not None:
        canonical = [(s, n, b) for s in scenarios for n in sizes for b in range(1, last + 1)]
        reps = set(canonical[:planned])
    est_counts = Counter((r["logging_scenario"], r["n_train"], r["replication_id"]) for r in estimates)
    fit_counts = Counter((r["logging_scenario"], r["n_train"], r["replication_id"]) for r in fits)
    if set(est_counts) != reps or any(c != ROWS_PER_REPLICATION for c in est_counts.values()):
        raise ExperimentIncompleteError(
            f"estimates incomplete for {status!r}: expected {len(reps)} replications x "
            f"{ROWS_PER_REPLICATION} rows, got {len(estimates)} rows", experiment_id=experiment_id,
        )
    if set(fit_counts) != reps or any(c != len(MODEL_TYPES) for c in fit_counts.values()):
        raise ExperimentIncompleteError(
            f"fit diagnostics incomplete for {status!r}: expected {len(reps) * len(MODEL_TYPES)} "
            f"rows, got {len(fits)}", experiment_id=experiment_id,
        )
    if summaries is None and status != "smoke_only":
        raise ExperimentIncompleteError(
            f"{status!r} requires summaries.csv", experiment_id=experiment_id
        )
    if summaries is not None and planned is None and len(summaries) != len(scenarios) * len(sizes) * len(POLICY_IDS) * len(ESTIMATOR_IDS):
        raise ExperimentIncompleteError(
            f"summaries: expected one row per condition cell, got {len(summaries)}",
            experiment_id=experiment_id,
        )


def _counts(
    cfg: dict[str, Any], truths: list, estimates: list, fits: list, summaries: list | None,
    planned: int | None = None,
) -> dict[str, int]:
    scenarios, sizes, last = _plan(cfg)
    expected = len(scenarios) * len(sizes) * last
    counts = {
        "truths": len(truths),
        "estimates": len(estimates),
        "fit_diagnostics": len(fits),
        "summaries": 0 if summaries is None else len(summaries),
        "replications_present": len({(r["logging_scenario"], r["n_train"], r["replication_id"]) for r in estimates}),
        "replications_expected": expected,
        "estimates_expected": expected * ROWS_PER_REPLICATION,
        "fit_diagnostics_expected": expected * len(MODEL_TYPES),
    }
    if planned is not None:  # configured (``*_expected``) and actually planned counts stay distinct
        counts["replications_planned"] = planned
        counts["estimates_planned"] = planned * ROWS_PER_REPLICATION
        counts["fit_diagnostics_planned"] = planned * len(MODEL_TYPES)
    return counts


# --- provenance collection -----------------------------------------------------------


def collect_git_state(repo_dir: Path | None = None) -> dict[str, Any]:
    """Revision and dirty flag, or explicitly ``"unavailable"``."""
    cwd = Path(repo_dir) if repo_dir is not None else Path(__file__).resolve().parent
    try:
        def git(*args: str) -> str:
            return subprocess.run(
                ["git", *args], cwd=cwd, capture_output=True, text=True, timeout=20, check=True
            ).stdout.strip()
        revision = git("rev-parse", "HEAD")
        if not re.fullmatch(r"[0-9a-f]{40}", revision):
            raise ValueError("unexpected revision text")
        return {"revision": revision, "dirty": bool(git("status", "--porcelain"))}
    except (OSError, ValueError, subprocess.SubprocessError):
        return {"revision": "unavailable", "dirty": "unavailable"}


def collect_environment() -> dict[str, Any]:
    packages = {}
    for package in ("numpy", "pandas", "matplotlib", "pytest"):
        try:
            packages[package] = metadata.version(package)
        except metadata.PackageNotFoundError:
            packages[package] = "not_installed"
    try:
        blas = np.show_config(mode="dicts")["Build Dependencies"]["blas"]
        blas = {"name": str(blas.get("name", "unavailable")), "version": str(blas.get("version", "unavailable"))}
    except Exception:  # noqa: BLE001 - BLAS metadata is best-effort and recorded as unavailable
        blas = "unavailable"
    return {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "packages": packages,
        "blas": blas,
    }


def _seed_lineage(cfg: dict[str, Any]) -> dict[str, Any]:
    return {
        "rng_mapping_version": cfg["rng_mapping_version"],
        "bit_generator": BIT_GENERATOR,
        "base_seed": cfg["base_seed"],
        "namespace": DGP_NAMESPACE,
        "spawn_key_layout": ["namespace", "scenario_code", "n", "b", "role_code", "stage_code"],
        "scenario_codes": dict(SCENARIO_CODES),
        "role_codes": dict(ROLE_CODES),
        "stage_codes": dict(STAGE_CODES),
    }


def _fingerprints(cfg: dict[str, Any]) -> tuple[str, str]:
    scientific = {k: v for k, v in cfg.items() if k not in _NON_SCIENTIFIC_KEYS}
    return _sha256(scientific), _sha256(cfg)


_MANIFEST_KEYS = {
    "schema_version", "experiment_id", "run_status", "design_version", "mode",
    "configured_levels", "counts", "config_sha256", "run_identity_sha256", "base_seed",
    "seed_lineage", "git", "environment", "created_utc", "validation_status", "files", "note",
}
_SHA_RE = re.compile(r"[0-9a-f]{64}")
_UTC_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")


def _check_manifest(manifest: Any, experiment_id: str) -> None:
    if not isinstance(manifest, dict) or set(manifest) != _MANIFEST_KEYS:
        got = sorted(manifest) if isinstance(manifest, dict) else type(manifest).__name__
        raise SchemaError(f"manifest: keys must be exactly {sorted(_MANIFEST_KEYS)}, got {got}")
    if any(v is None for v in manifest.values()):
        raise SchemaError("manifest: required fields must be non-null")
    if manifest["schema_version"] != OUTPUT_SCHEMA_VERSION:
        raise SchemaError(f"manifest: schema_version must be {OUTPUT_SCHEMA_VERSION!r}")
    if manifest["experiment_id"] != experiment_id:
        raise ProvenanceError(
            f"manifest experiment_id {manifest['experiment_id']!r} != run {experiment_id!r}"
        )
    if manifest["run_status"] not in RUN_STATUSES:
        raise SchemaError(f"manifest: run_status must be one of {list(RUN_STATUSES)}")
    if manifest["validation_status"] not in VALIDATION_STATUSES:
        raise SchemaError("manifest: invalid validation_status")
    for key in ("config_sha256", "run_identity_sha256"):
        if not (type(manifest[key]) is str and _SHA_RE.fullmatch(manifest[key])):
            raise SchemaError(f"manifest: {key} must be a SHA-256 hex digest")
    if not (type(manifest["created_utc"]) is str and _UTC_RE.fullmatch(manifest["created_utc"])):
        raise SchemaError("manifest: created_utc must be YYYY-MM-DDTHH:MM:SSZ")
    for key in ("counts", "seed_lineage", "git", "environment", "files"):
        if not isinstance(manifest[key], dict) or not manifest[key]:
            raise SchemaError(f"manifest: {key} must be a non-empty object")
    if not all(type(v) is int for v in manifest["counts"].values()):
        raise SchemaError("manifest: counts must be integers")
    if set(manifest["git"]) != {"revision", "dirty"}:
        raise SchemaError("manifest: git must record revision and dirty (or 'unavailable')")
    for rel, info in manifest["files"].items():
        if (
            type(rel) is not str or not isinstance(info, dict) or set(info) != {"sha256", "bytes"}
            or not (type(info["sha256"]) is str and _SHA_RE.fullmatch(info["sha256"]))
            or type(info["bytes"]) is not int
        ):
            raise SchemaError(f"manifest: invalid file record for {rel!r}")
    if type(manifest["note"]) is not str or not isinstance(manifest["configured_levels"], list):
        raise SchemaError("manifest: invalid note or configured_levels")


# --- reading and verifying a run directory -------------------------------------------


def read_run_outputs(output_dir: Path, *, expected_experiment_id: str | None = None) -> dict[str, Any]:
    """Load a run directory and verify hashes, schemas, lineage and status honesty.

    Raises a typed error on any hash mismatch, stray or missing file, schema or key
    defect, mixed experiment ID or status the stored rows cannot support.
    """
    root = Path(output_dir)
    experiment_id = expected_experiment_id or root.name
    if not root.is_dir() or not (root / MANIFEST_NAME).is_file():
        raise SchemaError(f"{root}: not a run directory (no {MANIFEST_NAME})")
    manifest = load_json((root / MANIFEST_NAME).read_bytes(), MANIFEST_NAME)
    _check_manifest(manifest, experiment_id)

    on_disk = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    listed = set(manifest["files"])
    if on_disk != listed | {MANIFEST_NAME} or MANIFEST_NAME in listed:
        raise ProvenanceError(
            f"run files differ from manifest: unlisted {sorted(on_disk - listed - {MANIFEST_NAME})}, "
            f"missing {sorted(listed - on_disk)}", experiment_id=experiment_id,
        )
    data: dict[str, bytes] = {}
    for rel, info in manifest["files"].items():
        data[rel] = (root / rel).read_bytes()
        if hashlib.sha256(data[rel]).hexdigest() != info["sha256"] or len(data[rel]) != info["bytes"]:
            raise ProvenanceError(f"{rel}: SHA-256/size does not match the manifest", experiment_id=experiment_id)
    required = {CONFIG_NAME, VALIDATION_NAME, SCHEMAS["truths"].filename,
                SCHEMAS["estimates"].filename, SCHEMAS["fit_diagnostics"].filename}
    if not required <= listed:
        raise SchemaError(f"manifest lacks required files {sorted(required - listed)}")

    cfg = load_json(data[CONFIG_NAME], CONFIG_NAME)
    if not isinstance(cfg, dict) or cfg.get("output_schema_version") != OUTPUT_SCHEMA_VERSION:
        raise SchemaError(f"{CONFIG_NAME}: output_schema_version must be {OUTPUT_SCHEMA_VERSION!r}")
    if cfg.get("design_version") != DESIGN_VERSION or manifest["design_version"] != DESIGN_VERSION:
        raise SchemaError(f"design_version must be {DESIGN_VERSION!r}")
    config_sha, identity_sha = _fingerprints(cfg)
    if (config_sha, identity_sha) != (manifest["config_sha256"], manifest["run_identity_sha256"]):
        raise ProvenanceError("config_resolved.json does not match manifest fingerprints", experiment_id=experiment_id)
    status = manifest["run_status"]
    if status not in _allowed_statuses(cfg) or manifest["mode"] != cfg["mode"]:
        raise ExperimentIncompleteError(f"status {status!r} is not permitted for a {cfg['mode']} configuration", experiment_id=experiment_id)

    tables = {}
    for name, schema in SCHEMAS.items():
        if schema.filename in data:
            tables[name] = decode_csv(name, data[schema.filename])
    summaries = tables.get("summaries")
    planned = manifest["counts"].get("replications_planned")
    _check_tables(cfg, experiment_id, status, tables["truths"], tables["estimates"], tables["fit_diagnostics"], summaries, planned)
    if manifest["counts"] != _counts(cfg, tables["truths"], tables["estimates"], tables["fit_diagnostics"], summaries, planned):
        raise ProvenanceError("manifest counts differ from stored tables", experiment_id=experiment_id)

    validation = load_json(data[VALIDATION_NAME], VALIDATION_NAME)
    check_validation(validation, experiment_id, status)
    if validation["status"] != manifest["validation_status"]:
        raise ProvenanceError("validation status differs from manifest", experiment_id=experiment_id)
    failures = load_json(data[FAILURES_NAME], FAILURES_NAME) if FAILURES_NAME in data else None
    check_failures(failures, cfg, experiment_id, status, tables["estimates"], validation)
    extra = {} if failures is None else {"failures": failures}
    return {"manifest": manifest, "config": cfg, "validation": validation, **tables, **extra}


# --- atomic writer -------------------------------------------------------------------


def _fsync_write(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())


def _rename_noreplace(src: Path, dst: Path) -> None:
    """Atomically rename ``src`` to ``dst``, failing if ``dst`` exists in any form.

    Plain ``os.rename`` silently replaces an empty directory on POSIX, so the Linux
    ``renameat2(RENAME_NOREPLACE)`` call is used. If it is unavailable or unsupported
    by the filesystem, this raises ``OSError`` (fail closed); there is no fallback.
    """
    import ctypes
    import errno
    import sys

    if not sys.platform.startswith("linux"):
        raise OSError(errno.ENOSYS, "atomic no-replace rename is only implemented for Linux")
    libc = ctypes.CDLL(None, use_errno=True)
    func = getattr(libc, "renameat2", None)
    if func is None:
        raise OSError(errno.ENOSYS, "renameat2 is unavailable; refusing non-atomic publication")
    at_fdcwd, rename_noreplace = -100, 1
    func.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    func.restype = ctypes.c_int
    ctypes.set_errno(0)
    if func(at_fdcwd, os.fsencode(src), at_fdcwd, os.fsencode(dst), rename_noreplace) != 0:
        code = ctypes.get_errno()
        raise OSError(code, os.strerror(code), str(dst))


def write_run_outputs(
    run: RunOutput,
    output_dir: Path,
    *,
    git_state: dict[str, Any] | None = None,
    environment: dict[str, Any] | None = None,
    created_utc: str | None = None,
) -> dict[str, Any]:
    """Validate, stage, re-verify and atomically commit one new run directory.

    ``output_dir`` is the run directory itself and its name must equal the experiment
    ID. It must not exist: finalized runs are never overwritten, merged or extended.
    Returns the manifest (also stored as ``run_manifest.json``). On any failure the
    staging directory is removed and ``output_dir`` is left untouched.
    """
    if not isinstance(run, RunOutput) or not isinstance(run.config, ExperimentConfig):
        raise SchemaError("run: must be a RunOutput with a validated ExperimentConfig")
    eid = run.experiment_id
    if type(eid) is not str or not EXPERIMENT_ID_PATTERN.fullmatch(eid):
        raise SchemaError(f"experiment_id: must match {EXPERIMENT_ID_PATTERN.pattern}, got {eid!r}")
    if run.run_status not in RUN_STATUSES:
        raise SchemaError(f"run_status: must be one of {list(RUN_STATUSES)}")
    run.config.require_run_status(run.run_status)
    if run.config.level2_enabled and run.run_status not in ("failed", "smoke_only"):
        raise ExperimentIncompleteError(
            "Level 2 diagnostic tables are not supported by T16 persistence", experiment_id=eid
        )
    root = Path(output_dir)
    if root.name != eid:
        raise ProvenanceError(f"output directory name {root.name!r} must equal experiment_id {eid!r}", experiment_id=eid)
    if os.path.lexists(root):
        raise OutputCollisionError(f"{root} already exists; finalized runs are never overwritten", experiment_id=eid)

    cfg = run.config.to_dict()
    truths = normalize_rows("truths", [dataclasses.asdict(r) for r in (run.truths or truth_table())])
    for name, records, cls in (("estimates", run.estimates, EstimateRecord),
                               ("fit_diagnostics", run.fit_diagnostics, FitDiagnosticRecord)):
        if not isinstance(records, (tuple, list)) or not all(type(r) is cls for r in records):
            raise SchemaError(f"{name}: must be a sequence of {cls.__name__}")
    estimates = normalize_rows("estimates", [dataclasses.asdict(r) for r in run.estimates])
    fits = normalize_rows("fit_diagnostics", [dataclasses.asdict(r) for r in run.fit_diagnostics])
    summaries = None if run.summaries is None else normalize_rows("summaries", list(run.summaries))
    _check_tables(cfg, eid, run.run_status, truths, estimates, fits, summaries, run.planned_replications)
    check_validation(run.validation, eid, run.run_status)
    failures_doc = build_failures_doc(eid, run.failures) if run.failures else None
    check_failures(failures_doc, cfg, eid, run.run_status, estimates, run.validation)

    payload = {
        CONFIG_NAME: canonical_json(cfg),
        VALIDATION_NAME: canonical_json(run.validation),
        SCHEMAS["truths"].filename: encode_csv("truths", truths),
        SCHEMAS["estimates"].filename: encode_csv("estimates", estimates),
        SCHEMAS["fit_diagnostics"].filename: encode_csv("fit_diagnostics", fits),
    }
    if summaries is not None:
        payload[SCHEMAS["summaries"].filename] = encode_csv("summaries", summaries)
    if failures_doc is not None:
        payload[FAILURES_NAME] = canonical_json(failures_doc)
    config_sha, identity_sha = _fingerprints(cfg)
    levels = ["level1"] + [f"level{i}" for i in (2, 3) if cfg[f"level{i}_enabled"]]
    manifest = {
        "schema_version": OUTPUT_SCHEMA_VERSION,
        "experiment_id": eid,
        "run_status": run.run_status,
        "design_version": cfg["design_version"],
        "mode": cfg["mode"],
        "configured_levels": levels,
        "counts": _counts(cfg, truths, estimates, fits, summaries, run.planned_replications),
        "config_sha256": config_sha,
        "run_identity_sha256": identity_sha,
        "base_seed": cfg["base_seed"],
        "seed_lineage": _seed_lineage(cfg),
        "git": git_state if git_state is not None else collect_git_state(),
        "environment": environment if environment is not None else collect_environment(),
        "created_utc": created_utc or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "validation_status": run.validation["status"],
        "files": {
            rel: {"sha256": hashlib.sha256(blob).hexdigest(), "bytes": len(blob)}
            for rel, blob in sorted(payload.items())
        },
        "note": run.note,
    }
    _check_manifest(manifest, eid)

    root.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=f".{eid}.partial-", dir=root.parent))
    try:
        for rel, blob in payload.items():
            _fsync_write(stage / rel, blob)
        _fsync_write(stage / MANIFEST_NAME, canonical_json(manifest))  # written last
        read_run_outputs(stage, expected_experiment_id=eid)  # verify the exact staged bytes
        os.chmod(stage, 0o755)
        try:
            # atomic commit that never replaces anything, including an empty directory
            _rename_noreplace(stage, root)
        except OSError as error:
            raise OutputCollisionError(f"cannot commit {root}: {error}", experiment_id=eid) from error
    except BaseException:
        shutil.rmtree(stage, ignore_errors=True)
        raise
    return manifest
