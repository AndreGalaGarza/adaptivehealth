"""T01 smoke checks: package import, pinned environment consistency, ignore rules.

Covers TEST-037 (partial: setup documentation present), TEST-047 (partial: import only).
The full clean-environment CLI smoke run (TEST-047) is DEFERRED to T17.
"""

import re
import tomllib
from pathlib import Path

import adaptivehealth

REPO = Path(__file__).resolve().parents[1]


def test_package_imports_with_version():
    assert adaptivehealth.__version__ == "0.1.0"
    assert adaptivehealth.__all__ == ["__version__"]


def _pyproject_pins():
    data = tomllib.loads((REPO / "pyproject.toml").read_text(encoding="utf-8"))
    deps = data["project"]["dependencies"] + data["project"]["optional-dependencies"]["dev"]
    pins = {}
    for spec in deps:
        name, version = spec.split("==")
        pins[name] = version
    return pins


def _lock_pins():
    pins = {}
    for line in (REPO / "requirements.lock").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name, version = line.split("==")
        pins[name] = version
    return pins


def test_direct_dependencies_match_spec_targets_and_lock():
    pins = _pyproject_pins()
    assert pins == {
        "numpy": "2.1.3",
        "pandas": "2.2.3",
        "matplotlib": "3.9.2",
        "pytest": "8.3.4",
    }
    lock = _lock_pins()
    for name, version in pins.items():
        assert lock.get(name) == version, f"lock pin mismatch for {name}"


def test_lock_contains_every_entry_as_exact_pin():
    for line in (REPO / "requirements.lock").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            assert re.fullmatch(r"[A-Za-z0-9_.\-]+==[A-Za-z0-9_.+\-]+", line), line


def test_generated_results_are_git_ignored():
    rules = (REPO / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert "results/" in rules
    assert "*.parquet" in rules and "*.npz" in rules


def test_readme_has_setup_section():
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    assert "## Setup" in readme
    assert "requirements.lock" in readme
    assert "python -m pytest" in readme
