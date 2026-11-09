"""The ASI reader against real records and against hand-built ones.

Real fixture: factory 100002 (anonymised DSL) copied verbatim from the downloaded 2023-24 file. It is open
(status 1), has 8 persons in total (Block E serial 10), and buys electricity (item 9990500, unit 28 = kWh):
219,021.74 kWh for Rs 1,007,500 at Rs 4.60. Its petrol/diesel/oil line (9990600) has a value and no quantity.

Constructed records are laid out with the field widths printed in Data_Structure_ASI_2023_24.pdf, which are
independent of the offsets hard-coded in the reader.
"""

from __future__ import annotations

import pandas as pd
import pytest

from greeneis.study import asi, cases

REAL = """\
24A 100002999991999912007019929999  1 1             0             0             0306  0306      11466542  0    1.00000000
24E 10000210    2047       0      2047       8      2469        720500
24H 100002  10325001 27         86.00       6108767      71032.17
24H 100002 149990800  0          0.00         23220          0.00
24H 100002 169990500 28     219021.74       1007500          4.60
24H 100002 179990600  0          0.00        272000          0.00
24H 100003 169990500 28     100000.00        900000          9.00
"""
REAL_A_NOT_OPEN = "24A 100003999991999912007019929999  1 3             0             0             0  0  0  0             0  0    1.00000000\n"

A_WIDTHS = [2, 2, 6, 5, 1, 4, 5, 2, 2, 1, 4, 3, 2, 14, 14, 14, 3, 3, 3, 14, 3, 14]
E_WIDTHS = [2, 2, 6, 2, 8, 8, 10, 8, 10, 14]
H_WIDTHS = [2, 2, 6, 3, 7, 3, 14, 14, 14]


def line(widths, values):
    """A fixed-width record: values right-justified in their widths, padded to 206 characters."""
    return "".join(str(v).rjust(w) for w, v in zip(widths, values, strict=True)).ljust(206) + "\n"


def a_rec(dsl, nic5="17111", state="24", status=1, scheme=1):
    v = (
        ["24", "A", dsl, "99999", scheme, "9999", nic5, state, "99", 2, "9999", 1, status]
        + [0] * 6
        + [0, 1, 1]
    )
    # BONUS PF WELFARE MWDAYS NWDAYS WDAYS COSTOP EXPSHARE MULT -> filler values of the right widths
    v = v[:13] + [0, 0, 0, 0, 0, 0, 5000000, 0, 1]
    return line(A_WIDTHS, v)


def e_rec(dsl, persons, sl=10):
    return line(E_WIDTHS, ["24", "E", dsl, sl, 0, 0, 0, persons, 0, 0])


def h_rec(dsl, item, unit, qty, value, sl=1):
    return line(
        H_WIDTHS,
        ["24", "H", dsl, sl, item, unit, f"{qty:.2f}", value, f"{value / qty if qty else 0:.2f}"],
    )


def write(tmp_path, *records):
    path = tmp_path / "ASI_test.TXT"
    path.write_text("".join(records), encoding="latin-1")
    return path


# ---- real records -------------------------------------------------------------------------------
def test_real_records_parse_as_the_data_structure_says(tmp_path):
    blocks = asi.read_blocks(write(tmp_path, REAL, REAL_A_NOT_OPEN))
    a = blocks.a.set_index("dsl")
    assert a.loc["100002", "status"] == 1 and a.loc["100002", "state"] == "01"
    assert a.loc["100002", "nic5"] == "12007" and a.loc["100002", "scheme"] == 1
    assert a.loc["100003", "status"] == 3
    e = blocks.e
    assert e[(e["dsl"] == "100002") & (e["sl"] == 10)]["persons"].iloc[0] == 8
    h = blocks.h
    elec = h[(h["dsl"] == "100002") & (h["item"] == "9990500")].iloc[0]
    assert (elec["unit"], elec["qty"], elec["value"], elec["rate"]) == (28, 219021.74, 1007500, 4.6)
    oil = h[(h["dsl"] == "100002") & (h["item"] == "9990600")].iloc[0]
    assert oil["qty"] == 0 and oil["value"] == 272000  # a value and no quantity: unusable


