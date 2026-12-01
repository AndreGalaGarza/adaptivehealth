"""Frozen ``design_v1`` configuration: typed, strict and mode-aware (SPEC §§16.8, 18.1).

Every scientific value is locked. Only ``base_seed`` and the Level 2/3 scope switches
may differ between final configurations. Smoke mode may additionally use fewer
replications, is marked as such in its identity, and can never claim a complete run.

Also provides the ``streams_v1`` random-stream mapping (SPEC §18.2).
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterator
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Literal

import numpy as np

Mode = Literal["final", "smoke"]

MODES: tuple[str, ...] = ("final", "smoke")
POLICY_IDS: tuple[str, ...] = ("never", "always", "available")
ESTIMATOR_IDS: tuple[str, ...] = ("ipw", "dr_full", "dr_reduced")
SAMPLE_SIZES: tuple[int, ...] = (500, 1000, 2000)
FINAL_REPLICATIONS = 1000
# Engineering default used when smoke mode is given the canonical final count.
SMOKE_DEFAULT_REPLICATIONS = 1
DEFAULT_BASE_SEED = 8302026

# Keys that are validated by rule instead of being compared with a frozen value.
_VARIABLE_KEYS = (
    "replications_per_condition",
    "level2_enabled",
    "level3_enabled",
    "base_seed",
)
# Run-level choices that are not part of the scientific-design fingerprint.
_NON_SCIENTIFIC_KEYS = ("mode", "level2_enabled", "level3_enabled", "base_seed")


class ConfigError(ValueError):
    """Unknown, missing or modified configuration value, or invalid mode/scope."""


@dataclass(frozen=True)
class UniformSpec:
    distribution: str
    low: float
    high: float


@dataclass(frozen=True)
class BernoulliSpec:
    distribution: str
    p: float


@dataclass(frozen=True)
class ContextSpec:
    c1: UniformSpec
    c2: BernoulliSpec
    c3: BernoulliSpec
    independent: bool


@dataclass(frozen=True)
class MeanCoefficients:
    intercept: float
    C1: float
    C2: float
    C3: float
    A: float
    A_C2: float
    A_C3: float


@dataclass(frozen=True)
class RewardSpec:
    family: str
    scale: float
    kappa: float
    mean_coefficients: MeanCoefficients


@dataclass(frozen=True)
class BalancedLogging:
    e1: float


@dataclass(frozen=True)
class UnequalLogging:
    e1_c2_0: float
    e1_c2_1: float


@dataclass(frozen=True)
class LoggingRegistry:
    balanced: BalancedLogging
    unequal: UnequalLogging


@dataclass(frozen=True)
class OLSSpec:
    full_features: tuple[str, ...]
    reduced_features: tuple[str, ...]
    solver: str
    rcond: None
    model_version: str


@dataclass(frozen=True)
class Safeguards:
    clip_predictions: bool
    clip_estimates: bool
    normalize_ipw_weights: bool
    propensity_source: str
    drop_invalid_rows: bool
    redraw_or_reseed_on_failure: bool


def _frozen_design() -> dict[str, Any]:
    """Return a fresh copy of the locked values.

    Floats mark real-valued constants (an equal JSON integer is accepted); ints and
    bools must match in type as well as value.
    """
    return {
        "schema_version": "config_v1",
        "design_version": "design_v1",
        "question": "RQ2_only",
        "context": {
            "c1": {"distribution": "uniform", "low": 0.0, "high": 60.0},
            "c2": {"distribution": "bernoulli", "p": 0.5},
            "c3": {"distribution": "bernoulli", "p": 0.5},
            "independent": True,
        },
        "reward": {
            "family": "scaled_beta",
            "scale": 60.0,
            "kappa": 20.0,
            "mean_coefficients": {
                "intercept": 10.0,
                "C1": 0.1,
                "C2": 4.0,
                "C3": 2.0,
                "A": -2.0,
                "A_C2": 8.0,
                "A_C3": 2.0,
            },
        },
        "logging": {
            "balanced": {"e1": 0.5},
            "unequal": {"e1_c2_0": 0.2, "e1_c2_1": 0.8},
        },
        "policies": POLICY_IDS,
        "policy_version": "policy_v1",
        "estimators": ESTIMATOR_IDS,
        "ols": {
            "full_features": ("1", "C1", "C2", "C3", "A", "A_C2", "A_C3"),
            "reduced_features": ("1", "C1", "C2", "C3", "A"),
            "solver": "numpy.linalg.lstsq",
            "rcond": None,
            "model_version": "ols_v1",
        },
        "sample_sizes": SAMPLE_SIZES,
        "n_train_equals_n_eval": True,
        "level1_enabled": True,
        "bootstrap_draws": 1000,
        "rng_mapping_version": "streams_v1",
        "output_schema_version": "output_v1",
        "safeguards": {
            "clip_predictions": False,
            "clip_estimates": False,
            "normalize_ipw_weights": False,
            "propensity_source": "known_logged",
            "drop_invalid_rows": False,
            "redraw_or_reseed_on_failure": False,
        },
    }


def _check_keys(actual: Any, expected: set[str], where: str) -> None:
    if not isinstance(actual, dict):
        raise ConfigError(f"{where}: expected an object, got {type(actual).__name__}")
    unknown = sorted(set(actual) - expected)
    missing = sorted(expected - set(actual))
    if unknown or missing:
        raise ConfigError(f"{where}: unknown keys {unknown}, missing keys {missing}")


def _check_frozen(actual: Any, expected: Any, where: str, sequence: type) -> None:
    """Recursively require ``actual`` to equal the frozen ``expected`` value."""
    if isinstance(expected, dict):
        _check_keys(actual, set(expected), where)
        for key, value in expected.items():
            _check_frozen(actual[key], value, f"{where}.{key}", sequence)
        return
    if isinstance(expected, tuple):
        if type(actual) is not sequence or len(actual) != len(expected):
            raise ConfigError(f"{where}: frozen value is {list(expected)}, got {actual!r}")
        for index, (item, value) in enumerate(zip(actual, expected)):
            _check_frozen(item, value, f"{where}[{index}]", sequence)
        return
    allowed = (int, float) if type(expected) is float else (type(expected),)
    if type(actual) not in allowed or actual != expected:
        raise ConfigError(f"{where}: frozen value is {expected!r}, got {actual!r}")


def _validate_values(raw: Any, mode: Any, sequence: type) -> None:
    if mode not in MODES:
        raise ConfigError(f"mode: must be one of {list(MODES)}, got {mode!r}")
    frozen = _frozen_design()
    _check_keys(raw, set(frozen) | set(_VARIABLE_KEYS), "config")
    for key, value in frozen.items():
        _check_frozen(raw[key], value, key, sequence)

    for key in ("level2_enabled", "level3_enabled"):
        if type(raw[key]) is not bool:
            raise ConfigError(f"{key}: must be true or false, got {raw[key]!r}")
    seed = raw["base_seed"]
    if type(seed) is not int or seed < 0:
        raise ConfigError(f"base_seed: must be a non-negative integer, got {seed!r}")
    replications = raw["replications_per_condition"]
    if type(replications) is not int:
        raise ConfigError(
            f"replications_per_condition: must be an integer, got {replications!r}"
        )
    if mode == "final" and replications != FINAL_REPLICATIONS:
        raise ConfigError(
            f"replications_per_condition: final mode requires {FINAL_REPLICATIONS}, "
            f"got {replications}"
        )
    if mode == "smoke" and not 1 <= replications < FINAL_REPLICATIONS:
        raise ConfigError(
            "replications_per_condition: smoke mode requires 1 to "
            f"{FINAL_REPLICATIONS - 1}, got {replications}"
        )


def _sha256(payload: dict[str, Any]) -> str:
    text = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class ExperimentConfig:
    """Validated, immutable run configuration. Invalid instances cannot be built."""

    mode: Mode
    schema_version: str
    design_version: str
    question: str
    context: ContextSpec
    reward: RewardSpec
    logging: LoggingRegistry
    policies: tuple[str, ...]
    policy_version: str
    estimators: tuple[str, ...]
    ols: OLSSpec
    sample_sizes: tuple[int, ...]
    n_train_equals_n_eval: bool
    replications_per_condition: int
    level1_enabled: bool
    level2_enabled: bool
    level3_enabled: bool
    bootstrap_draws: int
    base_seed: int
    rng_mapping_version: str
    output_schema_version: str
    safeguards: Safeguards

    def __post_init__(self) -> None:
        validate_config(self)

    @property
    def is_smoke(self) -> bool:
        return self.mode == "smoke"

    @property
    def scenarios(self) -> tuple[str, ...]:
        """Logging scenarios in approved order; Level 3 adds to balanced."""
        return ("balanced", "unequal") if self.level3_enabled else ("balanced",)

    def iter_replications(self) -> Iterator[tuple[str, int, int]]:
        """Yield the planned ``(scenario, n, b)`` keys; ``n_train == n_eval == n``."""
        for scenario in self.scenarios:
            for n in self.sample_sizes:
                for b in range(1, self.replications_per_condition + 1):
                    yield scenario, n, b

    @property
    def allowed_run_statuses(self) -> tuple[str, ...]:
        """Manifest statuses (SPEC §16.8) this configuration is permitted to claim."""
        if self.is_smoke:
            return ("smoke_only", "failed")
        if self.level2_enabled or self.level3_enabled:
            return ("complete_core", "complete_core_plus_extensions", "failed")
        return ("complete_core", "failed")

    def require_run_status(self, status: str) -> None:
        """Reject a status claim this configuration cannot support.

        Passing this check is necessary but not sufficient: completeness must still
        be established from the actual run outputs.
        """
        if status not in self.allowed_run_statuses:
            raise ConfigError(
                f"run status {status!r} is not permitted for this {self.mode} "
                f"configuration; allowed: {list(self.allowed_run_statuses)}"
            )

    def to_dict(self) -> dict[str, Any]:
        """Resolved configuration, including the mode marker, as JSON-ready values."""
        return json.loads(json.dumps(asdict(self), allow_nan=False))

    @property
    def config_sha256(self) -> str:
        """Fingerprint of the scientific values; independent of seed and scope switches."""
        return _sha256(
            {k: v for k, v in self.to_dict().items() if k not in _NON_SCIENTIFIC_KEYS}
        )

    @property
    def run_identity_sha256(self) -> str:
        """Fingerprint of the whole resolved configuration, including mode and seed."""
        return _sha256(self.to_dict())


_NESTED_TYPES: tuple[tuple[str, type], ...] = (
    ("context", ContextSpec),
    ("context.c1", UniformSpec),
    ("context.c2", BernoulliSpec),
    ("context.c3", BernoulliSpec),
    ("reward", RewardSpec),
    ("reward.mean_coefficients", MeanCoefficients),
    ("logging", LoggingRegistry),
    ("logging.balanced", BalancedLogging),
    ("logging.unequal", UnequalLogging),
    ("ols", OLSSpec),
    ("safeguards", Safeguards),
)


def validate_config(config: ExperimentConfig) -> None:
    """Raise :class:`ConfigError` unless ``config`` is a legal ``design_v1`` run."""
    if not isinstance(config, ExperimentConfig):
        raise ConfigError(f"expected ExperimentConfig, got {type(config).__name__}")
    for path, expected_type in _NESTED_TYPES:
        value: Any = config
        for name in path.split("."):
            value = getattr(value, name)
        if type(value) is not expected_type:
            raise ConfigError(f"{path}: expected {expected_type.__name__}")
    raw = asdict(config)
    mode = raw.pop("mode")
    _validate_values(raw, mode, tuple)


def _build(mode: Mode, raw: dict[str, Any]) -> ExperimentConfig:
    """Construct the typed object from validated values, using canonical constants."""
    frozen = _frozen_design()
    context = frozen.pop("context")
    reward = frozen.pop("reward")
    logging = frozen.pop("logging")
    ols = frozen.pop("ols")
    safeguards = frozen.pop("safeguards")
    return ExperimentConfig(
        mode=mode,
        context=ContextSpec(
            c1=UniformSpec(**context["c1"]),
            c2=BernoulliSpec(**context["c2"]),
            c3=BernoulliSpec(**context["c3"]),
            independent=context["independent"],
        ),
        reward=RewardSpec(
            family=reward["family"],
            scale=reward["scale"],
            kappa=reward["kappa"],
            mean_coefficients=MeanCoefficients(**reward["mean_coefficients"]),
        ),
        logging=LoggingRegistry(
            balanced=BalancedLogging(**logging["balanced"]),
            unequal=UnequalLogging(**logging["unequal"]),
        ),
        ols=OLSSpec(**ols),
        safeguards=Safeguards(**safeguards),
        **{key: raw[key] for key in _VARIABLE_KEYS},
        **frozen,
    )


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ConfigError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def _reject_constant(name: str) -> Any:
    raise ConfigError(f"non-finite JSON constant {name!r} is not allowed")


def load_config(path: Path, *, mode: Mode) -> ExperimentConfig:
    """Strictly load a JSON configuration in ``final`` or ``smoke`` mode.

    In smoke mode a file carrying the final replication count is resolved to
    ``SMOKE_DEFAULT_REPLICATIONS``; a smaller count in the file is kept. Nothing else
    is ever substituted.
    """
    try:
        text = Path(path).read_text(encoding="utf-8")
        raw = json.loads(
            text,
            object_pairs_hook=_reject_duplicate_keys,
            parse_constant=_reject_constant,
        )
    except ConfigError:
        raise
    except (OSError, ValueError) as error:
        raise ConfigError(f"cannot read JSON config {path}: {error}") from error
    if not isinstance(raw, dict):
        raise ConfigError("config: top level must be a JSON object")
    if mode == "smoke":
        count = raw.get("replications_per_condition")
        if type(count) is int and count == FINAL_REPLICATIONS:
            raw = {**raw, "replications_per_condition": SMOKE_DEFAULT_REPLICATIONS}
    _validate_values(raw, mode, list)
    return _build(mode, raw)


# --- streams_v1 random-stream mapping (SPEC §18.2) ----------------------------------
#
# Every generator is built from its own literal key:
#   SeedSequence(entropy=base_seed,
#                spawn_key=(namespace, scenario_code, n, b, role_code, stage_code))
# wrapped in PCG64 and Generator. No hash(), global RNG, clock seed or sequential
# .spawn() is used, so the mapping cannot depend on loop order or scheduling.

RNG_MAPPING_VERSION = "streams_v1"
BIT_GENERATOR = "PCG64"
DGP_NAMESPACE = 100
SCENARIO_CODES: dict[str, int] = {"balanced": 0, "unequal": 1}
ROLE_CODES: dict[str, int] = {"train": 0, "eval": 1}
STAGE_CODES: dict[str, int] = {"context": 0, "action": 1, "reward": 2}

_DESCRIPTOR_KEYS = frozenset(
    {
        "rng_mapping_version",
        "bit_generator",
        "base_seed",
        "spawn_key",
        "split_id",
        "scenario",
        "n",
        "replication_id",
        "role",
        "stage",
        "numpy_version",
    }
)


def _require_code(value: Any, codes: dict[str, int], name: str) -> int:
    if type(value) is not str or value not in codes:
        raise ConfigError(f"{name}: must be one of {list(codes)}, got {value!r}")
    return codes[value]


def _check_condition(
    config: ExperimentConfig, scenario: Any, n: Any, replication_id: Any
) -> None:
    # Instances are validated on construction and frozen; deep revalidation per stream
    # would only repeat that work across the whole grid.
    if not isinstance(config, ExperimentConfig):
        raise ConfigError(f"expected ExperimentConfig, got {type(config).__name__}")
    _require_code(scenario, SCENARIO_CODES, "scenario")
    if scenario not in config.scenarios:
        raise ConfigError(
            f"scenario: {scenario!r} is not enabled; enabled: {list(config.scenarios)}"
        )
    if type(n) is not int or n not in config.sample_sizes:
        raise ConfigError(f"n: must be one of {list(config.sample_sizes)}, got {n!r}")
    last = config.replications_per_condition
    if type(replication_id) is not int or not 1 <= replication_id <= last:
        raise ConfigError(
            f"replication_id: must be an integer in 1..{last}, got {replication_id!r}"
        )


def split_id(
    config: ExperimentConfig, scenario: str, n: int, replication_id: int, role: str
) -> str:
    """Canonical split ID, e.g. ``design_v1:balanced:n0500:b0001:train``."""
    _check_condition(config, scenario, n, replication_id)
    _require_code(role, ROLE_CODES, "role")
    return f"{config.design_version}:{scenario}:n{n:04d}:b{replication_id:04d}:{role}"


@dataclass(frozen=True)
class StreamDescriptor:
    """Complete, persistable lineage of one purpose-specific generator."""

    rng_mapping_version: str
    bit_generator: str
    base_seed: int
    spawn_key: tuple[int, ...]
    split_id: str
    scenario: str
    n: int
    replication_id: int
    role: str
    stage: str
    numpy_version: str

    def generator(self) -> np.random.Generator:
        """A fresh generator positioned at the start of this stream."""
        sequence = np.random.SeedSequence(entropy=self.base_seed, spawn_key=self.spawn_key)
        return np.random.Generator(np.random.PCG64(sequence))

    def to_dict(self) -> dict[str, Any]:
        return {**asdict(self), "spawn_key": list(self.spawn_key)}

    @classmethod
    def from_dict(cls, record: dict[str, Any]) -> StreamDescriptor:
        """Rebuild a persisted descriptor, checking it against the streams_v1 rules."""
        _check_keys(record, set(_DESCRIPTOR_KEYS), "stream descriptor")
        key = record["spawn_key"]
        if type(key) is not list or not all(type(k) is int for k in key):
            raise ConfigError(f"spawn_key: must be a list of integers, got {key!r}")
        for name in ("base_seed", "n", "replication_id"):
            if type(record[name]) is not int:
                raise ConfigError(f"{name}: must be an integer, got {record[name]!r}")
        for name in _DESCRIPTOR_KEYS - {"base_seed", "n", "replication_id", "spawn_key"}:
            if type(record[name]) is not str:
                raise ConfigError(f"{name}: must be a string, got {record[name]!r}")
        d = cls(**{**record, "spawn_key": tuple(key)})
        expected_key = (
            DGP_NAMESPACE,
            _require_code(d.scenario, SCENARIO_CODES, "scenario"),
            d.n,
            d.replication_id,
            _require_code(d.role, ROLE_CODES, "role"),
            _require_code(d.stage, STAGE_CODES, "stage"),
        )
        design = _frozen_design()["design_version"]
        expected_split = f"{design}:{d.scenario}:n{d.n:04d}:b{d.replication_id:04d}:{d.role}"
        if (
            d.rng_mapping_version != RNG_MAPPING_VERSION
            or d.bit_generator != BIT_GENERATOR
            or d.base_seed < 0
            or d.spawn_key != expected_key
            or d.split_id != expected_split
        ):
            raise ConfigError(f"stream descriptor violates {RNG_MAPPING_VERSION}: {record}")
        return d


def stream_descriptor(
    config: ExperimentConfig,
    scenario: str,
    n: int,
    replication_id: int,
    role: str,
    stage: str,
) -> StreamDescriptor:
    """Derive the exact streams_v1 descriptor for one ``(s, n, b, role, stage)``."""
    sid = split_id(config, scenario, n, replication_id, role)
    stage_code = _require_code(stage, STAGE_CODES, "stage")
    return StreamDescriptor(
        rng_mapping_version=config.rng_mapping_version,
        bit_generator=BIT_GENERATOR,
        base_seed=config.base_seed,
        spawn_key=(
            DGP_NAMESPACE,
            SCENARIO_CODES[scenario],
            n,
            replication_id,
            ROLE_CODES[role],
            stage_code,
        ),
        split_id=sid,
        scenario=scenario,
        n=n,
        replication_id=replication_id,
        role=role,
        stage=stage,
        numpy_version=np.__version__,
    )


def make_stream(
    config: ExperimentConfig,
    scenario: str,
    n: int,
    replication_id: int,
    role: str,
    stage: str,
) -> np.random.Generator:
    """Return the independent generator for one split stage (SPEC §17 contract)."""
    return stream_descriptor(config, scenario, n, replication_id, role, stage).generator()


def split_stream_descriptors(
    config: ExperimentConfig, scenario: str, n: int, replication_id: int, role: str
) -> dict[str, StreamDescriptor]:
    """The three purpose-specific descriptors of one split, keyed by stage name."""
    return {
        stage: stream_descriptor(config, scenario, n, replication_id, role, stage)
        for stage in STAGE_CODES
    }


def iter_stream_descriptors(config: ExperimentConfig) -> Iterator[StreamDescriptor]:
    """Every planned DGP stream descriptor of ``config``, in plan order."""
    for scenario, n, b in config.iter_replications():
        for role in ROLE_CODES:
            yield from split_stream_descriptors(config, scenario, n, b, role).values()
