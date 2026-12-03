"""Independent T21 screening tests (SPEC §18.4; TEST-003, -005, -007, -048, -035).

Every expected statistic below is recomputed here from first principles (hand-written
formulas and the SPEC §18.2 SeedSequence/PCG64 construction), never read back from
``adaptivehealth.metrics``. Seeded N=100000 validation-only screens use the keys fixed
before any run; a ``review`` outcome fails the corresponding test so that it surfaces
for documented triage (it is not evidence of a defect and never a reason to reseed).
Numeric diagnostics of every actual screen are recorded through ``record_property``
and printed by ``tests/conftest.py``. No full replication grid is run: TEST-048 is
exercised on constructed, internally consistent ``SummaryRecord`` fixtures.
"""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest

from adaptivehealth.metrics import (
    FAIL,
    PASS,
    REVIEW,
    ScreenCheck,
    ScreenResult,
    SummaryRecord,
    flagged_checks,
    require_no_hard_failure,
    run_assignment_screen,
    run_context_screen,
    run_reward_screen,
    screen_assignment,
    screen_context,
    screen_rewards,
    screen_summaries,
    validation_entries,
)
from adaptivehealth.policies import POLICY_VERSION
from adaptivehealth.simulation import (
    DESIGN_VERSION,
    ExperimentIncompleteError,
    SchemaError,
    analytic_policy_value,
    sample_context,
)

N = 100_000
SEED = 8302026
SIX = 6.0
POLICIES = ("never", "always", "available")
ESTIMATORS = ("ipw", "dr_full", "dr_reduced")
SIZES = (500, 1000, 2000)
CONTEXT_KEY = (900, 3)
REWARD_KEYS = {"context": (900, 5, 0), "action": (900, 5, 1), "reward": (900, 5, 2)}
EXP = "exp-t21-fixture"


def _gen(key):
    """SPEC §18.2 construction with a literal validation-only spawn key."""
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence(entropy=SEED, spawn_key=key)))


def _mu(x, a):
    """Hand-written SPEC §5 conditional mean (independent of simulation.mu)."""
    c1, c2, c3 = x[:, 0], x[:, 1], x[:, 2]
    return 10.0 + 0.1 * c1 + 4.0 * c2 + 2.0 * c3 + a * (-2.0 + 8.0 * c2 + 2.0 * c3)


def _var(m):
    return m * (60.0 - m) / 21.0


def _e1(c2, scenario):
    return np.full(c2.shape[0], 0.5) if scenario == "balanced" else np.where(c2 == 1.0, 0.8, 0.2)


def _by_name(result):
    return {c.name: c for c in result.checks}


def _non_pass(result):
    return [c.describe() for c in result.checks if c.status != PASS]


def _assert_stochastic(check, observed, target, bound, rtol=1e-12, atol=0.0):
    assert check.kind == "stochastic"
    assert check.target == target
    assert math.isclose(check.bound, bound, rel_tol=1e-12, abs_tol=0.0), check.describe()
    assert math.isclose(check.observed, observed, rel_tol=rtol, abs_tol=atol), check.describe()
    expected = PASS if abs(observed - target) <= bound else REVIEW
    assert check.status == expected, check.describe()


def _pearson(u, v):
    du, dv = u - u.mean(), v - v.mean()
    return float(np.dot(du, dv) / math.sqrt(float(np.dot(du, du)) * float(np.dot(dv, dv))))


def _context_draw(key):
    """Hand replay of the frozen draw order: all C1, then C2, then C3."""
    rng = _gen(key)
    c1 = rng.uniform(0.0, 60.0, size=N)
    c2 = (rng.random(N) < 0.5).astype(np.float64)
    c3 = (rng.random(N) < 0.5).astype(np.float64)
    return np.column_stack([c1, c2, c3])


def _assignment_draw(scenario):
    code = ("balanced", "unequal").index(scenario)
    x = _context_draw((900, 7, code, 0))
    u = _gen((900, 7, code, 1)).random(N)
    e1 = _e1(x[:, 1], scenario)
    return x, u, e1


# =====================================================================================
# TEST-003: context (actual seeded N=100000)
# =====================================================================================


