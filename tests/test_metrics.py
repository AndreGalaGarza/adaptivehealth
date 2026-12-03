"""T20 summary-metric tests: SPEC TEST-027 to TEST-030.

Expected values are hand-scored from small error vectors (or recomputed with the stdlib
``statistics`` module), never by calling code under test. Only tiny fixtures are used; the
full 27,000-row core grid is deliberately not built here.
"""

from __future__ import annotations

import math
import random
import statistics
from dataclasses import replace

import pytest

from adaptivehealth.config import ESTIMATOR_IDS, POLICY_IDS
from adaptivehealth.experiment import EstimateRecord
from adaptivehealth.metrics import summarize_estimates
from adaptivehealth.simulation import SchemaError, truth_table

CELLS = [(p, e) for p in POLICY_IDS for e in ESTIMATOR_IDS]
HAND_TRUTH = {"never": 16.0, "always": 19.0, "available": 19.5}  # SPEC §9 by hand
BASE = [4.0, 0.0, -1.0]  # positive, zero, negative; hand: mean 1, SS 14, var 7, sum sq 17


def _scaled(scale: float) -> list[float]:
    return [scale * x for x in BASE]


def default_vectors(b_count: int = 3) -> dict:
    """Cell i (0..8, policy-major) gets errors (i+1) * [4, 0, -1] (B=3 only)."""
    assert b_count == 3
    return {cell: _scaled(i + 1) for i, cell in enumerate(CELLS)}


def make_rows(vectors, scenario="balanced", n=500, exp="exp_test") -> list[EstimateRecord]:
    b_count = len(next(iter(vectors.values())))
    rows = []
    for b in range(1, b_count + 1):
        for p, e in CELLS:
            truth = HAND_TRUTH[p]
            est = truth + vectors[(p, e)][b - 1]
            err = est - truth
            rows.append(
                EstimateRecord(
                    experiment_id=exp,
                    design_version="design_v1",
                    logging_scenario=scenario,
                    n_train=n,
                    n_eval=n,
                    replication_id=b,
                    evaluation_split_id=f"{scenario}-{n}-{b}-eval",
                    policy=p,
                    policy_version="policy_v1",
                    estimator=e,
                    estimate=est,
                    true_value=truth,
                    error=err,
                    squared_error=err**2,
                )
            )
    return rows


def fix(row, estimate):
    """Copy of ``row`` with a new estimate and internally consistent error fields."""
    err = estimate - row.true_value
    return replace(row, estimate=estimate, error=err, squared_error=err**2)


TRUTHS = truth_table()


def run(rows, truths=TRUTHS, **kw):
    return summarize_estimates(rows, truths, **kw)


# ---------------------------------------------------------------- TEST-027


def test_hand_scored_three_replication_cells():
    out = run(make_rows(default_vectors()))
    assert len(out) == 9
    for i, s in enumerate(out):
        k = i + 1
        assert (s.policy, s.estimator) == CELLS[i]
        assert s.replications == 3
        assert s.n_train == s.n_eval == 500
        assert s.bias == pytest.approx(k * 1.0, rel=1e-12)
        # variance uses B-1 = 2: (3^2 + 1^2 + 2^2) k^2 / 2 = 7 k^2
        assert s.empirical_variance == pytest.approx(7.0 * k * k, rel=1e-12)
        assert s.empirical_sd == pytest.approx(k * math.sqrt(7.0), rel=1e-12)
        # RMSE uses B = 3: sqrt((16 + 0 + 1) k^2 / 3)
        assert s.rmse == pytest.approx(k * math.sqrt(17.0 / 3.0), rel=1e-12)
        assert s.mcse_bias == pytest.approx(k * math.sqrt(7.0) / math.sqrt(3.0), rel=1e-12)


def test_zero_bias_and_zero_error_cells():
    vec = default_vectors()
    vec[("never", "ipw")] = [2.0, 0.0, -2.0]  # bias 0; var 8/2 = 4; rmse sqrt(8/3)
    vec[("never", "dr_full")] = [0.0, 0.0, 0.0]  # everything 0
    out = run(make_rows(vec))
    a, z = out[0], out[1]
    assert a.bias == 0.0
    assert a.empirical_variance == pytest.approx(4.0, rel=1e-12)
    assert a.empirical_sd == pytest.approx(2.0, rel=1e-12)
    assert a.rmse == pytest.approx(math.sqrt(8.0 / 3.0), rel=1e-12)
    assert a.mcse_bias == pytest.approx(2.0 / math.sqrt(3.0), rel=1e-12)
    for v in (z.bias, z.empirical_variance, z.empirical_sd, z.rmse, z.mcse_bias):
        assert v == 0.0


