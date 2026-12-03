"""TEST-034: figures map a fixed synthetic summary fixture exactly (not study results)."""

import pytest

from adaptivehealth import figures
from adaptivehealth.config import ESTIMATOR_IDS
from adaptivehealth.policies import POLICY_IDS
from adaptivehealth.simulation import SchemaError

SIZES = (500, 1000, 2000)


def fixture():
    rows = []
    for i, policy in enumerate(POLICY_IDS):
        for j, estimator in enumerate(ESTIMATOR_IDS):
            for k, n in enumerate(SIZES):
                code = 100 * i + 10 * j + k + 1
                rows.append({"logging_scenario": "balanced", "n_eval": n, "policy": policy,
                             "estimator": estimator, "true_value": (16.0, 19.0, 19.5)[i],
                             "bias": (-1) ** k * code / 1000, "mcse_bias": code / 5000,
                             "empirical_sd": code / 100, "rmse": code / 90})
    return rows[::-1]  # input order must not matter


def series(axis, label):
    handles, labels = axis.get_legend_handles_labels()
    return handles[labels.index(label)]


def test_rmse_points_labels_and_units():
    rows = fixture()
    figure = figures.rmse_figure(rows)
    assert len(figure.axes) == 3
    assert figure.axes[0].get_ylabel() == "RMSE (minutes)"
    for axis, policy in zip(figure.axes, POLICY_IDS):
        assert axis.get_title() == figures.POLICY_LABELS[policy]
        assert [t.get_text() for t in axis.get_xticklabels()] == ["500", "1000", "2000"]
        for estimator in ESTIMATOR_IDS:
            want = [r["rmse"] for n in SIZES for r in rows
                    if (r["policy"], r["estimator"], r["n_eval"]) == (policy, estimator, n)]
            assert list(series(axis, figures.ESTIMATOR_LABELS[estimator]).get_ydata()) == want


def test_bias_points_error_bars_zero_line_and_mcse_label():
    rows = fixture()
    figure = figures.bias_figure(rows)
    assert figure.axes[0].get_ylabel() == "Bias (minutes)"
    text = " ".join(t.get_text() for t in figure.texts)
    assert "MCSE" in text and "95%" not in text and "not confidence intervals" in text
    for axis, policy in zip(figure.axes, POLICY_IDS):
        assert any(list(line.get_ydata()) == [0.0, 0.0] for line in axis.get_lines())
        for estimator in ESTIMATOR_IDS:
            container = series(axis, figures.ESTIMATOR_LABELS[estimator])
            cells = {r["n_eval"]: r for r in rows if (r["policy"], r["estimator"]) == (policy, estimator)}
            assert list(container.lines[0].get_ydata()) == [cells[n]["bias"] for n in SIZES]
            segments = container.lines[2][0].get_segments()
            for n, segment in zip(SIZES, segments):
                assert segment[0][1] == pytest.approx(cells[n]["bias"] - cells[n]["mcse_bias"], abs=1e-15)
                assert segment[1][1] == pytest.approx(cells[n]["bias"] + cells[n]["mcse_bias"], abs=1e-15)


@pytest.mark.parametrize("mutate", [lambda r: r[:-1], lambda r: r + [r[0]],
                                    lambda r: [{**r[0], "logging_scenario": "unequal"}, *r[1:]]])
def test_incomplete_duplicate_or_non_core_summaries_rejected(mutate):
    with pytest.raises(SchemaError):
        figures.rmse_figure(mutate(fixture()))


def test_table_lists_all_27_cells_and_module_has_no_logging_comparison():
    table = figures.markdown_table("fixture", fixture())
    assert sum(line.startswith(("| 500 ", "| 1000 ", "| 2000 ")) for line in table.splitlines()) == 27
    assert not any("logging_comparison" in name for name in dir(figures))