def test_context_actual_seeded_screen(record_property):
    res = run_context_screen()
    record_property("screen", f"T21 {res.detail()}")
    assert res.test_id == "TEST-003" and res.seed == SEED and res.sample_size == N
    assert res.stream_keys == (("context", CONTEXT_KEY),)
    x = _context_draw(CONTEXT_KEY)
    assert np.array_equal(x, sample_context(_gen(CONTEXT_KEY), N))
    c1, c2, c3 = x.T
    checks = _by_name(res)
    assert len(res.checks) == 10
    for name in ("finite", "C1 in [0,60]", "C2,C3 in {0,1}"):
        assert checks[name].kind == "exact" and checks[name].status == PASS
    binary, corr = SIX * math.sqrt(0.25 / N), SIX / math.sqrt(N)
    m1 = float(c1.mean())
    v1 = float(np.sum((c1 - m1) ** 2) / (N - 1))
    _assert_stochastic(checks["mean(C1)"], m1, 30.0, SIX * math.sqrt(300.0 / N))
    _assert_stochastic(checks["var(C1)"], v1, 300.0, SIX * math.sqrt((162000.0 - 90000.0) / N))
    _assert_stochastic(checks["mean(C2)"], float(c2.mean()), 0.5, binary)
    _assert_stochastic(checks["mean(C3)"], float(c3.mean()), 0.5, binary)
    for name, (u, v) in {"corr(C1,C2)": (c1, c2), "corr(C1,C3)": (c1, c3),
                         "corr(C2,C3)": (c2, c3)}.items():
        _assert_stochastic(checks[name], _pearson(u, v), 0.0, corr, rtol=0.0, atol=1e-12)
    assert res.status == PASS, f"stochastic flags requiring documented review: {_non_pass(res)}"


def test_context_fault_injections():
    x = _context_draw(CONTEXT_KEY)
    keys = (("context", CONTEXT_KEY),)

    shrunk = x.copy()
    shrunk[:, 0] *= 50.0 / 60.0  # Uniform(0,50): wrong marginal
    res = screen_context(shrunk, seed=SEED, stream_keys=keys)
    assert res.status == REVIEW
    assert _by_name(res)["mean(C1)"].status == REVIEW and _by_name(res)["var(C1)"].status == REVIEW

    dependent = x.copy()
    dependent[:, 2] = dependent[:, 1]  # C3 copied from C2: dependent generation
    res = screen_context(dependent, seed=SEED, stream_keys=keys)
    assert _by_name(res)["corr(C2,C3)"].status == REVIEW
    assert math.isclose(_by_name(res)["corr(C2,C3)"].observed, 1.0, rel_tol=1e-12)

    constant = x.copy()
    constant[:, 1] = 0.0  # zero-variance column: correlation undefined -> hard failure
    res = screen_context(constant, seed=SEED, stream_keys=keys)
    assert res.status == FAIL
    assert _by_name(res)["corr(C1,C2)"].status == FAIL
    assert _by_name(res)["corr(C1,C2)"].detail == "nonfinite or undefined"
    assert _by_name(res)["mean(C2)"].status == REVIEW


@pytest.mark.parametrize(
    "column,value,failed",
    [(0, 60.5, "C1 in [0,60]"), (0, -0.1, "C1 in [0,60]"), (1, 0.5, "C2,C3 in {0,1}"),
     (2, 2.0, "C2,C3 in {0,1}"), (0, np.nan, "finite")],
)
def test_context_exact_failures_stop_stochastic_screens(column, value, failed):
    x = _context_draw(CONTEXT_KEY)[:1000].copy()
    x[7, column] = value
    res = screen_context(x, seed=SEED, stream_keys=())
    assert res.status == FAIL and _by_name(res)[failed].status == FAIL
    assert all(c.kind == "exact" for c in res.checks) and len(res.checks) == 3
    assert "not computed" in res.note


@pytest.mark.parametrize(
    "bad",
    [[[1.0, 0.0, 1.0], [2.0, 1.0, 0.0]], np.zeros((5, 2)), np.zeros((1, 3)), np.zeros(9)],
    ids=["list", "two-columns", "one-row", "one-dim"],
)
def test_context_malformed_inputs(bad):
    with pytest.raises(SchemaError):
        screen_context(bad, seed=SEED, stream_keys=())


# =====================================================================================
# TEST-007: logging assignment (actual seeded N=100000, both scenarios)
# =====================================================================================


