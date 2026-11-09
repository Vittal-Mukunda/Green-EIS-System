"""The multi-input check of H3 and the size of the thin-lead group of H4, for every round.

Declared in RESEARCH_DESIGN section 10 (entry of 2026-11-09, analysis B1) before it was run. Exploratory,
not a pre-specified hypothesis. H3's pooled correlation between the trust index and the total error is
mostly structural because about nine in ten factories have a single input. Among factories with two or more
inputs, within the `random_mix` profile (where the class mix varies by unit), this reports Spearman's rho of
the trust index with the absolute total error (expected negative) next to that of the naive predictor "share
of emissions from Default inputs" (expected positive), each with a state-level cluster-bootstrap interval.
For H4 it reports how many factories (two or more inputs, `bills_only`) have a thin lead (under 10
percentage points between the two largest sources) and how often the top source is kept among them and
among the others.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from . import asi, cases, outcomes, proxies

THIN_LEAD = outcomes.THIN_LEAD


def _rho(x: pd.Series, y: pd.Series) -> float:
    return float(spearmanr(x, y).statistic)


def _boot_rho(df: pd.DataFrame, x: str, y: str, n_boot: int, seed: int) -> list[float]:
    groups = [g[[x, y]].to_numpy() for _, g in df.groupby("cluster")]
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n_boot):
        sample = np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))])
        out.append(float(spearmanr(sample[:, 0], sample[:, 1]).statistic))
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]


def summarise(profiles: pd.DataFrame, n_boot: int = 0, seed: int = 20261025) -> dict:
    """`profiles` is `outcomes.evaluate(...).profiles`."""
    multi = profiles[profiles["n_items"] >= 2]
    rm = multi[multi["profile"] == "random_mix"]
    out = {
        "random_mix_units": int(len(rm)),
        "rho_trust_index": _rho(rm["trust_index"], rm["abs_error"]),
        "rho_default_share": _rho(rm["default_share_deg"], rm["abs_error"]),
    }
    if n_boot:
        out["rho_trust_index_ci95"] = _boot_rho(rm, "trust_index", "abs_error", n_boot, seed)
        out["rho_default_share_ci95"] = _boot_rho(
            rm, "default_share_deg", "abs_error", n_boot, seed
        )
    bo = multi[multi["profile"] == "bills_only"].dropna(subset=["top1_match", "lead_gap_ref"])
    thin = bo[bo["lead_gap_ref"] < THIN_LEAD]
    thick = bo[bo["lead_gap_ref"] >= THIN_LEAD]
    out.update(
        {
            "bills_only_units": int(len(bo)),
            "thin_lead_units": int(len(thin)),
            "thin_lead_kept": float(thin["top1_match"].mean()) if len(thin) else float("nan"),
            "thick_lead_units": int(len(thick)),
            "thick_lead_kept": float(thick["top1_match"].mean()) if len(thick) else float("nan"),
        }
    )
    return out


def run_round(case_frame: pd.DataFrame, n_boot: int, seed: int = 20261025) -> dict:
    valid = cases.validate(case_frame)
    data = outcomes.evaluate(proxies.add_proxies(valid.cases), seed=seed)
    return summarise(data.profiles, n_boot, seed)


def main(argv: list[str] | None = None) -> None:
    fmt = argparse.RawDescriptionHelpFormatter
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=fmt)
    ap.add_argument("--round", nargs=2, action="append", metavar=("LABEL", "PATH"), required=True)
    ap.add_argument("--max-employees", type=int, default=50)
    ap.add_argument("--boot", type=int, default=1000)
    ap.add_argument("--out", default="outputs/multi_item_h3_h4.json")
    args = ap.parse_args(argv)
    result = {}
    for label, path in args.round:
        built = asi.build_cases(asi.read_any(path), args.max_employees, "lpg", label)
        result[label] = run_round(built.cases, args.boot)
        r = result[label]
        print(
            f"{label}: {r['random_mix_units']} multi-input units; rho(T) {r['rho_trust_index']:.3f}, "
            f"rho(default share) {r['rho_default_share']:.3f}; thin lead {r['thin_lead_units']} "
            f"units (kept {r['thin_lead_kept']:.3f}), thick {r['thick_lead_units']} "
            f"(kept {r['thick_lead_kept']:.3f})"
        )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, default=float), encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