def test_the_real_factory_gives_one_electricity_case(tmp_path):
    blocks = asi.read_blocks(write(tmp_path, REAL, REAL_A_NOT_OPEN))
    built = asi.build_cases(blocks, max_employees=50)
    c = built.cases
    assert len(c) == 1
    r = c.iloc[0]
    assert r["unit_id"] == "ASI2023-24-100002" and r["item_id"] == "grid_electricity"
    assert r["quantity"] == pytest.approx(219021.74) and r["value_inr"] == 1007500
    assert r["scale"] == 8 and r["sector"] == "NIC12" and r["price_group"] == "01-2023-24"
    assert bool(r["synthetic"]) is False
    # the oil line (no quantity), the packing line (no quantity) and the unopened factory are not cases
    assert built.log["open factories"] == 1 and built.log["factories in file"] == 2
    cases.validate(c)  # the shape every later stage expects


# ---- constructed records ------------------------------------------------------------------------
def build(tmp_path, *records, **kw):
    return asi.build_cases(asi.read_blocks(write(tmp_path, *records)), **kw)


def small_factory(dsl="200001", persons=12, nic5="17111", state="24", status=1):
    return [a_rec(dsl, nic5, state, status), e_rec(dsl, persons)]


def test_coal_tonnes_become_kilograms_and_gas_becomes_lpg_by_default(tmp_path):
    recs = small_factory() + [
        h_rec("200001", "9990500", 28, 50000, 400000),
        h_rec("200001", "9990700", 27, 120, 1080000, sl=2),
        h_rec("200001", "9990900", 9, 300, 21000, sl=3),
    ]
    c = build(tmp_path, *recs).cases.set_index("item_id")
    assert c.loc["coal", "quantity"] == 120000.0 and c.loc["coal", "value_inr"] == 1080000
    assert c.loc["lpg", "quantity"] == 300.0
    assert c.loc["grid_electricity", "quantity"] == 50000.0
    assert (c["scale"] == 12).all() and (c["sector"] == "NIC17").all()


def test_gas_can_be_mapped_to_natural_gas_instead(tmp_path):
    recs = small_factory() + [h_rec("200001", "9990900", 9, 300, 21000)]
    assert list(build(tmp_path, *recs, gas_item="natural_gas").cases["item_id"]) == ["natural_gas"]
    with pytest.raises(ValueError, match="gas_item"):
        build(tmp_path, *recs, gas_item="diesel")


def test_megawatt_units_convert_and_unconvertible_units_are_counted_not_guessed(tmp_path):
    recs = small_factory() + [
        h_rec("200001", "9990500", 13, 40, 320000),  # 40 MW-hours -> 40,000 kWh
        h_rec("200001", "9990700", 12, 500, 4500000, sl=2),  # coal in litres: nonsense, skipped
    ]
    built = build(tmp_path, *recs)
    assert built.cases["quantity"].tolist() == [40000.0]
    assert built.log["dropped: unit code not convertible"] == 1


def test_factories_are_filtered_by_status_size_and_industry_code(tmp_path):
    recs = []
    for dsl, persons, nic5, status in [
        ("300001", 12, "17111", 1),  # kept
        ("300002", 12, "17111", 4),  # deleted frame unit
        ("300003", 80, "17111", 1),  # too large
        ("300004", 12, "99999", 1),  # no usable industry code
    ]:
        recs += small_factory(dsl, persons, nic5, "24", status) + [
            h_rec(dsl, "9990500", 28, 1000, 8000)
        ]
    built = build(tmp_path, *recs, max_employees=50)
    assert built.cases["unit_id"].tolist() == ["ASI2023-24-300001"]
    log = built.log
    assert log["factories in file"] == 4 and log["open factories"] == 3
    assert (
        log["small (persons <= max_employees)"] == 2 and log["dropped: industry code unusable"] == 1
    )


