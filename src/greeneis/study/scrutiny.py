"""Diagnostics on ASI scrutiny: could editing have thinned the tails of the errors we measure?

Declared in RESEARCH_DESIGN section 10 (entry of 2026-11-09, analysis A3) before it was run. Descriptive
only, no hypothesis test. The ASI manual makes the scrutinising officer justify unusually high or low rates,
and the rate per unit is auto-transferred for electricity and coal. If scrutiny forced rates into a narrow
band, or filled quantities from a standard rate, the Estimated proxy (spend over a typical price) would look
better than it is. For each fuel line the diagnostics report:

(a) the share of records whose rate (value / quantity) is outside 0.5 to 2 times its state's median rate
    ("extreme"), and outside 0.25 to 4;
(b) heaping: for states with enough records, the share of records sharing the state's modal rate (rounded to
    Rs 0.01), as a median over states and the largest share. Flag: median above 10% or any state above 25%;
(c) roundness: the share of quantities that are exact multiples of 100 (kWh, kg) or, for coal, whole tonnes;
(d) the share where the printed rate differs from value / quantity by more than 1%;
(e) the coverage of the 2023-24 Estimated range for extreme and for other records, and a stress coverage if
    editing had removed a further share q of records with the extreme records' coverage:
    [(1 - p) c_n + (p + q) c_e] / (1 + q), with p the extreme share, c_n and c_e the coverages of the
    other and the extreme records.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import asi, calibrate, cases, proxies

EXTREME = (0.5, 2.0)
WIDE = (0.25, 4.0)
MIN_STATE_RECORDS = 20
MODAL_MEDIAN_FLAG = 0.10
MODAL_MAX_FLAG = 0.25
STRESS_Q = (0.02, 0.05, 0.10)
ROUND_MULTIPLE = {"grid_electricity": 100.0, "lpg": 100.0, "natural_gas": 100.0, "coal": 1000.0}


def stress_coverage(p: float, c_n: float, c_e: float, q: float) -> float:
    """Coverage if a further share q of records with the extreme records' coverage had been edited away."""
    return ((1 - p) * c_n + (p + q) * c_e) / (1 + q)


def _share(mask: pd.Series | np.ndarray) -> float:
    return float(np.mean(mask)) if len(mask) else float("nan")


def fuel_diagnostics(
    df: pd.DataFrame,
    item: str,
    interval: tuple[float, float] | None,
    min_state_records: int = MIN_STATE_RECORDS,
) -> dict:
    """Diagnostics (a) to (e) for one fuel line. `df` has quantity (canonical unit), value_inr, price_group,
    reported_rate, unit_factor and r_est (reference / Estimated proxy; NaN when the proxy was not formed)."""
    rate = df["value_inr"] / df["quantity"]
    median = rate.groupby(df["price_group"]).transform("median")
    ratio = rate / median
    extreme = (ratio < EXTREME[0]) | (ratio > EXTREME[1])
    wide = (ratio < WIDE[0]) | (ratio > WIDE[1])

    rounded = rate.round(2)
    shares = []
    for _, g in rounded.groupby(df["price_group"]):
        if len(g) >= min_state_records:
            shares.append(float(g.value_counts().iloc[0] / len(g)))
    median_share = float(np.median(shares)) if shares else float("nan")
    max_share = float(max(shares)) if shares else float("nan")

    multiple = ROUND_MULTIPLE[item]
    k = df["quantity"] / multiple
    roundness = _share(np.abs(k - np.round(k)) < 1e-9)

    per_reported_unit = df["value_inr"] / (df["quantity"] / df["unit_factor"])
    mismatch = _share(
        np.abs(df["reported_rate"] - per_reported_unit) > 0.01 * df["reported_rate"].abs()
    )

    out = {
        "n": int(len(df)),
        "extreme_share": _share(extreme),
        "outside_wide_share": _share(wide),
        "states_with_enough_records": len(shares),
        "modal_rate_share_median": median_share,
        "modal_rate_share_max": max_share,
        "modal_rate_flag": bool((median_share > MODAL_MEDIAN_FLAG) or (max_share > MODAL_MAX_FLAG)),
        "round_quantity_share": roundness,
        "printed_rate_mismatch_share": mismatch,
    }
    if interval is not None:
        lo, hi = interval
        r = df["r_est"]
        usable = r.notna()
        inside = (r >= lo) & (r <= hi)
        p = _share(extreme[usable])
        c_e = _share(inside[usable & extreme])
        c_n = _share(inside[usable & ~extreme])
        out.update(
            {
                "estimated_interval": [lo, hi],
                "coverage_extreme": c_e,
                "coverage_other": c_n,
                "n_extreme_with_proxy": int((usable & extreme).sum()),
                "stress_coverage": {
                    f"q={q:.0%}": stress_coverage(p, c_n, c_e, q)
                    if not (np.isnan(c_e) or np.isnan(c_n))
                    else float("nan")
                    for q in STRESS_Q
                },
            }
        )
    return out


def _table(blocks: asi.Blocks, year: str, max_employees: int) -> pd.DataFrame:
    """Case rows with the proxy ratio and the extra columns the diagnostics need."""
    built = asi.build_cases(blocks, max_employees, "lpg", year)
    valid = cases.validate(built.cases).cases
    with_proxies = proxies.add_proxies(valid)
    extra = built.cases[["unit_id", "item_id", "reported_rate", "unit_factor"]]
    df = with_proxies.merge(extra, on=["unit_id", "item_id"], how="left")
    df["r_est"] = df["quantity"] / df["q_estimated"]
    return df


def run(rounds: dict[str, asi.Blocks], fit_round: str, max_employees: int = 50) -> dict:
    tables = {label: _table(b, label, max_employees) for label, b in rounds.items()}
    fit_r = calibrate.ratios(tables[fit_round].assign(cluster=tables[fit_round]["cluster"]))
    intervals = calibrate.fit(fit_r)
    out = {}
    for label, df in tables.items():
        out[label] = {}
        for item, g in df.groupby("item_id"):
            iv = intervals.get((str(item), "estimated"))
            out[label][str(item)] = fuel_diagnostics(g, str(item), (iv[0], iv[1]) if iv else None)
    return out


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--round", nargs=2, action="append", metavar=("LABEL", "PATH"), required=True)
    ap.add_argument("--fit-round", default="2023-24")
    ap.add_argument("--max-employees", type=int, default=50)
    ap.add_argument("--out", default="outputs/scrutiny_diagnostics.json")
    args = ap.parse_args(argv)
    rounds = {label: asi.read_any(path) for label, path in args.round}
    result = run(rounds, args.fit_round, args.max_employees)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, default=float), encoding="utf-8")
    print(f"wrote {out}")
    for label, per_fuel in result.items():
        for item, d in per_fuel.items():
            print(
                f"{label} {item:>16}  n={d['n']:>6}  extreme {d['extreme_share']:.3f}  "
                f"modal-rate median {d['modal_rate_share_median']:.3f} max {d['modal_rate_share_max']:.3f}"
                f"{' FLAG' if d['modal_rate_flag'] else ''}  round {d['round_quantity_share']:.3f}  "
                f"mismatch {d['printed_rate_mismatch_share']:.3f}"
            )


if __name__ == "__main__":
    main()