@pytest.mark.parametrize("scenario", ("balanced", "unequal"))
def test_assignment_actual_seeded_screen(record_property, scenario):
    res = run_assignment_screen(scenario)
    record_property("screen", f"T21 {res.detail()}")
    code = ("balanced", "unequal").index(scenario)
    assert res.test_id == "TEST-007" and res.label == scenario
    assert res.seed == SEED and res.sample_size == N
    assert res.stream_keys == (("context", (900, 7, code, 0)), ("action", (900, 7, code, 1)))
    x, u, e1 = _assignment_draw(scenario)
    a = (u < e1).astype(np.int64)
    checks = _by_name(res)
    assert len(res.checks) == 10
    for name in ("C2 in {0,1}", "A in {0,1}", "e1 equals frozen logger",
                 "e_logged = e1 if A=1 else 1-e1"):
        assert checks[name].kind == "exact" and checks[name].status == PASS
    for name, g in (("overall", np.ones(N, bool)), ("C2=0", x[:, 1] == 0.0),
                    ("C2=1", x[:, 1] == 1.0)):
        size, ones = int(g.sum()), int(a[g].sum())
        count = checks[f"{name} both actions present"]
        assert count.status == PASS and count.detail == f"N={size} A1={ones} A0={size - ones}"
        z = float(np.sum(a[g] - e1[g]) / math.sqrt(float(np.sum(e1[g] * (1.0 - e1[g])))))
        _assert_stochastic(checks[f"{name} Z_A"], z, 0.0, SIX)
    assert res.status == PASS, f"stochastic flags requiring documented review: {_non_pass(res)}"


def _assignment_inputs(scenario, rule):
    x, u, e1 = _assignment_draw(scenario)
    a = (u < rule(e1)).astype(np.int8)
    return x, a, e1, np.where(a == 1, e1, 1.0 - e1)


@pytest.mark.parametrize(
    "scenario,rule,flagged",
    [("unequal", lambda e1: 1.0 - e1, ("C2=0 Z_A", "C2=1 Z_A")),
     ("unequal", lambda e1: np.full(e1.shape, 0.5), ("C2=0 Z_A", "C2=1 Z_A")),
     ("balanced", lambda e1: np.full(e1.shape, 0.52), ("overall Z_A",))],
    ids=["swapped-availability", "ignores-C2", "balanced-0.52"],
)
def test_assignment_wrong_randomizer_is_flagged_for_review(scenario, rule, flagged):
    x, a, e1, el = _assignment_inputs(scenario, rule)
    res = screen_assignment(x, a, e1, el, scenario, seed=SEED, stream_keys=())
    assert res.status == REVIEW
    for name in flagged:
        assert _by_name(res)[name].status == REVIEW
    assert all(c.status == PASS for c in res.checks if c.kind == "exact")


def test_assignment_wrong_propensities_are_hard_failures():
    x, a, e1, el = _assignment_inputs("unequal", lambda p: p)
    swapped = 1.0 - e1  # recorded 0.2 for C2=1 and 0.8 for C2=0
    res = screen_assignment(x, a, swapped, np.where(a == 1, swapped, 1.0 - swapped), "unequal",
                            seed=SEED, stream_keys=())
    assert res.status == FAIL and _by_name(res)["e1 equals frozen logger"].status == FAIL
    assert not any(c.kind == "stochastic" for c in res.checks) and "Z_A not computed" in res.note

    res = screen_assignment(x, a, e1, e1.copy(), "unequal", seed=SEED, stream_keys=())  # e1 for A=0
    assert _by_name(res)["e_logged = e1 if A=1 else 1-e1"].status == FAIL and res.status == FAIL

    res = screen_assignment(x, a, e1, el, "balanced", seed=SEED, stream_keys=())  # wrong scenario
    assert _by_name(res)["e1 equals frozen logger"].status == FAIL


def test_assignment_encoding_and_single_action_failures():
    x, a, e1, el = _assignment_inputs("balanced", lambda p: p)
    bad = a.copy()
    bad[3] = 2
    res = screen_assignment(x, bad, e1, el, "balanced", seed=SEED, stream_keys=())
    assert res.status == FAIL and _by_name(res)["A in {0,1}"].status == FAIL
    assert len(res.checks) == 2 and "encoding" in res.note

    zeros = np.zeros(N, dtype=np.int8)
    res = screen_assignment(x, zeros, e1, 1.0 - e1, "balanced", seed=SEED, stream_keys=())
    assert res.status == FAIL
    for name in ("overall", "C2=0", "C2=1"):
        assert _by_name(res)[f"{name} both actions present"].status == FAIL
    assert not any(c.kind == "stochastic" for c in res.checks)