def test_a_factory_without_a_persons_record_is_dropped(tmp_path):
    # factory 400001 has no block E record; 400099 only keeps the file's block E non-empty
    recs = [a_rec("400001"), h_rec("400001", "9990500", 28, 1000, 8000), e_rec("400099", 5)]
    built = build(tmp_path, *recs)
    assert built.cases.empty and built.log["open with persons recorded"] == 0


def test_log_counts_items_and_multi_item_factories(tmp_path):
    recs = (
        small_factory("500001", 10)
        + [
            h_rec("500001", "9990500", 28, 1000, 8000),
            h_rec("500001", "9990700", 27, 5, 50000, sl=2),
        ]
        + small_factory("500002", 10)
        + [h_rec("500002", "9990500", 28, 2000, 16000)]
    )
    log = build(tmp_path, *recs).log
    assert log["item records"] == 3 and log["factories with at least one item"] == 2
    assert log["factories with two or more items"] == 1
    assert log["records: grid_electricity"] == 2 and log["records: coal"] == 1


def test_a_file_without_input_records_is_refused(tmp_path):
    with pytest.raises(ValueError, match="merged ASI file"):
        asi.read_blocks(write(tmp_path, a_rec("600001"), e_rec("600001", 5)))


# ---- ASI 2024-25: per-block CSV files ------------------------------------------------------------
# Rows laid out exactly as in the real A25.csv, E25.csv and H25.csv, with constructed values: the MoSPI data
# access agreement limits the data to the applicant, so no factory's real figures are kept in the repository.
# Factory 900001 is open, NIC 12007, state 01, 8 persons in total (E serial 10); it buys 400,000 kWh for
# Rs 1,800,000 at Rs 4.5, generates 6,000 kWh itself (a quantity and no value) and has a diesel/oil line with a
# value and no quantity. Factory 900002 has status 3 (not open).
CSV_A = """\
yr,blk,a1,a2,a3,a4,a5,a7,a8,a9,a10,a11,a12,bonus,pf,welfare,mwdays,nwdays,wdays,costop,expshare,mult
25,A,900001,99999,1.0,9999,12007,01,99,2.0,9999,1.0,1.0,0.0,0.0,0.0,300.0,0.0,300.0,15000000.0,0.0,1.0
25,A,900002,99999,1.0,9999,12007,01,99,2.0,9999,1.0,3.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,1.0
"""
CSV_E = """\
yr,blk,AE01,EI1,EI3,EI4,EI5,EI6,EI7,EI8
25,E,900001.0,1.0,1900.0,0.0,1900.0,6.0,2500.0,700000.0
25,E,900001.0,7.0,300.0,0.0,300.0,1.0,350.0,240000.0
25,E,900001.0,10.0,2200.0,0.0,2200.0,8.0,2900.0,940000.0
"""
CSV_H = """\
yr,blk,AH01,HI1,HI3,HI4,HI5,HI6,HI7
25,H,900001,1.0,0325001,27.0,200.0,8000000.0,40000.0
25,H,900001,15.0,9990400,28.0,6000.0,0.0,0.0
25,H,900001,16.0,9990500,28.0,400000.0,1800000.0,4.5
25,H,900001,17.0,9990600,0.0,0.0,380000.0,0.0
"""


def write_csv_round(tmp_path):
    for name, text in (("A25", CSV_A), ("E25", CSV_E), ("H25", CSV_H)):
        (tmp_path / f"{name}.csv").write_text(text, encoding="utf-8")
    return tmp_path


