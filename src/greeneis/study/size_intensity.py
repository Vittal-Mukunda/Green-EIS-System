"""Study S: emission intensity by factory size, and the benchmark headroom an information system would show.

Declared in docs/RESEARCH_DESIGN.md section 10 (2026-11-28) before any figure for factories above 50 persons
was computed. Per round: every open factory with persons, a usable industry division, output value and at
least one tracked input (purchased electricity, coal, gas read as LPG). Emissions come from the engine and the
factor library; fuels the return gives without a quantity cannot be converted and are reported as a coverage
share instead.

- H-S1: within the same industry, do small factories (at most 50 persons) emit more per rupee of output than
  large ones (250 or more)? OLS of ln(intensity) on size class with industry fixed effects; the ratio
  exp(b_small - b_large) with a state cluster-bootstrap interval.
- Descriptive tables by class and band, coverage by class (C1), benchmark headroom (B1), sensitivities E1-E4.

Only aggregates are written, never a factory-level row.

    python -m greeneis.study.size_intensity --round 2022-23 <dir> --round 2023-24 <TXT> --round 2024-25 <dir>
"""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from . import asi
from .gap_evidence import NO_QUANTITY_LINES, _co2e_t

CRORE = 1e7  # rupees
SEED = 20261128
CLASSES = ("small", "medium", "large")
BANDS = ("1-50", "51-100", "101-249", "250-999", "1000+")
MIN_SECTOR_FACTORIES = 10  # B1: an industry needs this many factories for a benchmark
UNTRACKED_BELOW = 0.10  # E2


def size_class(persons: float) -> str:
    return "small" if persons <= 50 else "medium" if persons < 250 else "large"


def size_band(persons: float) -> str:
    if persons <= 50:
        return "1-50"
    if persons <= 100:
        return "51-100"
    if persons < 250:
        return "101-249"
    return "250-999" if persons < 1000 else "1000+"


def _per_unit_co2e(gas_item: str) -> dict[str, float]:
    """Tonnes CO2e per canonical unit (kWh, kg). The engine does not round, so this is exact."""
    items = ("grid_electricity", "coal", gas_item)
    return {i: _co2e_t(i, 1_000_000.0) / 1_000_000.0 for i in items}


def factory_table(
    blocks: asi.Blocks, year: str, gas_item: str = "lpg"
) -> tuple[pd.DataFrame, dict[str, int]]:
    """One row per factory in the population: persons, class, band, sector, state, multiplier, output (Rs),
    tracked emissions (t), electricity emissions (t), tracked and untracked energy spend (Rs). Never written
    out; only aggregates leave this module."""
    log: dict[str, int] = {}
    a = asi.small_factories(blocks, 10**12, log, asi.total_persons_serial(year))
    log.pop("small (persons <= max_employees)", None)
    a = a.set_index("dsl")
    a["output"] = asi.output_value(blocks).reindex(a.index)
    a = a[a["output"].notna() & (a["output"] > 0)]
    log["with output value"] = len(a)

    h = blocks.h.copy()
    h["item"] = h["item"].astype(str).str.strip()
    h = h[h["dsl"].isin(a.index) & (h["value"] > 0)]

    per_unit = _per_unit_co2e(gas_item)
    tracked = h[h["item"].isin(asi.FIXED_LINES) & (h["qty"] > 0)].copy()
    item = tracked["item"].map(lambda c: asi.FIXED_LINES[c][0] or gas_item)
    factor = [
        asi.FIXED_LINES[c][1].get(int(u))
        for c, u in zip(tracked["item"], tracked["unit"], strict=True)
    ]
    tracked["factor"] = factor
    tracked["fuel"] = item
    log["tracked records dropped: unit not convertible"] = int(tracked["factor"].isna().sum())
    tracked = tracked[tracked["factor"].notna()]
    tracked["co2e"] = tracked["qty"] * tracked["factor"] * tracked["fuel"].map(per_unit)
    by = tracked.groupby("dsl")
    a["co2e"] = by["co2e"].sum().reindex(a.index).fillna(0.0)
    elec = tracked[tracked["fuel"] == "grid_electricity"].groupby("dsl")["co2e"].sum()
    a["co2e_elec"] = elec.reindex(a.index).fillna(0.0)
    a["spend_tracked"] = by["value"].sum().reindex(a.index).fillna(0.0)
    untracked = h[h["item"].isin(NO_QUANTITY_LINES)].groupby("dsl")["value"].sum()
    a["spend_untracked"] = untracked.reindex(a.index).fillna(0.0)

    a = a[a["co2e"] > 0]
    log["with a tracked input (population)"] = len(a)
    a["class"] = a["employees"].map(size_class)
    a["band"] = a["employees"].map(size_band)
    a["intensity"] = a["co2e"] / (a["output"] / CRORE)
    a["ln_i"] = np.log(a["intensity"])
    for c in CLASSES:
        log[f"factories: {c}"] = int((a["class"] == c).sum())
    log["states"] = int(a["state"].nunique())
    log["industry divisions"] = int(a["sector"].nunique())
    cols = [
        "employees", "class", "band", "sector", "state", "mult", "output", "co2e", "co2e_elec",
        "spend_tracked", "spend_untracked", "intensity", "ln_i",
    ]  # fmt: skip
    return a.reset_index()[cols], log


