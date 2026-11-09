"""Read the ASI (Annual Survey of Industries) merged unit-level file and build the study's case table.

Source: MoSPI microdata catalogue, ASI 2023-24 (file ASI24m.TXT, fixed width, 206 characters per record,
layout in Data_Structure_ASI_2023_24.pdf). Only three blocks are used:

- **Block A** (identification): state (A7), industry code as per return (A5, 5-digit NIC-2008), status of
  unit (A12; 1 = open), scheme (census or sample)
- **Block E** (employment): serial 10 is the total number of persons worked (E_I6)
- **Block H** (indigenous input items): item code (NPCMS), unit code, quantity, purchase value, rate

The schedule gives three fixed fuel lines with a quantity: electricity purchased and consumed (9990500,
kWh), coal consumed (9990700, tonnes) and gas consumed (9990900, kg). The lines for petrol/diesel/oil
(9990600), other fuel (9920400) and own-generated electricity (9990400) carry a value but never a quantity,
so they cannot be used (checked on the real file: 0 usable rows each).

Decisions fixed **before** the first look at any outcome (RESEARCH_DESIGN section 10):

- open factories only (status 1)
- small factories only: total persons worked at most `max_employees` (placeholder 50)
- the Default proxy's scale is the number of persons, not cost of production (which contains the fuel bill
  being predicted)
- the sector for a Default intensity is the 2-digit NIC division of the return code
- price group and bootstrap cluster are the state (the file holds one year)
- "gas consumed" is mapped to LPG by default (the schedule does not say whether it is LPG or natural gas;
  `gas_item="natural_gas"` is the pre-declared sensitivity run)
- the survey multiplier is ignored (errors are not population-weighted)
- the reference quantity is what the factory reported; it is not metered (stated in every result)
"""

from __future__ import annotations

import io
import re
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

ROUND = "2023-24"
OPEN_STATUS = 1
TOTAL_PERSONS_SERIAL = 10
TOTAL_PERSONS_SERIAL_BY_ROUND = {"2022-23": 9}
# Block C serial holding the grand total of net closing value of fixed assets (column 13); it equals land +
# subtotal + capital work in progress for every factory in all three rounds (RESEARCH_DESIGN section 10).
TOTAL_ASSETS_SERIAL_BY_ROUND = {"2022-23": 10, "2023-24": 10, "2024-25": 13}
OUTPUT_TOTAL_ITEM = (
    "9995000"  # the printed total row of Block J, left out when product rows are summed
)

# (name, start, end) as 0-based, end-exclusive character positions in the 206-character record
COLUMNS = {
    "A": [
        ("dsl", 4, 10),
        ("scheme", 15, 16),
        ("nic5", 20, 25),
        ("state", 25, 27),
        ("sector", 29, 30),
        ("status", 37, 39),
        ("costop", 90, 104),
        ("mult", 107, 121),
    ],
    "E": [("dsl", 4, 10), ("sl", 10, 12), ("persons", 38, 46)],
    "H": [
        ("dsl", 4, 10),
        ("sl", 10, 13),
        ("item", 13, 20),
        ("unit", 20, 23),
        ("qty", 23, 37),
        ("value", 37, 51),
        ("rate", 51, 65),
    ],
    "C": [("dsl", 4, 10), ("sl", 10, 12), ("net_close", 152, 166)],
    "J": [("dsl", 4, 10), ("sl", 10, 13), ("item", 13, 20), ("exval", 134, 148)],
}

# NPCMS fixed lines -> {unit code: factor to the canonical unit (kWh for electricity, kg for fuels)}
UNIT_CODES = {28: "K. Watt", 13: "Megawatt", 27: "Tonne", 9: "Kg"}
FIXED_LINES = {
    "9990500": ("grid_electricity", {28: 1.0, 13: 1000.0}),
    "9990700": ("coal", {27: 1000.0, 9: 1.0}),
    "9990900": (None, {9: 1.0, 27: 1000.0}),  # gas: item chosen by the caller
}


@dataclass(frozen=True)
class Blocks:
    a: pd.DataFrame
    e: pd.DataFrame
    h: pd.DataFrame
    c: pd.DataFrame | None = (
        None  # fixed assets (dsl, sl, net_close), for the alternative Default scales
    )
    j: pd.DataFrame | None = None  # products (dsl, sl, item, exval), same use


@dataclass
class CaseBuild:
    cases: pd.DataFrame
    log: dict[str, int | str] = field(default_factory=dict)


def _frame(lines: list[str], block: str, dtypes: dict[str, type]) -> pd.DataFrame:
    spec = COLUMNS[block]
    return pd.read_fwf(
        io.StringIO("".join(lines)),
        colspecs=[(s, e) for _, s, e in spec],
        names=[n for n, _, _ in spec],
        dtype=dtypes,
        header=None,
    )


