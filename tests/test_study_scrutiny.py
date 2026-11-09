"""The scrutiny diagnostics (study.scrutiny) against a hand-built set of ten electricity records.

One state; quantities 100, 200, ..., 900 and 1050 kWh (nine of ten are multiples of 100); rates (Rs per
kWh) 1, 1, 1, 1, 1, 1, 1, 3, 10, 0.1. The state's median rate is 1, so the ratios to it are 1 (seven times),
3, 10 and 0.1:
- outside 0.5 to 2 ("extreme"): the records with ratio 3, 10 and 0.1 -> 3 of 10 = 0.3
- outside 0.25 to 4 ("wide"): 10 and 0.1 -> 2 of 10 = 0.2
- the modal rate (1.00) is shared by 7 of 10 records -> 0.7
- the first record prints a rate of 2.0 against a true 1.0 -> 1 of 10 = 0.1 mismatch
- proxy ratios r: extreme records 5.0, 0.05, 1.0; other records six times 1.0 and once 2.0; interval
  (0.8, 1.2) -> coverage extreme 1/3, other 6/7; stress at q = 0.1:
  (0.7 x 6/7 + 0.4 x 1/3) / 1.1 = (0.6 + 0.13333) / 1.1 = 2/3
"""

from __future__ import annotations

import math

import pandas as pd
import pytest

from greeneis.study import scrutiny

QUANTITY = [100.0, 200.0, 300.0, 400.0, 500.0, 600.0, 700.0, 800.0, 900.0, 1050.0]
RATE = [1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 3.0, 10.0, 0.1]


def electricity_frame():
    printed = list(RATE)
    printed[0] = 2.0
    return pd.DataFrame(
        {
            "quantity": QUANTITY,
            "value_inr": [r * q for r, q in zip(RATE, QUANTITY, strict=True)],
            "price_group": "s",
            "reported_rate": printed,
            "unit_factor": 1.0,
            "r_est": [1.0] * 6 + [2.0, 5.0, 0.05, 1.0],
        }
    )


def test_shares_of_extreme_rates_heaping_roundness_and_printed_rate_mismatch():
    d = scrutiny.fuel_diagnostics(
        electricity_frame(), "grid_electricity", None, min_state_records=5
    )
    assert d["n"] == 10
    assert d["extreme_share"] == pytest.approx(0.3) and d["outside_wide_share"] == pytest.approx(
        0.2
    )
    assert d["modal_rate_share_median"] == pytest.approx(0.7)
    assert d["modal_rate_share_max"] == pytest.approx(0.7)
    assert d["modal_rate_flag"] is True  # 0.7 is above the 10% flag
    assert d["round_quantity_share"] == pytest.approx(0.9)
    assert d["printed_rate_mismatch_share"] == pytest.approx(0.1)
    assert "coverage_extreme" not in d  # no interval given


def test_states_with_too_few_records_are_not_scored_for_heaping():
    d = scrutiny.fuel_diagnostics(
        electricity_frame(), "grid_electricity", None, min_state_records=20
    )
    assert d["states_with_enough_records"] == 0 and math.isnan(d["modal_rate_share_median"])
    assert d["modal_rate_flag"] is False  # nan compares false


def test_coverage_for_extreme_and_other_records_and_the_stress_coverage():
    frame = electricity_frame()
    d = scrutiny.fuel_diagnostics(frame, "grid_electricity", (0.8, 1.2), min_state_records=5)
    assert d["coverage_extreme"] == pytest.approx(1 / 3) and d["coverage_other"] == pytest.approx(
        6 / 7
    )
    assert d["stress_coverage"]["q=10%"] == pytest.approx(2 / 3)
    # q = 2% and 5%: (0.6 + 0.32 x 1/3) / 1.02 and (0.6 + 0.35 x 1/3) / 1.05
    assert d["stress_coverage"]["q=2%"] == pytest.approx((0.6 + 0.32 / 3) / 1.02)
    assert d["stress_coverage"]["q=5%"] == pytest.approx((0.6 + 0.35 / 3) / 1.05)


def test_stress_coverage_formula_by_hand():
    # p = 0.2 extreme with coverage 0, others coverage 1: (0.8 x 1 + (0.2 + 0.1) x 0) / 1.1
    assert scrutiny.stress_coverage(0.2, 1.0, 0.0, 0.1) == pytest.approx(0.8 / 1.1)
    assert scrutiny.stress_coverage(0.2, 1.0, 0.0, 0.0) == pytest.approx(0.8)


def test_coal_roundness_is_whole_tonnes_and_the_printed_rate_is_per_tonne():
    # coal in kg: 1,000 kg (one tonne) and 2,500 kg; value Rs 8,000 and 20,000 -> Rs 8 per kg and
    # Rs 8,000 per tonne
    df = pd.DataFrame(
        {
            "quantity": [1000.0, 2500.0],
            "value_inr": [8000.0, 20000.0],
            "price_group": "s",
            "reported_rate": [8000.0, 8000.0],
            "unit_factor": 1000.0,
            "r_est": [1.0, 1.0],
        }
    )
    d = scrutiny.fuel_diagnostics(df, "coal", None, min_state_records=1)
    assert d["round_quantity_share"] == 0.5  # 1 of 2 is a whole number of tonnes
    assert d["printed_rate_mismatch_share"] == 0.0
