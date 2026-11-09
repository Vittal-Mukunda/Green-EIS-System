"""Alternative scales for the Default proxy: does a better Default shrink the H1 and H2 gaps?

Declared in RESEARCH_DESIGN section 10 (entry of 2026-11-09, analysis A4) before it was run. The Default
proxy is the median of quantity per unit of scale among the other factories of the same sector and fuel,
times the factory's own scale. The main run used persons as the scale. Two alternatives, both independent of
the fuel bill being predicted:

- ``output``: total ex-factory value of what the factory made (Block J, Rs)
- ``assets``: net closing value of all fixed assets (Block C, Rs)

All comparisons use the common set of main-population factories with persons, output and assets all positive.
Selection rule, applied on the fitting round (2023-24) only: the winner is the scale with the lowest mean over
the three fuels of the median absolute Default error; it replaces persons only if that mean is at most 0.9 of
persons' mean. If persons stays, nothing else is run. If a scale wins, H1 and H2 are rerun with it in every
round and its per-fuel Default ranges are fitted on the fitting round and tested on the others.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import asi, calibrate, cases, proxies
from . import run as study_run

SCALES = {"persons": "scale", "output": "output_value", "assets": "fixed_assets"}
FUELS = ("grid_electricity", "coal", "lpg")
MAX_RATIO = (
    0.9  # an alternative must have at most this share of persons' mean median error to replace it
)


def common_set(case_frame: pd.DataFrame) -> pd.DataFrame:
    """Rows of the factories whose persons, output and fixed assets are all positive."""
    ok = (
        (case_frame["scale"] > 0)
        & (case_frame["output_value"] > 0)
        & (case_frame["fixed_assets"] > 0)
    )
    return case_frame.loc[ok].reset_index(drop=True)


def with_scale(case_frame: pd.DataFrame, name: str) -> pd.DataFrame:
    """A copy whose `scale` column is the chosen scale (persons keeps it as it is)."""
    df = case_frame.copy()
    if name != "persons":
        df["scale"] = df[SCALES[name]]
    return df


def default_errors(case_frame: pd.DataFrame, name: str) -> dict[str, dict]:
    """Median and 90th-percentile absolute Default error per fuel for one scale."""
    valid = cases.validate(with_scale(case_frame, name)).cases
    table = proxies.add_proxies(valid)
    out = {}
    for item, g in table.groupby("item_id"):
        e = g["eps_default"].abs().dropna()
        out[str(item)] = {
            "n": int(len(e)),
            "median_abs": float(e.median()),
            "q90_abs": float(np.quantile(e, 0.9)),
        }
    return out


def mean_median(errors: dict[str, dict]) -> float:
    """Unweighted mean over the three fuels of the median absolute error."""
    return float(np.mean([errors[f]["median_abs"] for f in FUELS]))


def select_winner(fit_errors: dict[str, dict[str, dict]]) -> tuple[str, dict[str, float]]:
    """Apply the declared rule to {scale: per-fuel errors} from the fitting round."""
    means = {name: mean_median(e) for name, e in fit_errors.items()}
    better = {
        n: m for n, m in means.items() if n != "persons" and m <= MAX_RATIO * means["persons"]
    }
    winner = min(better, key=better.get) if better else "persons"
    return winner, means


def _blocks_to_common(blocks: asi.Blocks, label: str, max_employees: int) -> pd.DataFrame:
    built = asi.build_cases(blocks, max_employees, "lpg", label)
    return common_set(built.cases)


def run(
    rounds: dict[str, asi.Blocks], fit_round: str, max_employees: int = 50, n_boot: int = 1000
) -> dict:
    common = {label: _blocks_to_common(b, label, max_employees) for label, b in rounds.items()}
    errors = {
        label: {name: default_errors(df, name) for name in SCALES} for label, df in common.items()
    }
    winner, means = select_winner(errors[fit_round])
    result = {
        "fit_round": fit_round,
        "common_set": {
            label: {
                "records": int(len(df)),
                "factories": int(df["unit_id"].nunique()),
            }
            for label, df in common.items()
        },
        "default_errors": errors,
        "fit_round_mean_median": means,
        "winner": winner,
        "rule": f"replace persons only if mean median error <= {MAX_RATIO} x persons'",
    }
    if winner != "persons":
        result["rerun"] = _rerun(common, fit_round, winner, n_boot)
    return result


def _rerun(common: dict[str, pd.DataFrame], fit_round: str, winner: str, n_boot: int) -> dict:
    out: dict = {"h1_h2": {}, "default_transfer": {}}
    for label, df in common.items():
        for name in ("persons", winner):
            res = study_run.run_study(
                with_scale(df, name),
                f"ASI {label}, common set, Default scale {name}",
                "reported by the factory in the ASI return, not metered",
                seed=20261025,
                n_boot=n_boot,
            )
            out["h1_h2"].setdefault(label, {})[name] = {
                "H1": res["tests"]["H1"]["estimate"],
                "H2": res["tests"]["H2"]["estimate"],
            }
    tables = {
        label: proxies.add_proxies(cases.validate(with_scale(df, winner)).cases)
        for label, df in common.items()
    }
    fit_r = calibrate.ratios(tables[fit_round])
    fit_r = fit_r[fit_r["class"] == "default"]
    intervals = calibrate.fit(fit_r)
    for label, table in tables.items():
        if label == fit_round:
            continue
        test_r = calibrate.ratios(table)
        test_r = test_r[test_r["class"] == "default"]
        cells = calibrate.score(intervals, test_r)
        for c in cells:
            c.update(calibrate.bootstrap_cell(fit_r, test_r, c["item"], "default", 1000, 20261025))
        out["default_transfer"][label] = cells
    return out


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--round", nargs=2, action="append", metavar=("LABEL", "PATH"), required=True)
    ap.add_argument("--fit-round", default="2023-24")
    ap.add_argument("--max-employees", type=int, default=50)
    ap.add_argument("--boot", type=int, default=1000)
    ap.add_argument("--out", default="outputs/default_proxy_alternatives.json")
    args = ap.parse_args(argv)
    rounds = {label: asi.read_any(path) for label, path in args.round}
    result = run(rounds, args.fit_round, args.max_employees, args.boot)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, default=float), encoding="utf-8")
    print(f"wrote {out}")
    for label, per_scale in result["default_errors"].items():
        for name, per_fuel in per_scale.items():
            cells = "  ".join(
                f"{f}: median {per_fuel[f]['median_abs']:.3f} q90 {per_fuel[f]['q90_abs']:.2f}"
                for f in FUELS
                if f in per_fuel
            )
            print(f"{label} {name:>7}  {cells}")
    fit_means = {k: round(v, 3) for k, v in result["fit_round_mean_median"].items()}
    print("fit-round mean median error:", fit_means)
    print("winner:", result["winner"])


if __name__ == "__main__":
    main()
