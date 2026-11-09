"""Sensitivity of H2 to H5 to the placeholder trust scores and uncertainty ranges.

Declared in RESEARCH_DESIGN section 10 (entry of 2026-11-09, analysis A2) before it was run. The placeholder
values (scores 1.0 / 0.6 / 0.3, ranges 5 / 25 / 50%) are uncalibrated design choices (V-11). Here the study is
rerun with other values and the point estimates of the hypotheses are compared with the base run:

- score sets for measured / estimated / default: base 1.0 / 0.6 / 0.3, compressed 1.0 / 0.8 / 0.5, stretched
  1.0 / 0.4 / 0.1 (ranges at the placeholder);
- range sets: the placeholder ranges times k for k = 0.5, 2, 3, 5 (scores at the base).

H4 and H5 depend on the scores only through their order and are expected not to move; the run checks that.
Only point estimates are read, so the bootstrap is small (50 draws) and its verdicts are not used.
"""

from __future__ import annotations

import argparse
import json
from decimal import Decimal
from pathlib import Path

from ..trust import PLACEHOLDER_SCORES, PLACEHOLDER_UNCERTAINTY, TrustConfig
from . import analysis, asi, cases, outcomes, proxies

SCORE_SETS = {
    "base": PLACEHOLDER_SCORES,
    "compressed": {
        "measured": Decimal("1.0"),
        "estimated": Decimal("0.8"),
        "default": Decimal("0.5"),
    },
    "stretched": {
        "measured": Decimal("1.0"),
        "estimated": Decimal("0.4"),
        "default": Decimal("0.1"),
    },
}
RANGE_MULTIPLIERS = (Decimal("0.5"), Decimal("2"), Decimal("3"), Decimal("5"))
N_BOOT = 50


def configs() -> dict[str, TrustConfig]:
    """name -> config: the base, two other score sets, and four range multiples."""
    out = {name: TrustConfig(scores=dict(s)) for name, s in SCORE_SETS.items()}
    for k in RANGE_MULTIPLIERS:
        scaled = {c: v * k for c, v in PLACEHOLDER_UNCERTAINTY.items()}
        out[f"ranges x{k}"] = TrustConfig(uncertainty=scaled)
    return out


def extract(result: dict) -> dict:
    """The point estimates this analysis compares, from an `analysis.analyse` result."""
    t = result["tests"]

    def est(name: str) -> dict:
        return t.get(name, {}).get("estimate") or {}

    h2, h3, h4, h5 = est("H2"), est("H3"), est("H4"), est("H5")
    return {
        "H2_pooled_coverage": h2.get("pooled_coverage"),
        "H2_coverage_by_profile": h2.get("coverage_by_profile"),
        "H3_rho_pooled": h3.get("spearman_rho_pooled"),
        "H3_rho_within_random_mix": h3.get("spearman_rho_within_random_mix"),
        "H4_top1_kept": h4.get("p_top1_kept"),
        "H4_thin_lead_kept": h4.get("p_kept_thin_lead"),
        "H5_mean_reduction": h5.get("mean_error_reduction"),
        "H5_margin": h5.get("margin_over_best_alternative"),
    }


def run_round(case_frame, seed: int = 20261025) -> dict:
    valid = cases.validate(case_frame)
    with_proxies = proxies.add_proxies(valid.cases)
    out = {}
    for name, cfg in configs().items():
        data = outcomes.evaluate(with_proxies, cfg, seed=seed)
        out[name] = extract(analysis.analyse(data, n_boot=N_BOOT, seed=seed))
    return out


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        "--round",
        nargs=2,
        action="append",
        metavar=("LABEL", "PATH"),
        required=True,
        help="survey round label and its merged file or CSV folder; repeat for each round",
    )
    ap.add_argument("--max-employees", type=int, default=50)
    ap.add_argument("--seed", type=int, default=20261025)
    ap.add_argument("--out", default="outputs/sensitivity_trust.json")
    args = ap.parse_args(argv)

    result = {}
    for label, path in args.round:
        built = asi.build_cases(asi.read_any(path), args.max_employees, "lpg", label)
        result[label] = run_round(built.cases, args.seed)
        print(
            f"round {label}: {len(built.cases)} item records, {len(result[label])} configurations"
        )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, default=float), encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
