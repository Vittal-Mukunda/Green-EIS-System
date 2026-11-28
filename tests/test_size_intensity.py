"""Study S (emission intensity by factory size), on tiny hand-built inputs.

Hand-worked literals:
- 1,000 kWh of grid electricity at 0.727 tCO2/MWh is 0.727 tCO2e; with output of Rs 1 crore the intensity is
  0.727 t per crore. Spend 900 tracked and 100 on petrol/diesel/oil: untracked share 100 / 1,000 = 0.10.
- Ratios: in industry A small factories have intensity 4 and large 1, medium 2; in industry B small 8 and
  large 2. Each class is a constant multiple of large within its industry, so the fixed-effects ratios are
  exactly 4 (small) and 2 (medium).
- Headroom: one industry of ten factories with output Rs 1 crore and intensities 1 to 10 (emissions 1 to 10 t,
  total 55). Median 5.5; excess 0.5 + 1.5 + 2.5 + 3.5 + 4.5 = 12.5 t, a share 12.5 / 55 = 0.22727 of all
  emissions. Factories 1-5 are small (no excess), 6-10 large: excess share 12.5 / 40 = 0.3125.
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest

from greeneis.study import asi
from greeneis.study import size_intensity as si


@pytest.mark.parametrize(
    "persons, cls, band",
    [
        (1, "small", "1-50"),
        (50, "small", "1-50"),
        (51, "medium", "51-100"),
        (100, "medium", "51-100"),
        (101, "medium", "101-249"),
        (249, "medium", "101-249"),
        (250, "large", "250-999"),
        (999, "large", "250-999"),
        (1000, "large", "1000+"),
    ],
)
def test_size_classes_and_bands_follow_the_declared_cut_points(persons, cls, band):
    assert si.size_class(persons) == cls and si.size_band(persons) == band


def _blocks() -> asi.Blocks:
    a = pd.DataFrame(
        {
            "dsl": ["1", "2", "3"],
            "nic5": ["13111", "13111", "99000"],
            "state": ["29", "29", "29"],
            "status": [1, 1, 1],
            "mult": [1.0, 2.0, 1.0],
        }
    )
    e = pd.DataFrame({"dsl": ["1", "2", "3"], "sl": [10, 10, 10], "persons": [20, 300, 5]})
    h = pd.DataFrame(
        {
            "dsl": ["1", "1", "2", "3"],
            "sl": [1, 2, 1, 1],
            "item": ["9990500", "9990600", "9990600", "9990500"],
            "unit": [28, 0, 0, 28],
            "qty": [1000.0, 0.0, 0.0, 1000.0],
            "value": [900.0, 100.0, 500.0, 900.0],
            "rate": [0.9, 0.0, 0.0, 0.9],
        }
    )
    j = pd.DataFrame(
        {
            "dsl": ["1", "1", "2", "3"],
            "sl": [1, 2, 1, 1],
            "item": ["1", "9995000", "1", "1"],
            "exval": [1e7, 1e7, 5e7, 1e7],
        }
    )
    return asi.Blocks(a=a, e=e, h=h, j=j)


def test_the_factory_table_converts_reported_electricity_and_keeps_only_aggregable_factories():
    df, log = si.factory_table(_blocks(), "2023-24")
    # factory 2 has no tracked input; factory 3 has an unusable industry code
    assert list(df["employees"]) == [20]
    row = df.iloc[0]
    assert row["co2e"] == pytest.approx(0.727)
    assert row["intensity"] == pytest.approx(0.727)  # the printed total row is not added to output
    assert row["spend_untracked"] / (
        row["spend_tracked"] + row["spend_untracked"]
    ) == pytest.approx(0.10)
    assert row["class"] == "small" and row["band"] == "1-50"
    assert log["with a tracked input (population)"] == 1


def _ratio_frame() -> pd.DataFrame:
    rows = [
        ("A", "small", 4.0, "s1"),
        ("A", "small", 4.0, "s2"),
        ("A", "medium", 2.0, "s1"),
        ("A", "large", 1.0, "s2"),
        ("A", "large", 1.0, "s1"),
        ("B", "small", 8.0, "s2"),
        ("B", "large", 2.0, "s1"),
        ("B", "large", 2.0, "s2"),  # an uneven industry mix, so the raw gap differs from 4
    ]
    df = pd.DataFrame(rows, columns=["sector", "class", "intensity", "state"])
    df["ln_i"] = np.log(df["intensity"])
    df["mult"] = 1.0
    return df


def test_the_industry_adjusted_ratios_are_exact_when_each_class_is_a_constant_multiple():
    r = si.class_ratios(_ratio_frame())
    assert r["small_vs_large"] == pytest.approx(4.0)
    assert r["medium_vs_large"] == pytest.approx(2.0)


def test_the_raw_pooled_gap_is_not_what_is_reported():
    # Without industry adjustment small/large is exp(7/3 ln 2 - 1/2 ln 2) = 2 ** (11/6), about 3.56, not 4.
    df = _ratio_frame()
    raw = math.exp(
        df.loc[df["class"] == "small", "ln_i"].mean()
        - df.loc[df["class"] == "large", "ln_i"].mean()
    )
    assert raw == pytest.approx(2 ** (11 / 6))
    assert si.class_ratios(df)["small_vs_large"] == pytest.approx(4.0)


def test_the_bootstrap_interval_contains_the_exact_ratio_and_gives_a_verdict():
    out = si.bootstrap_ratios(_ratio_frame(), draws=50)
    assert out["small_vs_large"]["ratio"] == pytest.approx(4.0)
    lo, hi = out["small_vs_large"]["ci95"]
    assert lo == pytest.approx(4.0) and hi == pytest.approx(4.0)
    assert out["verdict"] == "supported"


def test_headroom_against_the_industry_median():
    df = pd.DataFrame(
        {
            "sector": ["A"] * 10,
            "class": ["small"] * 5 + ["large"] * 5,
            "intensity": [float(i) for i in range(1, 11)],
            "co2e": [float(i) for i in range(1, 11)],
            "output": [1e7] * 10,
        }
    )
    out = si.headroom(df, 0.5)
    assert out["excess_share_all"] == pytest.approx(12.5 / 55)
    by = {r["class"]: r for r in out["by_class"]}
    assert by["small"]["excess_share_of_emissions"] == 0.0
    assert by["large"]["excess_share_of_emissions"] == pytest.approx(0.3125)
    assert by["large"]["share_above_benchmark"] == 1.0
    assert si.headroom(df.iloc[:9], 0.5)["factories"] == 0  # fewer than ten: no benchmark