@pytest.mark.parametrize("scenario", ["Balanced", "", None, 0, "both"])
def test_assignment_rejects_unknown_scenario(scenario):
    x, a, e1, el = _assignment_inputs("balanced", lambda p: p)
    with pytest.raises(SchemaError):
        screen_assignment(x[:100], a[:100], e1[:100], el[:100], scenario, seed=SEED, stream_keys=())
    with pytest.raises(SchemaError):
        run_assignment_screen(scenario)


def test_assignment_malformed_shapes():
    x, a, e1, el = _assignment_inputs("balanced", lambda p: p)
    for args in ((x, a[:-1], e1, el), (x, a, e1[:-1], el), (x, a, e1, el[:-1]),
                 (x, a.reshape(-1, 1), e1, el), (x, list(a), e1, el)):
        with pytest.raises(SchemaError):
            screen_assignment(*args, "balanced", seed=SEED, stream_keys=())


# =====================================================================================
# TEST-005: rewards (actual seeded N=100000, balanced)
# =====================================================================================


def _cells():
    return [(c2, c3, act) for c2 in (0, 1) for c3 in (0, 1) for act in (0, 1)]


def test_reward_actual_seeded_screen(record_property):
    from adaptivehealth.simulation import draw_rewards

    res = run_reward_screen()
    record_property("screen", f"T21 {res.detail()}")
    assert res.test_id == "TEST-005" and res.label == "balanced"
    assert res.seed == SEED and res.sample_size == N
    assert dict(res.stream_keys) == REWARD_KEYS and len(set(REWARD_KEYS.values())) == 3
    assert all(len(k) == 3 for k in REWARD_KEYS.values())  # cannot equal 6-element DGP keys
    x = _context_draw(REWARD_KEYS["context"])
    a = (_gen(REWARD_KEYS["action"]).random(N) < 0.5).astype(np.int8)
    r = np.asarray(draw_rewards(_gen(REWARD_KEYS["reward"]), x, a))
    assert np.isfinite(r).all() and ((r > 0.0) & (r < 60.0)).all()
    m, v = _mu(x, a.astype(np.float64)), None
    v = _var(m)
    checks = _by_name(res)
    assert len(res.checks) == 2 + 9 * 4
    groups = [("overall", np.ones(N, bool))] + [
        (f"C2={c2},C3={c3},A={act}", (x[:, 1] == c2) & (x[:, 2] == c3) & (a == act))
        for c2, c3, act in _cells()
    ]
    for name, g in groups:
        size = int(g.sum())
        assert checks[f"{name} N>=2"].status == PASS and checks[f"{name} N>=2"].detail == f"N={size}"
        res_g = r[g] - m[g]
        z = float(res_g.sum() / math.sqrt(float(v[g].sum())))
        _assert_stochastic(checks[f"{name} Z_R"], z, 0.0, SIX, rtol=1e-9, atol=1e-9)
        u = res_g**2 - v[g]
        sd_u = math.sqrt(float(np.sum((u - u.mean()) ** 2)) / (size - 1))
        assert checks[f"{name} sd(U)>0"].status == PASS and sd_u > 0.0
        _assert_stochastic(checks[f"{name} mean(U)/SE"], float(u.mean()) / (sd_u / math.sqrt(size)),
                           0.0, SIX, rtol=1e-9, atol=1e-9)
    assert res.status == PASS, f"stochastic flags requiring documented review: {_non_pass(res)}"


def _reward_inputs():
    x = _context_draw(REWARD_KEYS["context"])
    a = (_gen(REWARD_KEYS["action"]).random(N) < 0.5).astype(np.int8)
    return x, a, _mu(x, a.astype(np.float64))


def test_reward_wrong_variance_is_flagged_for_review():
    x, a, m = _reward_inputs()
    q = m / 60.0
    r = 60.0 * _gen(REWARD_KEYS["reward"]).beta(10.0 * q, 10.0 * (1.0 - q))  # kappa 10, not 20
    res = screen_rewards(x, a, r, seed=SEED, stream_keys=())
    assert res.status == REVIEW
    assert _by_name(res)["overall mean(U)/SE"].status == REVIEW
    assert _by_name(res)["overall mean(U)/SE"].observed > SIX


