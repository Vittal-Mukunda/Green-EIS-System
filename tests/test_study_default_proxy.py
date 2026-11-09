"""Alternative Default scales (study.default_proxy) against hand-worked literals.

Six factories, one sector and state, electricity only, quantities 1000, 2000, ..., 6000 kWh, 10 persons
each. Persons-based Default (median intensity of the other five x 10): 4000, 4000, 4000, 3000, 3000, 3000, so
the relative errors (proxy - reference) / reference are 3, 1, 1/3, -1/4, -2/5, -1/2 and the absolute errors
sorted are 0.25, 0.3333, 0.4, 0.5, 1, 3. Median = (0.4 + 0.5) / 2 = 0.45; the 90th percentile sits at
position 0.9 x 5 = 4.5, halfway between 1 and 3, so it is 2.0. With output = 100 x quantity, intensity per
rupee is 0.01 for every factory and the proxy equals the reference, so the error is 0.
"""

from __future__ import annotations

import pandas as pd
import pytest

from greeneis.study import default_proxy as dp

Q = [1000.0, 2000.0, 3000.0, 4000.0, 5000.0, 6000.0]


def six_factories():
    return pd.DataFrame(
        {
            "unit_id": [f"u{i}" for i in range(6)],
            "item_id": "grid_electricity",
            "quantity": Q,
            "value_inr": [8.0 * q for q in Q],
            "scale": 10.0,
            "sector": "NIC17",
            "price_group": "s-y",
            "cluster": "s-y",
            "synthetic": False,
            "output_value": [100.0 * q for q in Q],
            "fixed_assets": [50.0 * q for q in Q],
        }
    )


def test_common_set_keeps_only_factories_with_all_three_scales_positive():
    df = pd.DataFrame(
        {
            "unit_id": ["u1", "u2", "u3", "u4"],
            "scale": [5.0, 5.0, 5.0, 0.0],
            "output_value": [100.0, float("nan"), 100.0, 100.0],
            "fixed_assets": [50.0, 50.0, 0.0, 50.0],
        }
    )
    assert dp.common_set(df)["unit_id"].tolist() == ["u1"]


def test_with_scale_swaps_the_scale_column_and_leaves_persons_alone():
    df = six_factories()
    assert dp.with_scale(df, "persons")["scale"].tolist() == [10.0] * 6
    assert dp.with_scale(df, "output")["scale"].tolist() == [100.0 * q for q in Q]
    assert dp.with_scale(df, "assets")["scale"].tolist() == [50.0 * q for q in Q]
    assert df["scale"].tolist() == [10.0] * 6  # the input is not changed


def test_default_error_by_persons_matches_the_hand_calculation():
    e = dp.default_errors(six_factories(), "persons")["grid_electricity"]
    assert e["n"] == 6
    assert e["median_abs"] == pytest.approx(0.45) and e["q90_abs"] == pytest.approx(2.0)


def test_a_scale_proportional_to_the_quantity_gives_zero_error():
    e = dp.default_errors(six_factories(), "output")["grid_electricity"]
    assert e["median_abs"] == pytest.approx(0.0) and e["q90_abs"] == pytest.approx(0.0)


def errors(elec, coal, lpg):
    return {
        "grid_electricity": {"median_abs": elec},
        "coal": {"median_abs": coal},
        "lpg": {"median_abs": lpg},
    }


def test_an_alternative_replaces_persons_only_if_its_mean_is_at_most_nine_tenths():
    persons = errors(0.74, 0.77, 0.87)  # mean 0.79333
    # output 0.5 / 0.6 / 0.7 -> mean 0.6, ratio 0.756: wins
    # assets 0.7 / 0.7 / 0.8 -> mean 0.73333, ratio 0.924: does not
    winner, means = dp.select_winner(
        {"persons": persons, "output": errors(0.5, 0.6, 0.7), "assets": errors(0.7, 0.7, 0.8)}
    )
    assert winner == "output"
    assert means["persons"] == pytest.approx(0.793333, abs=1e-5) and means[
        "output"
    ] == pytest.approx(0.6)
    # output 0.75 each -> ratio 0.945: persons stays
    winner, _ = dp.select_winner(
        {"persons": persons, "output": errors(0.75, 0.75, 0.75), "assets": persons}
    )
    assert winner == "persons"


def test_when_both_alternatives_qualify_the_lower_mean_wins():
    persons = errors(0.8, 0.8, 0.8)
    winner, _ = dp.select_winner(
        {"persons": persons, "output": errors(0.6, 0.6, 0.6), "assets": errors(0.5, 0.5, 0.5)}
    )
    assert winner == "assets"