def test_csv_round_parses_the_real_records(tmp_path):
    blocks = asi.read_blocks_csv(write_csv_round(tmp_path))
    a = blocks.a.set_index("dsl")
    assert a.loc["900001", "status"] == 1 and a.loc["900002", "status"] == 3
    assert a.loc["900001", "nic5"] == "12007" and a.loc["900001", "state"] == "01"
    e = blocks.e
    assert (
        e[(e["dsl"] == "900001") & (e["sl"] == 10)]["persons"].iloc[0] == 8
    )  # "900001.0" joined as text
    h = blocks.h
    assert h["item"].iloc[0] == "0325001"  # leading zero kept
    own = h[(h["dsl"] == "900001") & (h["item"] == "9990400")].iloc[0]
    assert (own["unit"], own["qty"], own["value"]) == (28, 6000, 0)
    elec = h[(h["dsl"] == "900001") & (h["item"] == "9990500")].iloc[0]
    assert (elec["unit"], elec["qty"], elec["value"], elec["rate"]) == (28, 400000.0, 1800000, 4.5)


def test_csv_round_gives_one_electricity_case_and_not_the_own_generated_line(tmp_path):
    blocks = asi.read_blocks_csv(write_csv_round(tmp_path))
    built = asi.build_cases(blocks, max_employees=50, year="2024-25")
    c = built.cases
    assert (
        len(c) == 1
    )  # own-generated has no value, diesel/oil has no quantity, the second factory is not open
    r = c.iloc[0]
    assert r["unit_id"] == "ASI2024-25-900001" and r["item_id"] == "grid_electricity"
    assert r["quantity"] == pytest.approx(400000.0) and r["value_inr"] == 1800000
    assert r["scale"] == 8 and r["sector"] == "NIC12" and r["price_group"] == "01-2024-25"
    assert built.log["round"] == "2024-25" and built.log["factories in file"] == 2
    cases.validate(c)


def test_csv_reader_finds_the_2022_23_file_names_and_integer_ids(tmp_path):
    # 2022-23 names the files blkA202223.csv ... and writes factory numbers and codes without ".0"
    (tmp_path / "blkA202223.csv").write_text(CSV_A.replace("25,A", "23,A"), encoding="utf-8")
    # and its Block E stops at serial 9 (no transgender row): 9 = total employees = 5 + 6 + 7 + 8
    e = (
        "yr,blk,AE01,EI1,EI3,EI4,EI5,EI6,EI7,EI8\n"
        "23,E,900001,1,1900,0,1900,6,2500,700000.0\n"  # male workers directly employed: 6
        "23,E,900001,5,1900,0,1900,6,2500,700000.0\n"  # total workers: 6
        "23,E,900001,6,300,0,300,1,350,240000.0\n"  # supervisory and managerial: 1
        "23,E,900001,8,0,0,0,1,0,0.0\n"  # unpaid family members: 1
        "23,E,900001,9,2200,0,2200,8,2900,940000.0\n"  # 6 + 1 + 0 + 1 = 8 total employees
    )
    (tmp_path / "blkE202223.csv").write_text(e, encoding="utf-8")
    (tmp_path / "blkH202223.csv").write_text(CSV_H.replace("25,H", "23,H"), encoding="utf-8")
    blocks = asi.read_blocks_csv(tmp_path)
    assert asi.total_persons_serial("2022-23") == 9 and asi.total_persons_serial("2023-24") == 10
    built = asi.build_cases(blocks, max_employees=50, year="2022-23")
    assert built.cases["unit_id"].tolist() == ["ASI2022-23-900001"]
    assert built.cases["quantity"].tolist() == [400000.0] and built.cases["scale"].tolist() == [8.0]


def test_csv_reader_refuses_a_folder_without_exactly_one_file_per_block(tmp_path):
    write_csv_round(tmp_path)
    (tmp_path / "blkA202223.csv").write_text(CSV_A, encoding="utf-8")  # a second block A file
    with pytest.raises(ValueError, match="exactly one CSV for block A"):
        asi.read_blocks_csv(tmp_path)


# ---- Blocks C and J: the alternative Default scales (fixed assets and output) --------------------
def c_rec(dsl, sl, net_close):
    """Block C record: YR 2, BLK 2, AC01 6, C_I1 2, then C_I3 .. C_I13 (11 columns of 14); the net closing
    value (column 13) is the last of them."""
    return line([2, 2, 6, 2] + [14] * 11, ["24", "C", dsl, sl, *([0] * 10), net_close])


