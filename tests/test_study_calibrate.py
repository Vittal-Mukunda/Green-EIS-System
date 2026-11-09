"""Calibration transfer (study.calibrate), checked against hand-worked literals.

Ratio r = reference / proxy. Quantiles use numpy's linear rule: the q-quantile of n sorted values sits at
position q * (n - 1), interpolating between neighbours. For r = 1, 2, ..., 101 (n = 101) the 5th percentile
is at position 5 -> value 6 and the 95th at position 95 -> value 96.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from greeneis.study import asi, calibrate


def test_ratios_drop_missing_and_non_positive_proxies():
    frame = pd.DataFrame(
        {
            "item_id": ["a", "a", "a"],
            "quantity": [100.0, 100.0, 100.0],
            "q_estimated": [50.0, 200.0, np.nan],
            "q_default": [100.0, 0.0, 25.0],
        }
    )
    r = calibrate.ratios(frame)
    est = r[r["class"] == "estimated"]["r"].tolist()
    dflt = r[r["class"] == "default"]["r"].tolist()
    assert est == [2.0, 0.5]  # 100/50 and 100/200; the NaN proxy is left out
    assert dflt == [1.0, 4.0]  # 100/100 and 100/25; the zero proxy is left out


def test_fit_gives_the_5th_and_95th_percentile_of_the_ratio():
    r = pd.DataFrame({"item_id": "coal", "class": "estimated", "r": np.arange(1.0, 102.0)})
    assert calibrate.fit(r) == {("coal", "estimated"): (6.0, 96.0, 101)}


def test_wilson_interval_for_half_of_a_hundred_and_for_no_records():
    lo, hi = calibrate.wilson(50, 100)
    assert (lo, hi) == pytest.approx((0.4038, 0.5962), abs=1e-3)  # hand: 0.5 -/+ 0.0962
    assert all(np.isnan(v) for v in calibrate.wilson(0, 0))


def test_score_counts_calibrated_and_placeholder_coverage_by_hand():
    intervals = {("coal", "estimated"): (6.0, 96.0, 101)}
    # ten test records; inside [6, 96]: 6, 50, 96, 80, 7 -> 5 of 10; inside [0.75, 1.25]: 1.0, 1.2 -> 2 of 10
    r = [5.0, 6.0, 50.0, 96.0, 97.0, 1.0, 1.2, 300.0, 80.0, 7.0]
    test = pd.DataFrame({"item_id": "coal", "class": "estimated", "r": r})
    (cell,) = calibrate.score(intervals, test, min_n=5)
    assert cell["n_test"] == 10 and cell["n_fit"] == 101
    assert cell["coverage_calibrated"] == 0.5 and cell["coverage_placeholder"] == 0.2
    assert cell["verdict"] == "not transferred"  # 0.5 is outside [0.85, 0.95]
    (few,) = calibrate.score(intervals, test, min_n=11)
    assert few["verdict"] == "insufficient"


def test_a_coverage_of_ninety_percent_counts_as_transferred():
    intervals = {("lpg", "default"): (0.1, 10.0, 500)}
    r = [1.0] * 18 + [20.0, 30.0]  # 18 of 20 inside
    test = pd.DataFrame({"item_id": "lpg", "class": "default", "r": r})
    (cell,) = calibrate.score(intervals, test, min_n=20)
    assert cell["coverage_calibrated"] == 0.9 and cell["verdict"] == "transferred"


def test_the_whole_pipeline_on_six_hand_built_factories():
    # six factories in one state and sector, 10 persons each, electricity only, all paying Rs 8/kWh;
    # quantities 1000 ... 6000 kWh, so intensities are 100 ... 600 kWh per person.
    dsl = [str(100000 + i) for i in range(6)]
    qty = [1000.0, 2000.0, 3000.0, 4000.0, 5000.0, 6000.0]
    a = pd.DataFrame(
        {
            "dsl": dsl,
            "scheme": 1,
            "nic5": "17111",
            "state": "24",
            "sector": 2,
            "status": 1,
            "costop": 0.0,
            "mult": 1.0,
        }
    )
    e = pd.DataFrame({"dsl": dsl, "sl": 10, "persons": 10.0})
    h = pd.DataFrame(
        {
            "dsl": dsl,
            "sl": 1,
            "item": "9990500",
            "unit": 28,
            "qty": qty,
            "value": [8.0 * q for q in qty],
            "rate": 8.0,
        }
    )
    blocks = asi.Blocks(a=a, e=e, h=h)
    result = calibrate.run(blocks, blocks, "fit", "test")
    cells = {(c["item"], c["class"]): c for c in result["cells"]}
    est = cells[("grid_electricity", "estimated")]
    # typical price is Rs 8 for everyone, so the Estimated proxy is exact: r = 1 for all six
    assert (est["r05"], est["r95"], est["coverage_calibrated"]) == (1.0, 1.0, 1.0)
    dflt = cells[("grid_electricity", "default")]
    # Default proxy = median intensity of the other five x 10 persons = 4000, 4000, 4000, 3000, 3000, 3000,
    # so r = 1000/4000, 2000/4000, 3000/4000, 4000/3000, 5000/3000, 6000/3000
    #       = 0.25, 0.5, 0.75, 1.3333, 1.6667, 2.0.
    # 5th percentile at position 0.25: 0.25 + 0.25 * (0.5 - 0.25) = 0.3125
    # 95th percentile at position 4.75: 1.6667 + 0.75 * (2.0 - 1.6667) = 1.91667
    assert dflt["r05"] == pytest.approx(0.3125) and dflt["r95"] == pytest.approx(1.9166667)
    assert est["test_year_r05"] == 1.0 and est["test_year_r95"] == 1.0
    # fitted and tested on the same six records here, so the test year's own percentiles equal the fitted ones
    assert dflt["test_year_r05"] == pytest.approx(0.3125)
    assert dflt["test_year_r95"] == pytest.approx(1.9166667)
    assert dflt["coverage_calibrated"] == pytest.approx(4 / 6)  # 0.25 and 2.0 fall outside
    assert dflt["coverage_placeholder"] == pytest.approx(
        3 / 6
    )  # inside [0.5, 1.5]: 0.5, 0.75, 1.3333
    assert dflt["verdict"] == "insufficient" and dflt["n_test"] == 6


def _ratio_frame(clusters, values, item="coal", cls="estimated"):
    rows = [(item, cls, c, v) for c, vs in zip(clusters, values, strict=True) for v in vs]
    return pd.DataFrame(rows, columns=["item_id", "class", "cluster", "r"])


def test_ratios_keep_the_cluster_label():
    frame = pd.DataFrame(
        {
            "item_id": ["a", "a"],
            "cluster": ["01-x", "02-x"],
            "quantity": [100.0, 100.0],
            "q_estimated": [50.0, 200.0],
            "q_default": [100.0, 25.0],
        }
    )
    r = calibrate.ratios(frame)
    assert r[r["class"] == "estimated"]["cluster"].tolist() == ["01-x", "02-x"]


def test_cluster_bootstrap_is_exact_when_every_cluster_looks_the_same():
    # two fitting clusters, each holding r = 1 .. 101: every draw of two clusters is 1 .. 101 twice, whose 5th
    # and 95th percentiles are 6 and 96 (linear rule, n = 202: positions 10.05 and 190.95, values 6 and 96).
    # two test clusters, each holding the ten ratios of the score() test above: 5 of 10 inside [6, 96] -> 0.5
    fit_r = _ratio_frame(["a", "b"], [np.arange(1.0, 102.0)] * 2)
    ten = [5.0, 6.0, 50.0, 96.0, 97.0, 1.0, 1.2, 300.0, 80.0, 7.0]
    test_r = _ratio_frame(["c", "d"], [ten, ten])
    out = calibrate.bootstrap_cell(fit_r, test_r, "coal", "estimated", n_boot=40, seed=3)
    assert out["coverage_boot_ci95"] == [0.5, 0.5]
    assert out["share_draws_in_band"] == 0.0  # 0.5 is outside [0.85, 0.95]
    assert out["n_clusters_fit"] == 2 and out["n_clusters_test"] == 2