# ---- H-S1: industry-adjusted ratio --------------------------------------------------------------
def _demean(values: np.ndarray, groups: np.ndarray, w: np.ndarray) -> np.ndarray:
    """Subtract the weighted group mean from each column of `values`."""
    out = np.empty_like(values)
    codes, inv = np.unique(groups, return_inverse=True)
    wsum = np.bincount(inv, weights=w, minlength=len(codes))
    for j in range(values.shape[1]):
        means = np.bincount(inv, weights=w * values[:, j], minlength=len(codes)) / wsum
        out[:, j] = values[:, j] - means[inv]
    return out


def class_ratios(df: pd.DataFrame, y: str = "ln_i", weights: str | None = None) -> dict[str, float]:
    """exp of the small and medium coefficients against large, with industry fixed effects (by demeaning
    within industry, which gives the same coefficients as industry dummies)."""
    w = np.ones(len(df)) if weights is None else df[weights].to_numpy(dtype=float)
    data = np.column_stack(
        [
            df[y].to_numpy(dtype=float),
            (df["class"] == "small").to_numpy(dtype=float),
            (df["class"] == "medium").to_numpy(dtype=float),
        ]
    )
    d = _demean(data, df["sector"].to_numpy(), w)
    sw = np.sqrt(w)
    beta, *_ = np.linalg.lstsq(d[:, 1:] * sw[:, None], d[:, 0] * sw, rcond=None)
    return {"small_vs_large": float(np.exp(beta[0])), "medium_vs_large": float(np.exp(beta[1]))}


def bootstrap_ratios(
    df: pd.DataFrame, draws: int, seed: int = SEED, y: str = "ln_i", weights: str | None = None
) -> dict:
    """Point ratios and 95% percentile intervals from resampling states with replacement."""
    point = class_ratios(df, y, weights)
    rng = np.random.default_rng(seed)
    groups = {s: idx.to_numpy() for s, idx in df.groupby("state").groups.items()}
    states = list(groups)
    reps: dict[str, list[float]] = {k: [] for k in point}
    for _ in range(draws):
        pick = rng.choice(len(states), size=len(states), replace=True)
        sample = df.loc[np.concatenate([groups[states[i]] for i in pick])]
        if sample["class"].nunique() < 3:
            continue
        for k, v in class_ratios(sample, y, weights).items():
            reps[k].append(v)
    out = {}
    for k, v in point.items():
        lo, hi = np.quantile(reps[k], [0.025, 0.975]) if reps[k] else (np.nan, np.nan)
        out[k] = {"ratio": v, "ci95": [float(lo), float(hi)], "draws": len(reps[k])}
    lo, hi = out["small_vs_large"]["ci95"]
    out["verdict"] = "supported" if lo > 1 else "contradicted" if hi < 1 else "unresolved"
    return out


# ---- descriptive ---------------------------------------------------------------------------------
def describe(df: pd.DataFrame, by: str, order: tuple[str, ...]) -> list[dict]:
    total_out, total_co2e = df["output"].sum(), df["co2e"].sum()
    rows = []
    for key in order:
        g = df[df[by] == key]
        if g.empty:
            continue
        q25, med, q75 = np.quantile(g["intensity"], [0.25, 0.5, 0.75])
        rows.append(
            {
                by: key,
                "factories": len(g),
                "intensity_median": float(med),
                "intensity_q25": float(q25),
                "intensity_q75": float(q75),
                "intensity_pooled": float(g["co2e"].sum() / (g["output"].sum() / CRORE)),
                "output_share": float(g["output"].sum() / total_out),
                "co2e_share": float(g["co2e"].sum() / total_co2e),
                "energy_spend_share_of_output_pooled": float(
                    g["spend_tracked"].sum() / g["output"].sum()
                ),
                "energy_spend_share_of_output_median": float(
                    np.median(g["spend_tracked"] / g["output"])
                ),
            }
        )
    return rows