def test_reward_wrong_mean_is_flagged_for_review():
    x, a, m = _reward_inputs()
    q = m / 60.0
    r = 0.95 * 60.0 * _gen(REWARD_KEYS["reward"]).beta(20.0 * q, 20.0 * (1.0 - q))
    res = screen_rewards(x, a, r, seed=SEED, stream_keys=())
    assert res.status == REVIEW
    assert _by_name(res)["overall Z_R"].status == REVIEW
    assert _by_name(res)["overall Z_R"].observed < -SIX


@pytest.mark.parametrize("value,failed", [(60.0, "0 < R < 60"), (0.0, "0 < R < 60"),
                                          (np.inf, "R finite"), (np.nan, "R finite")])
def test_reward_exact_failures_stop_stochastic_screens(value, failed):
    x, a, m = _reward_inputs()
    r = m.copy()
    r[11] = value
    res = screen_rewards(x, a, r, seed=SEED, stream_keys=())
    assert res.status == FAIL and _by_name(res)[failed].status == FAIL
    assert len(res.checks) == 2 and "not computed" in res.note


def _two_per_cell(drop=None):
    rows = [(30.0, c2, c3, act) for c2, c3, act in _cells() if (c2, c3, act) != drop for _ in (0, 1)]
    x = np.array([r[:3] for r in rows], dtype=np.float64)
    a = np.array([r[3] for r in rows], dtype=np.int8)
    m = _mu(x, a.astype(np.float64))
    return x, a, m + np.tile([1.0, -1.0], len(rows) // 2)


def test_reward_zero_sd_u_is_hard_failure():
    x, a, r = _two_per_cell()
    res = screen_rewards(x, a, r, seed=None, stream_keys=())
    assert res.status == FAIL
    for c2, c3, act in _cells():
        name = f"C2={c2},C3={c3},A={act}"
        assert _by_name(res)[f"{name} sd(U)>0"].status == FAIL
        assert f"{name} mean(U)/SE" not in _by_name(res)
        assert _by_name(res)[f"{name} Z_R"].observed == 0.0
    assert _by_name(res)["overall sd(U)>0"].status == PASS


def test_reward_empty_cell_is_hard_failure():
    x, a, r = _two_per_cell(drop=(1, 1, 1))
    res = screen_rewards(x, a, r, seed=None, stream_keys=())
    check = _by_name(res)["C2=1,C3=1,A=1 N>=2"]
    assert check.status == FAIL and check.detail == "N=0" and res.status == FAIL
    assert "C2=1,C3=1,A=1 Z_R" not in _by_name(res)


def test_reward_malformed_inputs():
    x, a, m = _reward_inputs()
    for args in ((x, a[:-1], m), (x, a, m[:-1]), (x, a, m.reshape(-1, 1)), (x[:, :2], a, m),
                 (x, a.astype(np.float64), m)):
        with pytest.raises(SchemaError):
            screen_rewards(*args, seed=SEED, stream_keys=())


# =====================================================================================
# TEST-048: summary bias and IPW sqrt(n) SD-scaling screens (constructed fixtures)
# =====================================================================================


def _cell(scen, n, pol, est, var, bias=0.0, B=1000):
    sd = math.sqrt(var)
    mcse = sd / math.sqrt(B)
    rmse = math.sqrt(bias**2 + (B - 1) / B * var)
    return SummaryRecord(EXP, DESIGN_VERSION, scen, n, n, pol, POLICY_VERSION, est,
                         analytic_policy_value(pol), B, float(bias), float(var), sd, rmse, mcse)


def _grid(scenarios=("balanced",), sizes=SIZES, B=1000, k=100.0):
    """IPW var = k^2/n so sqrt(n)*SD = k exactly in expectation; DR var = 25/n."""
    return [_cell(s, n, p, e, k * k / n if e == "ipw" else 25.0 / n, B=B)
            for s in scenarios for n in sizes for p in POLICIES for e in ESTIMATORS]


def _swap(rows, scen, n, pol, est, **fields):
    out, hit = [], 0
    for r in rows:
        if (r.logging_scenario, r.n_eval, r.policy, r.estimator) == (scen, n, pol, est):
            r = _cell(scen, n, pol, est, fields.get("var", r.empirical_variance),
                      fields.get("bias", r.bias), r.replications) if "raw" not in fields \
                else replace(r, **fields["raw"])
            hit += 1
        out.append(r)
    assert hit == 1
    return out


def test_analytic_truths_match_spec_values():
    for pol, value in zip(POLICIES, (16.0, 19.0, 19.5)):
        t = analytic_policy_value(pol)
        assert abs(t - value) <= 64 * np.finfo(np.float64).eps * max(1.0, abs(t), value)


@pytest.mark.parametrize("scenarios", [("balanced",), ("balanced", "unequal")])
def test_summary_screen_clean_fixture_passes(scenarios):
    res = screen_summaries(_grid(scenarios), seed=SEED)
    assert res.test_id == "TEST-048" and res.label == EXP and res.sample_size == 1000
    assert res.seed == SEED and res.stream_keys == () and res.note == ""
    assert len(res.checks) == len(scenarios) * (27 * 3 + 3 * 3)
    assert res.status == PASS, _non_pass(res)
    for scen in scenarios:
        for pol in POLICIES:
            chk = _by_name(res)[f"{scen} {pol} ipw sqrt(n)SD T_500-T_2000"]
            t500, t2000 = math.sqrt(500) * math.sqrt(1e4 / 500), math.sqrt(2000) * math.sqrt(1e4 / 2000)
            _assert_stochastic(chk, t500 - t2000, 0.0,
                               SIX * math.sqrt(t500**2 / 1998 + t2000**2 / 1998), atol=1e-12)


def test_summary_bias_screen_boundaries():
    mcse = math.sqrt(25.0 / 1000) / math.sqrt(1000)
    base = _grid()
    cases = {SIX * mcse: PASS, -SIX * mcse: PASS, 0.5 * SIX * mcse: PASS,
             math.nextafter(SIX * mcse, math.inf): REVIEW, -2.0 * SIX * mcse: REVIEW}
    for bias, expected in cases.items():
        res = screen_summaries(_swap(base, "balanced", 1000, "always", "dr_full", bias=bias), seed=None)
        chk = _by_name(res)["balanced n=1000 always/dr_full bias/6MCSE"]
        assert chk.status == expected and chk.observed == bias
        assert math.isclose(chk.bound, SIX * mcse, rel_tol=1e-12)
        assert res.status == expected
        assert _by_name(res)["balanced n=1000 always/dr_full metric identities"].status == PASS


def test_summary_sqrt_n_scaling_fault_is_flagged():
    rows = _swap(_grid(), "balanced", 2000, "always", "ipw", var=4.0 * 1e4 / 2000)  # SD doubled
    res = screen_summaries(rows, seed=None)
    c = _by_name(res)
    assert c["balanced always ipw sqrt(n)SD T_500-T_1000"].status == PASS
    for n in (500, 1000):
        chk = c[f"balanced always ipw sqrt(n)SD T_{n}-T_2000"]
        _assert_stochastic(chk, 100.0 - 200.0, 0.0, SIX * math.sqrt((1e4 + 4e4) / 1998), rtol=1e-12)
        assert chk.status == REVIEW
    assert all(c[f"balanced {p} ipw sqrt(n)SD T_500-T_2000"].status == PASS for p in ("never", "available"))
    assert res.status == REVIEW


def test_summary_scaling_screen_covers_ipw_only_and_never_pools_scenarios():
    rows = _swap(_grid(("balanced", "unequal")), "unequal", 2000, "never", "dr_full", var=1e4)
    res = screen_summaries(rows, seed=None)
    assert all(c.status == PASS for c in res.checks if "sqrt(n)SD" in c.name)
    rows = _swap(_grid(("balanced", "unequal")), "unequal", 2000, "never", "ipw", var=4e4 / 2000)
    res = screen_summaries(rows, seed=None)
    flagged = {name for _, _, name, _ in flagged_checks([res])}
    assert flagged == {"unequal never ipw sqrt(n)SD T_500-T_2000", "unequal never ipw sqrt(n)SD T_1000-T_2000"}


def test_summary_non_monotone_sd_is_not_required_monotone():
    rows = _swap(_grid(sizes=(500, 1000), B=10), "balanced", 1000, "never", "ipw", var=150.0**2 / 1000)
    sd = {r.n_eval: r.empirical_sd for r in rows if r.policy == "never" and r.estimator == "ipw"}
    assert sd[1000] > sd[500]
    res = screen_summaries(rows, seed=None, final=False)
    chk = _by_name(res)["balanced never ipw sqrt(n)SD T_500-T_1000"]
    assert chk.status == PASS and math.isclose(chk.observed, 100.0 - 150.0, rel_tol=1e-12)


def test_summary_single_size_note_and_degenerate_screens():
    res = screen_summaries(_grid(sizes=(500,), B=50), seed=None, final=False)
    assert res.status == PASS and "fewer than two independent sizes" in res.note
    assert not any("sqrt(n)SD" in c.name for c in res.checks)

    rows = _grid()
    for n in SIZES:
        rows = _swap(rows, "balanced", n, "never", "ipw", var=0.0)
    res = screen_summaries(rows, seed=None)
    c = _by_name(res)
    assert c["balanced n=500 never/ipw bias/6MCSE"].status == REVIEW
    assert c["balanced n=500 never/ipw bias/6MCSE"].bound == 0.0
    assert "mcse_bias=0" in c["balanced n=500 never/ipw bias/6MCSE"].detail
    for pair in ("500-T_1000", "500-T_2000", "1000-T_2000"):
        chk = c[f"balanced never ipw sqrt(n)SD T_{pair}"]
        assert chk.status == REVIEW and "zero SE" in chk.detail
    assert res.status == REVIEW


def test_summary_wrong_truth_and_inconsistent_metrics_are_hard_failures():
    base = _grid()
    t = analytic_policy_value("always")
    res = screen_summaries(_swap(base, "balanced", 500, "always", "ipw", raw={"true_value": t + 1.0}),
                           seed=None)
    assert _by_name(res)["balanced n=500 always/ipw true_value analytic"].status == FAIL
    assert res.status == FAIL
    res = screen_summaries(_swap(base, "balanced", 500, "never", "ipw", raw={"true_value": 19.0}),
                           seed=None)
    assert res.status == FAIL
    r0 = next(r for r in base if (r.n_eval, r.policy, r.estimator) == (500, "available", "dr_reduced"))
    for raw in ({"mcse_bias": r0.mcse_bias * 1.01}, {"empirical_sd": r0.empirical_sd * 1.01},
                {"rmse": r0.rmse * 1.01}):
        res = screen_summaries(_swap(base, "balanced", 500, "available", "dr_reduced", raw=raw), seed=None)
        assert _by_name(res)["balanced n=500 available/dr_reduced metric identities"].status == FAIL
        assert res.status == FAIL


def _mutations():
    g = _grid()
    r = g[0]
    return {
        "empty": [],
        "non-record": [*g[1:], dict(r.__dict__)],
        "mixed-experiment": [replace(r, experiment_id="other"), *g[1:]],
        "duplicate-cell": [*g, r],
        "missing-cell": g[1:],
        "unequal-B": [replace(r, replications=999), *g[1:]],
        "B<2": [replace(x, replications=1) for x in g],
        "design-version": [replace(r, design_version="design_v2"), *g[1:]],
        "policy-version": [replace(r, policy_version="policy_v0"), *g[1:]],
        "unknown-estimator": [replace(r, estimator="dm"), *g[1:]],
        "unknown-scenario": [replace(x, logging_scenario="adaptive") for x in g],
        "n-mismatch": [replace(r, n_train=1000), *g[1:]],
        "float-n": [replace(r, n_train=500.0, n_eval=500.0), *g[1:]],
        "bool-B": [replace(x, replications=True) for x in g],
        "nan-bias": [replace(r, bias=math.nan), *g[1:]],
        "inf-rmse": [replace(r, rmse=math.inf), *g[1:]],
        "int-bias": [replace(r, bias=0), *g[1:]],
        "negative-variance": [replace(r, empirical_variance=-1.0), *g[1:]],
    }


@pytest.mark.parametrize("case", list(_mutations()))
def test_summary_malformed_inputs_raise(case):
    with pytest.raises(SchemaError):
        screen_summaries(_mutations()[case], seed=None, final=False)


@pytest.mark.parametrize(
    "rows",
    [_grid(B=999), _grid(sizes=(500, 1000)), _grid(sizes=(500, 1000, 2000, 4000)),
     _grid(scenarios=("unequal",))],
    ids=["B=999", "two-sizes", "four-sizes", "unequal-alone"],
)
def test_summary_final_mode_contract(rows):
    with pytest.raises(SchemaError):
        screen_summaries(rows, seed=None, final=True)
    assert screen_summaries(rows, seed=None, final=False).status == PASS


# =====================================================================================
# Machine-readable entries, flag listing and unresolved-review blocking (TEST-035)
# =====================================================================================


def _three_results():
    ok = screen_summaries(_grid(), seed=SEED)
    review = screen_summaries(_swap(_grid(), "balanced", 2000, "always", "ipw", var=4e4 / 2000), seed=SEED)
    fail = screen_summaries(_swap(_grid(), "balanced", 500, "always", "ipw",
                                  raw={"true_value": analytic_policy_value("always") + 1.0}), seed=None)
    return ok, review, fail


def test_validation_entries_are_faithful_and_carry_no_resolution():
    ok, review, fail = _three_results()
    entries = validation_entries([ok, review, fail])
    assert [e["status"] for e in entries] == [PASS, REVIEW, FAIL]
    assert [e["seed"] for e in entries] == [SEED, SEED, None]
    for e, res in zip(entries, (ok, review, fail)):
        assert set(e) == {"test_id", "kind", "status", "seed", "detail"}
        assert e["test_id"] == "TEST-048" and e["kind"] == "stochastic"
        assert e["detail"] == res.detail() and f"checks={len(res.checks)}" in e["detail"]
    assert "balanced always ipw sqrt(n)SD T_500-T_2000: review" in entries[1]["detail"]
    assert {e["status"] for e in entries} <= {PASS, REVIEW, FAIL}  # never "resolved" here


def test_flagged_checks_list_every_non_pass_check():
    ok, review, fail = _three_results()
    flagged = flagged_checks([ok, review, fail])
    expected = [(r.test_id, r.label, c.name, c.status)
                for r in (ok, review, fail) for c in r.checks if c.status != PASS]
    assert list(flagged) == expected
    assert ("TEST-048", EXP, "balanced always ipw sqrt(n)SD T_1000-T_2000", REVIEW) in flagged
    assert ("TEST-048", EXP, "balanced n=500 always/ipw true_value analytic", FAIL) in flagged
    assert flagged_checks([ok]) == ()


def test_unresolved_review_blocks_validated_claim_but_is_not_a_hard_failure():
    ok, review, fail = _three_results()
    assert require_no_hard_failure([ok, review]) is None
    remaining = flagged_checks([ok, review])
    assert remaining and all(status == REVIEW for *_, status in remaining)
    assert not all(e["status"] == PASS for e in validation_entries([ok, review]))
    with pytest.raises(ExperimentIncompleteError):
        require_no_hard_failure([ok, review, fail])
    with pytest.raises(SchemaError):
        ScreenResult("TEST-048", "x", None, (), 1, (ScreenCheck("c", "stochastic", "resolved"),))


@pytest.mark.parametrize("fn", [validation_entries, flagged_checks, require_no_hard_failure])
def test_aggregators_reject_malformed_input(fn):
    with pytest.raises(SchemaError):
        fn([])
    with pytest.raises(SchemaError):
        fn([{"test_id": "TEST-048", "status": PASS}])


@pytest.mark.parametrize(
    "kwargs",
    [dict(test_id="TEST-999"), dict(seed=True), dict(seed=np.int64(SEED)), dict(seed="8302026"),
     dict(checks=()), dict(checks=(ScreenCheck("c", "exact", REVIEW),)),
     dict(checks=(ScreenCheck("c", "bayesian", PASS),)), dict(checks=(ScreenCheck("c", "exact", "ok"),)),
     dict(checks=(("c", "exact", PASS),))],
    ids=["test-id", "bool-seed", "numpy-seed", "str-seed", "no-checks", "exact-review",
         "bad-kind", "bad-status", "non-check"],
)
def test_screen_result_validation(kwargs):
    base = dict(test_id="TEST-003", label="x", seed=SEED, stream_keys=(), sample_size=1,
                checks=(ScreenCheck("c", "exact", PASS),))
    with pytest.raises(SchemaError):
        ScreenResult(**{**base, **kwargs})


def test_screen_result_status_precedence():
    p, r, f = (ScreenCheck("p", "exact", PASS), ScreenCheck("r", "stochastic", REVIEW, 9.0, 0.0, 6.0),
               ScreenCheck("f", "exact", FAIL))
    make = lambda *c: ScreenResult("TEST-005", "x", None, (), 1, c)  # noqa: E731
    assert make(p).status == PASS and make(p, r).status == REVIEW
    assert make(p, r, f).status == FAIL and make(f, r).status == FAIL
    assert "|diff|=9.0 bound=6.0" in r.describe()