def test_variance_denominator_is_b_minus_one_not_b():
    # B=2, errors +1/-1: hand variance = 2/(2-1) = 2 (ddof=0 would give 1); RMSE = 1.
    vec = {c: [1.0, -1.0] for c in CELLS}
    s = run(make_rows(vec))[0]
    assert s.replications == 2
    assert s.bias == 0.0
    assert s.empirical_variance == pytest.approx(2.0, rel=1e-12)
    assert s.empirical_sd == pytest.approx(math.sqrt(2.0), rel=1e-12)
    assert s.rmse == pytest.approx(1.0, rel=1e-12)  # denominator B=2: sqrt(2/2)
    assert s.mcse_bias == pytest.approx(1.0, rel=1e-12)  # sqrt(2)/sqrt(2)


def test_summary_carries_exact_truth_and_versions():
    out = run(make_rows(default_vectors()))
    for s in out:
        assert s.true_value == HAND_TRUTH[s.policy]
        assert (s.design_version, s.policy_version) == ("design_v1", "policy_v1")
        assert s.experiment_id == "exp_test"
        assert s.logging_scenario == "balanced"


# ---------------------------------------------------------------- TEST-028 / 029


def _random_vectors(b_count, seed):
    rng = random.Random(seed)
    return {c: [rng.uniform(-5.0, 5.0) + 0.7 for _ in range(b_count)] for c in CELLS}


def test_rmse_identity_and_independent_recomputation_larger_b():
    b_count = 40
    rows = make_rows(_random_vectors(b_count, 2024), n=1000)
    out = run(rows)
    for s in out:
        errs = [
            r.estimate - HAND_TRUTH[s.policy]
            for r in sorted(rows, key=lambda r: r.replication_id)
            if (r.policy, r.estimator) == (s.policy, s.estimator)
        ]
        assert len(errs) == b_count
        bias = statistics.fmean(errs)
        var1 = statistics.variance(errs)  # ddof = 1
        rmse0 = math.sqrt(statistics.fmean([e * e for e in errs]))  # denominator B
        assert s.bias == pytest.approx(bias, rel=1e-10)
        assert s.empirical_variance == pytest.approx(var1, rel=1e-10)
        assert s.empirical_sd == pytest.approx(statistics.stdev(errs), rel=1e-10)
        assert s.rmse == pytest.approx(rmse0, rel=1e-10)
        # TEST-028 identity, nonzero bias
        assert abs(s.bias) > 0.1
        assert s.rmse**2 == pytest.approx(
            s.bias**2 + (b_count - 1) / b_count * s.empirical_variance, rel=1e-10
        )
        assert s.rmse > 0 and s.empirical_variance > 0


def test_rmse_is_not_sd_when_biased():
    s = run(make_rows(default_vectors()))[0]  # bias 1, sd sqrt7, rmse sqrt(17/3)
    assert s.rmse != pytest.approx(s.empirical_sd, rel=1e-3)
    assert s.rmse**2 == pytest.approx(s.bias**2 + (2 / 3) * s.empirical_variance, rel=1e-12)


def test_mcse_uses_replication_count_not_evaluation_rows():
    # n_eval = 2000 must not enter: B = 3 replications.
    out = run(make_rows(default_vectors(), n=2000))
    s = out[0]
    assert s.replications == 3 and s.n_eval == 2000
    assert s.mcse_bias == pytest.approx(math.sqrt(7.0) / math.sqrt(3.0), rel=1e-12)
    assert s.mcse_bias != pytest.approx(math.sqrt(7.0) / math.sqrt(2000.0), rel=1e-3)


# ---------------------------------------------------------------- ordering / pairing


def test_output_order_independent_of_input_and_truth_order():
    rows = []
    for scen in ("unequal", "balanced"):
        for n in (1000, 500):
            rows += make_rows(default_vectors(), scenario=scen, n=n)
    expected_order = [
        (s, n, p, e)
        for s in ("balanced", "unequal")
        for n in (500, 1000)
        for p in ("never", "always", "available")
        for e in ("ipw", "dr_full", "dr_reduced")
    ]
    ref = run(rows)
    assert [(s.logging_scenario, s.n_train, s.policy, s.estimator) for s in ref] == expected_order
    assert len(ref) == 36

    shuffled = list(rows)
    random.Random(7).shuffle(shuffled)
    assert run(shuffled, truths=list(reversed(TRUTHS))) == ref  # scrambled truth rows too
    assert run(iter(shuffled), truths=iter(TRUTHS)) == ref  # generic iterables


def test_cells_are_not_pooled_across_sizes():
    rows = make_rows(default_vectors(), n=500)
    vec2 = {c: [10 * x for x in v] for c, v in default_vectors().items()}
    rows += make_rows(vec2, n=1000)
    out = run(rows)
    assert out[0].bias == pytest.approx(1.0) and out[9].bias == pytest.approx(10.0)


# ---------------------------------------------------------------- TEST-030 truth join


def test_truths_are_exact_hand_values_per_policy():
    out = run(make_rows(default_vectors()))
    assert {s.policy: s.true_value for s in out} == {"never": 16.0, "always": 19.0, "available": 19.5}