def read_blocks(path: str | Path) -> Blocks:
    """Parse Blocks A, E and H (and C and J when present) from the merged file. The file is read once,
    line by line."""
    lines: dict[str, list[str]] = {"A": [], "E": [], "H": [], "C": [], "J": []}
    with open(path, encoding="latin-1") as handle:
        for line in handle:
            block = line[2:4].strip()
            if block in lines:
                lines[block].append(line)
    required = ("A", "E", "H")
    if not all(lines[b] for b in required):
        missing = [b for b in required if not lines[b]]
        raise ValueError(
            f"no records for block(s) {', '.join(missing)}; is this the merged ASI file?"
        )
    str_cols = {"dsl": str}
    return Blocks(
        a=_frame(lines["A"], "A", {**str_cols, "nic5": str, "state": str}),
        e=_frame(lines["E"], "E", str_cols),
        h=_frame(lines["H"], "H", {**str_cols, "item": str}),
        c=_frame(lines["C"], "C", str_cols) if lines["C"] else None,
        j=_frame(lines["J"], "J", {**str_cols, "item": str}) if lines["J"] else None,
    )


def _block_file(d: Path, block: str) -> Path:
    """The one CSV of a block in `d`: A25.csv (2024-25) or blkA202223.csv (2022-23), case ignored."""
    pattern = re.compile(rf"^(?:blk)?{block}\d+\.csv$", re.IGNORECASE)
    found = sorted(p for p in d.iterdir() if pattern.match(p.name))
    if len(found) != 1:
        raise ValueError(f"expected exactly one CSV for block {block} in {d}, found {len(found)}")
    return found[0]


def _optional_block_file(d: Path, block: str) -> Path | None:
    pattern = re.compile(rf"^(?:blk)?{block}\d+\.csv$", re.IGNORECASE)
    found = sorted(p for p in d.iterdir() if pattern.match(p.name))
    return found[0] if len(found) == 1 else None


def read_blocks_csv(directory: str | Path) -> Blocks:
    """Parse Blocks A, E and H from the per-block CSV files MoSPI serves (A25.csv, E25.csv, H25.csv for
    2024-25; blkA202223.csv and so on for 2022-23). Field names follow STRUC25.pdf and are the same in both
    rounds; the result has the same columns as `read_blocks`, so everything downstream is shared. Item codes
    and the other identifiers are read as text so leading zeros survive; the 2024-25 CSV writes the E-block
    factory number as 100001.0."""
    d = Path(directory)

    def load(block: str, use: dict[str, str], dtypes: dict[str, type]) -> pd.DataFrame:
        frame = pd.read_csv(_block_file(d, block), usecols=list(use), dtype=dtypes)
        return frame.rename(columns=use)

    a = load(
        "A",
        {
            "a1": "dsl",
            "a3": "scheme",
            "a5": "nic5",
            "a7": "state",
            "a9": "sector",
            "a12": "status",
            "costop": "costop",
            "mult": "mult",
        },
        {"a1": str, "a5": str, "a7": str},
    )
    e = load(
        "E",
        {"AE01": "dsl", "EI1": "sl", "EI6": "persons"},
        {"AE01": float},
    )
    e["dsl"] = e["dsl"].astype(int).astype(str)
    h = load(
        "H",
        {
            "AH01": "dsl",
            "HI1": "sl",
            "HI3": "item",
            "HI4": "unit",
            "HI5": "qty",
            "HI6": "value",
            "HI7": "rate",
        },
        {"AH01": str, "HI3": str},
    )
    c = j = None
    c_file = _optional_block_file(d, "C")
    if c_file is not None:
        c = pd.read_csv(c_file, usecols=["ac01", "c_11", "c_113"], dtype={"ac01": str})
        c = c.rename(columns={"ac01": "dsl", "c_11": "sl", "c_113": "net_close"})
        c["sl"] = c["sl"].astype(float).astype(int)
    j_file = _optional_block_file(d, "J")
    if j_file is not None:
        j = pd.read_csv(
            j_file, usecols=["AJ01", "J11", "J13", "J113"], dtype={"AJ01": str, "J13": str}
        )
        j = j.rename(columns={"AJ01": "dsl", "J11": "sl", "J13": "item", "J113": "exval"})
    return Blocks(a=a, e=e, h=h, c=c, j=j)


def total_persons_serial(year: str) -> int:
    """Block E serial that holds total employees. 2023-24 and 2024-25 list male, female and transgender
    workers, so the total is serial 10; 2022-23 has no transgender row and the total is serial 9
    (checked on the file: serial 9 = serial 5 + 6 + 7 + 8 for every factory shown)."""
    return TOTAL_PERSONS_SERIAL_BY_ROUND.get(year, TOTAL_PERSONS_SERIAL)


def read_any(path: str | Path) -> Blocks:
    """The merged fixed-width file (2023-24) or a folder of per-block CSV files (other rounds)."""
    return read_blocks_csv(path) if Path(path).is_dir() else read_blocks(path)


def _lookup(series: pd.Series | None, key: str) -> float:
    """series[key] as a float, NaN when the series was not built or has no entry for the factory."""
    if series is None:
        return float("nan")
    return float(series.get(key, float("nan")))