def j_rec(dsl, sl, item, exval):
    """Block J record: YR 2, BLK 2, AJ01 6, J_I1 3, J_I3 7, J_I4 2, then J_I5 .. J_I13 (9 columns of 14); the
    ex-factory value (column 13) is the last of them."""
    return line([2, 2, 6, 3, 7, 2] + [14] * 9, ["24", "J", dsl, sl, item, 27, *([0] * 8), exval])


def test_fixed_assets_and_output_are_read_from_the_merged_file_and_joined_to_cases(tmp_path):
    recs = (
        small_factory("700001", 12)
        + [h_rec("700001", "9990500", 28, 50000, 400000)]
        # land 100, subtotal 500, capital work in progress 50, grand total 650 (serial 10 in 2023-24)
        + [
            c_rec("700001", 1, 100),
            c_rec("700001", 8, 500),
            c_rec("700001", 9, 50),
            c_rec("700001", 10, 650),
        ]
        # two products worth 300,000 and 200,000 and the printed total row (item 9995000) of 500,000
        + [j_rec("700001", 1, "0325003", 300000), j_rec("700001", 2, "2114100", 200000)]
        + [j_rec("700001", 12, "9995000", 500000)]
    )
    blocks = asi.read_blocks(write(tmp_path, *recs))
    assert asi.fixed_assets(blocks, "2023-24").to_dict() == {"700001": 650.0}
    assert asi.output_value(blocks).to_dict() == {"700001": 500000.0}  # total row not added twice
    r = asi.build_cases(blocks, max_employees=50).cases.iloc[0]
    assert r["fixed_assets"] == 650.0 and r["output_value"] == 500000.0


def test_cases_have_no_assets_or_output_when_blocks_c_and_j_are_absent(tmp_path):
    recs = small_factory("700002", 12) + [h_rec("700002", "9990500", 28, 50000, 400000)]
    blocks = asi.read_blocks(write(tmp_path, *recs))
    assert blocks.c is None and blocks.j is None
    r = asi.build_cases(blocks, max_employees=50).cases.iloc[0]
    assert pd.isna(r["fixed_assets"]) and pd.isna(r["output_value"])


def test_csv_round_reads_blocks_c_and_j_and_uses_serial_13_in_2024_25(tmp_path):
    write_csv_round(tmp_path)
    (tmp_path / "C25.csv").write_text(
        "yr,blk,ac01,c_11,c_13,c_14,c_15,c_16,c_17,c_18,c_19,c_110,c_111,c_112,c_113\n"
        "25,C,900001,11.0,0,0,0,0,0,0,0,0,0,0,600000.0\n"
        "25,C,900001,12.0,0,0,0,0,0,0,0,0,0,0,50000.0\n"
        "25,C,900001,13.0,0,0,0,0,0,0,0,0,0,0,650000.0\n",
        encoding="utf-8",
    )
    (tmp_path / "J25.csv").write_text(
        "yr,blk,AJ01,J11,J13,J14,J15,J16,J17,J18,J19,J110,J111,J112,J113\n"
        "25,J,900001,1.0,0325003,27.0,20.0,20.0,1,0,0,0,0,0,900000.0\n"
        "25,J,900001,12.0,9995000,0.0,0.0,0.0,1,0,0,0,0,0,900000.0\n",
        encoding="utf-8",
    )
    blocks = asi.read_blocks_csv(tmp_path)
    assert asi.fixed_assets(blocks, "2024-25").to_dict() == {"900001": 650000.0}
    assert asi.output_value(blocks).to_dict() == {"900001": 900000.0}
    r = asi.build_cases(blocks, max_employees=50, year="2024-25").cases.iloc[0]
    assert r["fixed_assets"] == 650000.0 and r["output_value"] == 900000.0
