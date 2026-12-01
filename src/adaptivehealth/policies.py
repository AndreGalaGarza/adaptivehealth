"""The three fixed deterministic target policies (SPEC §7).

Pure functions of the context: no random draws, no fitted state, no reward input.
Policy order is ``never, always, available``; probability columns are ``[A=0, A=1]``.
Any other identifier, including learned or stochastic policies, raises
:class:`SchemaError`.
"""

from __future__ import annotations

import numpy as np

from adaptivehealth.simulation import SchemaError, _frozen_copy, _require_context

POLICY_IDS: tuple[str, ...] = ("never", "always", "available")
POLICY_VERSION = "policy_v1"


def _check_policy_id(policy_id: object) -> str:
    if type(policy_id) is not str or policy_id not in POLICY_IDS:
        raise SchemaError(
            f"policy_id: must be one of {list(POLICY_IDS)}, got {policy_id!r}"
        )
    return policy_id


def policy_actions(policy_id: str, context: np.ndarray) -> np.ndarray:
    """Target action per row, read-only ``int8`` ``(n,)``, in input row order.

    ``never`` gives 0, ``always`` gives 1 and ``available`` gives ``C2`` exactly.
    """
    policy = _check_policy_id(policy_id)
    _require_context(context)
    n = context.shape[0]
    if policy == "never":
        actions = np.zeros(n, dtype=np.int8)
    elif policy == "always":
        actions = np.ones(n, dtype=np.int8)
    else:
        actions = (context[:, 1] == 1.0).astype(np.int8)
    return _frozen_copy(actions, np.int8)


def policy_probabilities(policy_id: str, context: np.ndarray) -> np.ndarray:
    """One-hot target probabilities, read-only float64 ``(n, 2)``: ``[P(A=0), P(A=1)]``."""
    actions = policy_actions(policy_id, context)
    probabilities = np.zeros((actions.shape[0], 2), dtype=np.float64)
    probabilities[np.arange(actions.shape[0]), actions.astype(np.intp)] = 1.0
    return _frozen_copy(probabilities, np.float64)
