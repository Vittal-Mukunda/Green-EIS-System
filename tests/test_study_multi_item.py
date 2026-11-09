"""The multi-input summary (study.multi_item) against hand-built rows.

random_mix rows with two or more inputs: trust index 0.9, 0.7, 0.5, 0.3 against absolute errors 0.0, 0.1,
0.2, 0.4 fall in exactly reversed order (Spearman rho = -1); default share 0.0, 0.2, 0.5, 0.9 rise with the
error (rho = +1). A single-input unit is ignored. bills_only rows: leads 0.05, 0.08 (thin, under 0.10) and
0.2, 0.5 (thick); the top source is kept in 1 of the 2 thin ones and in both thick ones.
"""

from __future__ import annotations

import pandas as pd
import pytest

from greeneis.study import multi_item


def frame():
    rows = []
    trust, error, share = [0.9, 0.7, 0.5, 0.3], [0.0, 0.1, 0.2, 0.4], [0.0, 0.2, 0.5, 0.9]
    for i, (t, e, d) in enumerate(zip(trust, error, share, strict=True)):
        rows.append(
            {
                "cluster": f"c{i % 2}",
                "profile": "random_mix",
                "n_items": 2,
                "trust_index": t,
                "abs_error": e,
                "default_share_deg": d,
                "top1_match": 1.0,
                "lead_gap_ref": 0.3,
            }
        )
    rows.append(  # a single-input unit: ignored by both parts
        {
            "cluster": "c0",
            "profile": "random_mix",
            "n_items": 1,
            "trust_index": 0.3,
            "abs_error": 0.0,
            "default_share_deg": 1.0,
            "top1_match": float("nan"),
            "lead_gap_ref": float("nan"),
        }
    )
    for lead, kept in [(0.05, 1.0), (0.08, 0.0), (0.2, 1.0), (0.5, 1.0)]:
        rows.append(
            {
                "cluster": "c0",
                "profile": "bills_only",
                "n_items": 2,
                "trust_index": 0.8,
                "abs_error": 0.0,
                "default_share_deg": 0.0,
                "top1_match": kept,
                "lead_gap_ref": lead,
            }
        )
    return pd.DataFrame(rows)


def test_rho_of_the_trust_index_and_of_the_default_share():
    out = multi_item.summarise(frame())
    assert out["random_mix_units"] == 4
    assert out["rho_trust_index"] == pytest.approx(-1.0)
    assert out["rho_default_share"] == pytest.approx(1.0)


def test_thin_and_thick_lead_groups_and_how_often_the_top_source_is_kept():
    out = multi_item.summarise(frame())
    assert out["bills_only_units"] == 4
    assert out["thin_lead_units"] == 2 and out["thin_lead_kept"] == pytest.approx(0.5)
    assert out["thick_lead_units"] == 2 and out["thick_lead_kept"] == pytest.approx(1.0)


def test_cluster_bootstrap_interval_of_a_perfect_rank_relation_is_exact():
    out = multi_item.summarise(frame(), n_boot=30, seed=1)
    assert out["rho_trust_index_ci95"] == pytest.approx([-1.0, -1.0])
    assert out["rho_default_share_ci95"] == pytest.approx([1.0, 1.0])
