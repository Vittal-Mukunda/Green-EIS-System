"""Calibration transfer: do per-fuel ranges fitted in one survey year hold in the next?

Pre-specified in RESEARCH_DESIGN section 10 (entry of 2026-11-09), before any 2024-25 outcome was computed.

For every item record the proxy gives a quantity (Estimated: spend / typical price; Default: sector
intensity x scale). The **ratio** r = reference quantity / proxy quantity says where the truth sits
relative to the proxy; r = 1 is a perfect proxy. For each fuel and proxy class the 5th and 95th
percentiles of r in the fitting year give a nominal 90% interval [r05, r95] x proxy. That interval is
applied unchanged to the test year, and the share of records whose reference falls inside is the
coverage. The placeholder interval proxy x (1 +/- u) (u = 25% Estimated, 50% Default) is scored on the
same records: it holds when 1 - u <= r <= 1 + u.

A cell is *transferred* when it has at least `min_n` test records and the coverage lies in [low, high]
(placeholder 0.85 and 0.95, fixed in advance). This does not change the system's placeholder ranges.
"""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from . import asi, cases, proxies

CLASSES = ("estimated", "default")
PROXY_COLUMN = {"estimated": "q_estimated", "default": "q_default"}
PLACEHOLDER_U = {"estimated": 0.25, "default": 0.50}
LOW_Q, HIGH_Q = 0.05, 0.95
MIN_N = 100
COVERAGE_BAND = (0.85, 0.95)


def ratios(with_proxies: pd.DataFrame) -> pd.DataFrame:
    """One row per item record and proxy class: item_id, class, cluster, r = quantity / proxy. Records whose
    proxy could not be formed (NaN) or is not positive are left out."""
    clusters = (
        with_proxies["cluster"].to_numpy()
        if "cluster" in with_proxies
        else np.full(len(with_proxies), "all")
    )
    out = []
    for cls, col in PROXY_COLUMN.items():
        proxy = with_proxies[col].to_numpy(float)
        quantity = with_proxies["quantity"].to_numpy(float)
        ok = np.isfinite(proxy) & (proxy > 0) & (quantity > 0)
        out.append(
            pd.DataFrame(
                {
                    "item_id": with_proxies["item_id"].to_numpy()[ok],
                    "class": cls,
                    "cluster": clusters[ok],
                    "r": quantity[ok] / proxy[ok],
                }
            )
        )
    return pd.concat(out, ignore_index=True)


