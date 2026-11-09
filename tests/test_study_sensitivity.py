"""The sensitivity configurations (study.sensitivity) against hand-written literals.

The placeholder ranges are 5 / 25 / 50% for measured / estimated / default. Times k they become, by hand:
k = 0.5 -> 2.5 / 12.5 / 25%; k = 2 -> 10 / 50 / 100%; k = 3 -> 15 / 75 / 150%; k = 5 -> 25 / 125 / 250%.
"""

from __future__ import annotations

from decimal import Decimal

from greeneis.study import sensitivity


def pct(cfg, cls):
    return cfg.uncertainty[cls] * 100


def test_there_are_seven_configurations_with_the_declared_names():
    assert list(sensitivity.configs()) == [
        "base",
        "compressed",
        "stretched",
        "ranges x0.5",
        "ranges x2",
        "ranges x3",
        "ranges x5",
    ]


def test_score_sets_are_the_declared_ones_and_keep_the_placeholder_ranges():
    c = sensitivity.configs()
    assert [c["base"].scores[k] for k in ("measured", "estimated", "default")] == [
        Decimal("1.0"),
        Decimal("0.6"),
        Decimal("0.3"),
    ]
    assert [c["compressed"].scores[k] for k in ("measured", "estimated", "default")] == [
        Decimal("1.0"),
        Decimal("0.8"),
        Decimal("0.5"),
    ]
    assert [c["stretched"].scores[k] for k in ("measured", "estimated", "default")] == [
        Decimal("1.0"),
        Decimal("0.4"),
        Decimal("0.1"),
    ]
    for name in ("base", "compressed", "stretched"):
        assert [pct(c[name], k) for k in ("measured", "estimated", "default")] == [5, 25, 50]


def test_range_multiples_scale_all_three_ranges_and_leave_the_scores_alone():
    c = sensitivity.configs()
    expected = {
        "ranges x0.5": (Decimal("2.5"), Decimal("12.5"), Decimal("25")),
        "ranges x2": (Decimal("10"), Decimal("50"), Decimal("100")),
        "ranges x3": (Decimal("15"), Decimal("75"), Decimal("150")),
        "ranges x5": (Decimal("25"), Decimal("125"), Decimal("250")),
    }
    for name, (m, e, d) in expected.items():
        cfg = c[name]
        assert (pct(cfg, "measured"), pct(cfg, "estimated"), pct(cfg, "default")) == (m, e, d)
        assert cfg.scores == c["base"].scores


def test_extract_reads_the_point_estimates_and_tolerates_a_missing_test():
    result = {
        "tests": {
            "H2": {"estimate": {"pooled_coverage": 0.78, "coverage_by_profile": {"minimal": 0.32}}},
            "H3": {
                "estimate": {"spearman_rho_pooled": -0.97, "spearman_rho_within_random_mix": -0.92}
            },
            "H4": {"estimate": {"p_top1_kept": 0.967, "p_kept_thin_lead": 0.67}},
            "H5": {"estimate": None},
        }
    }
    out = sensitivity.extract(result)
    assert out["H2_pooled_coverage"] == 0.78 and out["H2_coverage_by_profile"] == {"minimal": 0.32}
    assert out["H3_rho_pooled"] == -0.97 and out["H3_rho_within_random_mix"] == -0.92
    assert out["H4_top1_kept"] == 0.967 and out["H4_thin_lead_kept"] == 0.67
    assert out["H5_margin"] is None and out["H5_mean_reduction"] is None