def fixed_assets(blocks: Blocks, year: str) -> pd.Series:
    """Net closing value of all fixed assets (Rs) per factory: the grand-total row of Block C."""
    if blocks.c is None:
        raise ValueError("Block C was not loaded")
    serial = TOTAL_ASSETS_SERIAL_BY_ROUND[year]
    c = blocks.c[blocks.c["sl"] == serial]
    return c.drop_duplicates("dsl").set_index("dsl")["net_close"]


def output_value(blocks: Blocks) -> pd.Series:
    """Ex-factory value of everything the factory manufactured (Rs): Block J product rows summed, leaving
    out the printed total row (item 9995000), so that nothing is counted twice."""
    if blocks.j is None:
        raise ValueError("Block J was not loaded")
    j = blocks.j[blocks.j["item"].astype(str).str.strip() != OUTPUT_TOTAL_ITEM]
    return j.groupby("dsl")["exval"].sum()


def small_factories(
    blocks: Blocks,
    max_employees: int,
    log: dict[str, int | str] | None = None,
    total_serial: int = TOTAL_PERSONS_SERIAL,
) -> pd.DataFrame:
    """Open factories with at most `max_employees` persons and a usable industry code, with columns
    `employees` and `sector` added. This is the population every study table starts from; `log`, if given,
    receives the count left after each step."""
    log = {} if log is None else log
    a = blocks.a.copy()
    log["factories in file"] = len(a)
    a = a[a["status"] == OPEN_STATUS]
    log["open factories"] = len(a)

    persons = blocks.e[blocks.e["sl"] == total_serial].set_index("dsl")["persons"]
    a = a.join(persons.rename("employees"), on="dsl")
    a = a[a["employees"].notna() & (a["employees"] > 0)]
    log["open with persons recorded"] = len(a)
    a = a[a["employees"] <= max_employees]
    log["small (persons <= max_employees)"] = len(a)

    a["nic5"] = a["nic5"].astype(str).str.strip()
    division = a["nic5"].str[:2]
    usable_nic = division.str.fullmatch(r"\d\d") & (division != "99")
    log["dropped: industry code unusable"] = int((~usable_nic).sum())
    a = a[usable_nic]
    a["sector"] = "NIC" + a["nic5"].str[:2]
    return a


def build_cases(
    blocks: Blocks,
    max_employees: int = 50,
    gas_item: str = "lpg",
    year: str = ROUND,
) -> CaseBuild:
    """The case table (see study.cases) from the three blocks, with a count of everything left out."""
    if gas_item not in ("lpg", "natural_gas"):
        raise ValueError("gas_item must be 'lpg' or 'natural_gas'")
    log: dict[str, int | str] = {
        "round": year,
        "max_employees": max_employees,
        "gas_item": gas_item,
    }
    a = small_factories(blocks, max_employees, log, total_persons_serial(year))

    h = blocks.h.copy()
    h["item"] = h["item"].astype(str).str.strip()
    h = h[h["item"].isin(FIXED_LINES) & (h["qty"] > 0) & (h["value"] > 0)]
    h = h.merge(a[["dsl", "state", "employees", "sector"]], on="dsl", how="inner")
    # alternative Default scales (Rs), only when Blocks C and J were loaded; NaN otherwise
    assets = fixed_assets(blocks, year) if blocks.c is not None else None
    output = output_value(blocks) if blocks.j is not None else None

    rows = []
    unsupported = 0
    for _, r in h.iterrows():
        item, factors = FIXED_LINES[r["item"]]
        item = item or gas_item
        factor = factors.get(int(r["unit"]))
        if factor is None:
            unsupported += 1
            continue
        rows.append(
            {
                "unit_id": f"ASI{year}-{r['dsl']}",
                "item_id": item,
                "quantity": float(r["qty"]) * factor,
                "value_inr": float(r["value"]),
                "scale": float(r["employees"]),
                "reported_rate": float(
                    r["rate"]
                ),  # Rs per reported unit; only for the scrutiny diagnostics
                "unit_factor": factor,  # reported units per canonical unit is 1 / factor (tonne -> kg: 1000)
                "output_value": _lookup(output, r["dsl"]),
                "fixed_assets": _lookup(assets, r["dsl"]),
                "sector": r["sector"],
                "price_group": f"{r['state']}-{year}",
                "cluster": f"{r['state']}-{year}",
                "synthetic": False,
            }
        )
    log["dropped: unit code not convertible"] = unsupported
    cases = pd.DataFrame(rows)
    log["item records"] = len(cases)
    if len(cases):
        log["factories with at least one item"] = int(cases["unit_id"].nunique())
        for item, n in cases["item_id"].value_counts().items():
            log[f"records: {item}"] = int(n)
        per_unit = cases.groupby("unit_id")["item_id"].nunique()
        log["factories with two or more items"] = int((per_unit >= 2).sum())
        log["clusters (states)"] = int(cases["cluster"].nunique())
    return CaseBuild(cases, log)