def fit(fit_ratios: pd.DataFrame) -> dict[tuple[str, str], tuple[float, float, int]]:
    """(item, class) -> (r05, r95, n) from the fitting year."""
    out = {}
    for (item, cls), g in fit_ratios.groupby(["item_id", "class"]):
        r = g["r"].to_numpy()
        out[(str(item), str(cls))] = (
            float(np.quantile(r, LOW_Q)),
            float(np.quantile(r, HIGH_Q)),
            int(len(r)),
        )
    return out


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson interval for a proportion (informative only; the verdict uses the point coverage)."""
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (float(centre - half), float(centre + half))


def score(
    intervals: dict[tuple[str, str], tuple[float, float, int]],
    test_ratios: pd.DataFrame,
    min_n: int = MIN_N,
    band: tuple[float, float] = COVERAGE_BAND,
) -> list[dict]:
    rows = []
    for (item, cls), (lo, hi, n_fit) in sorted(intervals.items()):
        r = test_ratios[(test_ratios["item_id"] == item) & (test_ratios["class"] == cls)][
            "r"
        ].to_numpy()
        n = len(r)
        u = PLACEHOLDER_U[cls]
        k_cal = int(((r >= lo) & (r <= hi)).sum())
        k_ph = int(((r >= 1 - u) & (r <= 1 + u)).sum())
        cov = k_cal / n if n else float("nan")
        if n < min_n:
            verdict = "insufficient"
        else:
            verdict = "transferred" if band[0] <= cov <= band[1] else "not transferred"
        rows.append(
            {
                "item": item,
                "class": cls,
                "n_fit": n_fit,
                "r05": lo,
                "r95": hi,
                "n_test": n,
                "test_year_r05": float(np.quantile(r, LOW_Q)) if n else float("nan"),
                "test_year_r95": float(np.quantile(r, HIGH_Q)) if n else float("nan"),
                "coverage_calibrated": cov,
                "coverage_calibrated_ci95": wilson(k_cal, n),
                "placeholder_u": u,
                "coverage_placeholder": k_ph / n if n else float("nan"),
                "verdict": verdict,
            }
        )
    return rows


def _by_cluster(r: pd.DataFrame, item: str, cls: str) -> list[np.ndarray]:
    sel = r[(r["item_id"] == item) & (r["class"] == cls)]
    return [g["r"].to_numpy() for _, g in sel.groupby("cluster")]


def bootstrap_cell(
    fit_ratios: pd.DataFrame,
    test_ratios: pd.DataFrame,
    item: str,
    cls: str,
    n_boot: int,
    seed: int,
    band: tuple[float, float] = COVERAGE_BAND,
) -> dict:
    """Cluster bootstrap of one cell's coverage. Each draw resamples whole clusters (states) with replacement
    in the fitting round, refits [r05, r95], resamples clusters in the test round and scores the refitted
    interval there. Returns the 2.5th and 97.5th percentiles of coverage and the share of draws inside the
    band."""
    fit_groups = _by_cluster(fit_ratios, item, cls)
    test_groups = _by_cluster(test_ratios, item, cls)
    rng = np.random.default_rng(seed)
    cov = []
    for _ in range(n_boot):
        f = np.concatenate(
            [fit_groups[i] for i in rng.integers(0, len(fit_groups), len(fit_groups))]
        )
        t = np.concatenate(
            [test_groups[i] for i in rng.integers(0, len(test_groups), len(test_groups))]
        )
        lo, hi = np.quantile(f, [LOW_Q, HIGH_Q])
        cov.append(float(((t >= lo) & (t <= hi)).mean()))
    cov_arr = np.array(cov)
    return {
        "coverage_boot_ci95": [
            float(np.percentile(cov_arr, 2.5)),
            float(np.percentile(cov_arr, 97.5)),
        ],
        "share_draws_in_band": float(((cov_arr >= band[0]) & (cov_arr <= band[1])).mean()),
        "n_boot": n_boot,
        "n_clusters_fit": len(fit_groups),
        "n_clusters_test": len(test_groups),
    }


def _case_table(blocks: asi.Blocks, year: str, max_employees: int, gas_item: str) -> pd.DataFrame:
    built = asi.build_cases(blocks, max_employees, gas_item, year)
    return proxies.add_proxies(cases.validate(built.cases).cases)


def run(
    fit_blocks: asi.Blocks,
    test_blocks: asi.Blocks,
    fit_round: str,
    test_round: str,
    max_employees: int = 50,
    gas_item: str = "lpg",
    n_boot: int = 0,
    seed: int = 20261025,
) -> dict:
    fit_table = _case_table(fit_blocks, fit_round, max_employees, gas_item)
    test_table = _case_table(test_blocks, test_round, max_employees, gas_item)
    fit_r, test_r = ratios(fit_table), ratios(test_table)
    cells = score(fit(fit_r), test_r)
    if n_boot:
        for c in cells:
            c.update(bootstrap_cell(fit_r, test_r, c["item"], c["class"], n_boot, seed))
    return {
        "provenance": {
            "fit_round": fit_round,
            "test_round": test_round,
            "max_employees": max_employees,
            "gas_item": gas_item,
            "quantiles": [LOW_Q, HIGH_Q],
            "min_n": MIN_N,
            "n_boot": n_boot,
            "seed": seed,
            "coverage_band": list(COVERAGE_BAND),
            "created_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "reference_quantity": "reported by the factory in the ASI return, not metered",
        },
        "cells": cells,
    }


def _boot_text(cell: dict) -> str:
    lo, hi = cell["coverage_boot_ci95"]
    return f"  cluster-bootstrap CI {lo:.3f}-{hi:.3f}, in band in {cell['share_draws_in_band']:.0%} of draws"


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--fit-path", required=True, help="merged ASI file of the fitting year")
    ap.add_argument("--fit-round", default="2023-24")
    ap.add_argument(
        "--test-path", required=True, help="folder of A25/E25/H25 CSV files of the test year"
    )
    ap.add_argument("--test-round", default="2024-25")
    ap.add_argument("--max-employees", type=int, default=50)
    ap.add_argument("--gas-item", choices=["lpg", "natural_gas"], default="lpg")
    ap.add_argument("--boot", type=int, default=0, help="cluster-bootstrap draws (0 = none)")
    ap.add_argument("--out", default="outputs/calibration_transfer.json")
    args = ap.parse_args(argv)

    result = run(
        asi.read_blocks(args.fit_path),
        asi.read_blocks_csv(args.test_path),
        args.fit_round,
        args.test_round,
        args.max_employees,
        args.gas_item,
        args.boot,
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"wrote {out}")
    for c in result["cells"]:
        print(
            f"{c['item']:>17} {c['class']:>9}  fit n={c['n_fit']:>6}  [{c['r05']:.3f}, {c['r95']:.3f}]  "
            f"test n={c['n_test']:>6}  calibrated {c['coverage_calibrated']:.3f}  "
            f"placeholder {c['coverage_placeholder']:.3f}  {c['verdict']}"
            + (_boot_text(c) if args.boot else "")
        )


if __name__ == "__main__":
    main()