def test_truth_conflicts_rejected():
    t = list(TRUTHS)
    with pytest.raises(SchemaError, match="truth table"):
        run(make_rows(default_vectors()), truths=[t[0], t[1], replace(t[2], policy="never")])
    with pytest.raises(SchemaError, match="truth table"):  # conflicting value
        run(make_rows(default_vectors()), truths=[t[0], replace(t[1], true_value=19.5), t[2]])
    with pytest.raises(SchemaError, match="truth table"):  # permuted policy IDs
        run(
            make_rows(default_vectors()),
            truths=[replace(t[0], policy="always"), replace(t[1], policy="never"), t[2]],
        )
    with pytest.raises(SchemaError, match="truth table"):  # missing row
        run(make_rows(default_vectors()), truths=t[:2])
    with pytest.raises(SchemaError, match="truth table"):  # extra/duplicate row
        run(make_rows(default_vectors()), truths=t + [t[0]])


def test_estimate_truth_conflicts_rejected():
    rows = make_rows(default_vectors())
    # policy "never" row carrying another policy's truth
    bad = [replace(rows[0], true_value=19.0, error=rows[0].estimate - 19.0,
                   squared_error=(rows[0].estimate - 19.0) ** 2)] + rows[1:]
    with pytest.raises(SchemaError, match="exact truth"):
        run(bad)
    # sample-style perturbed truth, otherwise internally consistent
    eps = 16.001
    bad = [replace(rows[0], true_value=eps, error=rows[0].estimate - eps,
                   squared_error=(rows[0].estimate - eps) ** 2)] + rows[1:]
    with pytest.raises(SchemaError, match="exact truth"):
        run(bad)
    # relabelled policy keeps old truth value
    with pytest.raises(SchemaError):
        run([replace(rows[0], policy="always")] + rows[1:])


# ---------------------------------------------------------------- malformed / incomplete


def test_duplicate_keys_rejected():
    rows = make_rows(default_vectors())
    with pytest.raises(SchemaError, match="duplicate primary key"):
        run(rows + [rows[0]])
    with pytest.raises(SchemaError, match="duplicate primary key"):  # conflicting values
        run(rows + [fix(rows[0], rows[0].estimate + 1.0)])


def test_incomplete_cells_rejected():
    rows = make_rows(default_vectors())
    last = max(r.replication_id for r in rows)
    one_cell_short = [
        r for r in rows
        if not (r.replication_id == last and (r.policy, r.estimator) == ("always", "dr_full"))
    ]
    with pytest.raises(SchemaError, match="partial"):
        run(one_cell_short)
    whole_cell_missing = [r for r in rows if (r.policy, r.estimator) != ("available", "dr_reduced")]
    with pytest.raises(SchemaError, match="lacks"):
        run(whole_cell_missing)
    gap = [r for r in rows if r.replication_id != 2]  # ids {1,3}, not 1..B
    with pytest.raises(SchemaError, match="partial"):
        run(gap)
    with pytest.raises(SchemaError, match="partial"):  # B = 1 cannot give variance
        run(make_rows({c: [1.0] for c in CELLS}))
    with pytest.raises(SchemaError, match="empty"):
        run([])


def test_unequal_b_across_runs_rejected():
    rows = make_rows(default_vectors(), n=500) + make_rows(
        {c: [1.0, 2.0, 3.0, 4.0] for c in CELLS}, n=1000
    )
    with pytest.raises(SchemaError, match="unequal replication counts"):
        run(rows)


def test_final_mode_requires_b_1000():
    with pytest.raises(SchemaError, match="B=1000"):
        run(make_rows(default_vectors()), final=True)


def test_inconsistent_or_invalid_rows_rejected():
    rows = make_rows(default_vectors())
    r0 = rows[0]
    cases = [
        ("inconsistent error", replace(r0, error=r0.error + 1.0)),
        ("inconsistent error", replace(r0, squared_error=r0.squared_error + 1.0)),
        ("non-finite", replace(r0, estimate=float("nan"), error=float("nan"),
                               squared_error=float("nan"))),
        ("non-finite", replace(r0, estimate=float("inf"), error=float("inf"),
                               squared_error=float("inf"))),
        ("non-finite", replace(r0, estimate=20, error=r0.error, squared_error=r0.squared_error)),
        ("n_train must equal", replace(r0, n_train=1000)),
        ("replication_id >= 1", replace(r0, replication_id=0)),
        ("wrong design", replace(r0, design_version="design_v0")),
        ("unknown logging_scenario", replace(r0, logging_scenario="other")),
        ("unknown policy", replace(r0, estimator="dm")),
        ("evaluation_split_id differs", replace(r0, evaluation_split_id="other-split")),
    ]
    for match, bad in cases:
        with pytest.raises(SchemaError, match=match):
            run([bad] + rows[1:])
    with pytest.raises(SchemaError, match="expected EstimateRecord"):
        run([vars(r0)] + rows[1:])


def test_mixed_experiment_ids_are_rejected():
    first = make_rows(default_vectors(), exp='first')
    second = make_rows(default_vectors(), exp='second')
    with pytest.raises(SchemaError, match='mixed experiment IDs'):
        run(first + second)
