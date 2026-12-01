"""TEST-045 static scope check (REQ-035): no rejected method families in src/.

Scans source text and the package export list for forbidden identifiers. Must stay
clean as the package grows; a hit is a hard failure, not a warning.
"""

from pathlib import Path

import adaptivehealth

SRC = Path(__file__).resolve().parents[1] / "src" / "adaptivehealth"

# Rejected alternatives from SPEC/PLAN scope (RQ1, learned policies, direct method,
# estimated propensities, self-normalized IPW, cross-fitting, clipping, UI, RL).
FORBIDDEN_TOKENS = [
    "direct_method",
    "self_normalized",
    "snipw",
    "estimated_propensit",
    "cross_fit",
    "crossfit",
    "learned_policy",
    "policy_learning",
    "reinforcement",
    "streamlit",
    "gradio",
    "tkinter",
    "flask",
    "fastapi",
]


def test_no_forbidden_identifiers_in_package_source():
    hits = []
    for path in SRC.rglob("*.py"):
        text = path.read_text(encoding="utf-8").lower()
        for token in FORBIDDEN_TOKENS:
            if token in text:
                hits.append(f"{path.name}: {token}")
    assert hits == []


def test_public_exports_have_no_forbidden_names():
    for name in adaptivehealth.__all__:
        lowered = name.lower()
        assert not any(token in lowered for token in FORBIDDEN_TOKENS), name