def coverage(df: pd.DataFrame) -> list[dict]:
    """C1: share of energy spend on lines that carry no quantity, by class."""
    rows = []
    for c in CLASSES:
        g = df[df["class"] == c]
        total = g["spend_tracked"] + g["spend_untracked"]
        rows.append(
            {
                "class": c,
                "untracked_share_pooled": float(g["spend_untracked"].sum() / total.sum()),
                "untracked_share_median": float(np.median(g["spend_untracked"] / total)),
            }
        )
    return rows


def headroom(df: pd.DataFrame, q: float = 0.5, min_n: int = MIN_SECTOR_FACTORIES) -> dict:
    """B1: within each industry with at least `min_n` factories, the benchmark is the q-quantile of
    intensity; excess = emissions - benchmark x output (crore), floored at 0."""
    sizes = df.groupby("sector")["intensity"].transform("size")
    d = df[sizes >= min_n].copy()
    if d.empty:
        return {"benchmark_quantile": q, "factories": 0, "industries": 0, "by_class": []}
    bench = d.groupby("sector")["intensity"].transform(lambda s: np.quantile(s, q))
    d["excess"] = (d["co2e"] - bench * d["output"] / CRORE).clip(lower=0.0)
    d["above"] = d["intensity"] > bench
    rows = []
    for c in CLASSES:
        g = d[d["class"] == c]
        if g.empty:
            continue
        rows.append(
            {
                "class": c,
                "factories": len(g),
                "share_above_benchmark": float(g["above"].mean()),
                "excess_share_of_emissions": float(g["excess"].sum() / g["co2e"].sum()),
                "excess_t": float(g["excess"].sum()),
            }
        )
    return {
        "benchmark_quantile": q,
        "factories": len(d),
        "industries": int(d["sector"].nunique()),
        "excess_share_all": float(d["excess"].sum() / d["co2e"].sum()),
        "by_class": rows,
    }


def sensitivities(df: pd.DataFrame, draws: int) -> dict:
    elec = df[df["co2e_elec"] > 0].copy()
    elec["ln_e"] = np.log(elec["co2e_elec"] / (elec["output"] / CRORE))
    total = df["spend_tracked"] + df["spend_untracked"]
    low_untracked = df[(df["spend_untracked"] / total) < UNTRACKED_BELOW]
    lo, hi = np.quantile(df["ln_i"], [0.01, 0.99])
    trimmed = df[(df["ln_i"] >= lo) & (df["ln_i"] <= hi)]
    weighted = df[df["mult"].notna() & (df["mult"] > 0)]
    return {
        "E1_electricity_only": {"factories": len(elec), **bootstrap_ratios(elec, draws, y="ln_e")},
        "E2_untracked_below_10pct": {
            "factories": len(low_untracked),
            **bootstrap_ratios(low_untracked, draws),
        },
        "E3_trim_1pct_tails": {"factories": len(trimmed), **bootstrap_ratios(trimmed, draws)},
        "E4_multiplier_weighted": {
            "factories": len(weighted),
            **bootstrap_ratios(weighted, draws, weights="mult"),
        },
    }


def compute(blocks: asi.Blocks, year: str, draws: int = 1000) -> dict:
    df, log = factory_table(blocks, year)
    return {
        "round": year,
        "data_log": log,
        "h_s1": bootstrap_ratios(df, draws),
        "by_class": describe(df, "class", CLASSES),
        "by_band": describe(df, "band", BANDS),
        "coverage": coverage(df),
        "headroom_median": headroom(df, 0.5),
        "headroom_q25": headroom(df, 0.25),
        "sensitivity": sensitivities(df, draws),
    }


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--round", nargs=2, action="append", metavar=("LABEL", "PATH"), required=True)
    ap.add_argument("--boot", type=int, default=1000)
    ap.add_argument("--out", default="outputs/size_intensity.json")
    args = ap.parse_args(argv)
    result = {
        "provenance": {
            "study": "S, emission intensity by factory size (RESEARCH_DESIGN section 10, 2026-11-28)",
            "synthetic": False,
            "aggregates_only": True,
            "reference_quantity": "reported in the ASI return, not metered",
            "gas_item": "lpg",
            "bootstrap": {"draws": args.boot, "seed": SEED, "cluster": "state"},
            "created_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
        "rounds": {},
    }
    for label, path in args.round:
        result["rounds"][label] = compute(asi.read_any(path), label, args.boot)
        s1 = result["rounds"][label]["h_s1"]["small_vs_large"]
        print(f"{label}: small/large {s1['ratio']:.2f} {s1['ci95']}", flush=True)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes((json.dumps(result, indent=2) + "\n").encode("utf-8"))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
