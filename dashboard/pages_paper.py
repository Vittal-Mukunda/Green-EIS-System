"""The site's pages. Each follows one part of the paper; all text and numbers come from `paper.py`."""

from __future__ import annotations

import paper
import plotly.graph_objects as go
import streamlit as st
from components.alerts import callout
from components.charts import SERIES, show
from components.data_table import Column, table_html
from components.kpi_card import stat_strip
from components.markup import render, section
from components.page_header import page_header


def _table(columns: list[Column], rows: list) -> None:
    render(table_html(columns, rows, compact=True))


def _bullets(items: list[str], numbered: bool = False) -> None:
    st.markdown("\n".join(f"{i}. {t}" if numbered else f"- {t}" for i, t in enumerate(items, 1)))


def _pairs(items: list[tuple[str, str]]) -> None:
    st.markdown("\n".join(f"- **{a}.** {b}" for a, b in items))


def _ci(cell: tuple[str, str, str]) -> str:
    ratio, low, high = cell
    return f"{ratio} ({low}-{high})"


# ---- pages ---------------------------------------------------------------------------------------
def overview() -> None:
    page_header(paper.TITLE)
    st.caption(paper.SUBTITLE)
    st.caption(paper.AUTHORS)
    callout("info", "Question.", paper.QUESTION)
    stat_strip(paper.HEADLINE)
    callout("ok", "Answer.", paper.ANSWER)
    callout("warn", "Scope.", paper.SCOPE)
    section("What the paper adds")
    _bullets(paper.CONTRIBUTIONS, numbered=True)


def related_work() -> None:
    page_header("Related work")
    stat_strip(paper.CONTEXT)
    section("What exists and what is missing")
    _table([Column("Stream"), Column("Gives"), Column("Missing here")], paper.STREAMS)
    st.caption(paper.SEARCH_NOTE)


def system() -> None:
    page_header("System")
    section("Pipeline")
    _bullets(paper.PIPELINE, numbered=True)
    section("Benchmark and excess")
    st.latex(paper.FORMULA_X)
    st.caption(paper.FORMULA_NOTE)
    callout("warn", "A gap to peers.", paper.EXCESS_NOTE)
    section("Factors")
    _table([Column("Factor"), Column("Value", numeric=True), Column("Note")], paper.FACTORS)
    section("Checks")
    stat_strip(paper.CHECKS)
    callout("warn", "Not tested.", paper.NOT_TESTED)


def data_and_method() -> None:
    page_header("Data and method")
    section("Population")
    _table([Column(""), *(Column(r, numeric=True) for r in paper.ROUNDS)], paper.SAMPLE)
    _bullets(paper.DATA_NOTES)
    section("Method")
    _pairs(paper.METHOD)
    st.caption(paper.METHOD_NOTE)


def size_and_intensity() -> None:
    page_header("Size and intensity")
    callout("info", "Pooled vs typical.", paper.BANDS_SUMMARY)
    names = [b[0] for b in paper.BANDS]
    fig = go.Figure(
        [
            go.Bar(
                name="Median factory",
                x=names,
                y=[float(b[2]) for b in paper.BANDS],
                marker_color=SERIES[1],
            ),
            go.Bar(
                name="Pooled (total ÷ total)",
                x=names,
                y=[float(b[4]) for b in paper.BANDS],
                marker_color=SERIES[2],
            ),
        ]
    )
    fig.update_traces(texttemplate="%{y}", textposition="outside")
    fig.update_layout(
        barmode="group",
        height=340,
        xaxis_title="Persons per factory",
        yaxis_title="tCO2e per Rs crore, 2024-25",
        yaxis_range=[0, 68],
    )
    show(fig)
    _table(
        [
            Column("Persons"),
            Column("Factories", numeric=True),
            Column("Median", numeric=True),
            Column("IQR", numeric=True, nowrap=True),
            Column("Pooled", numeric=True),
            Column("Output", numeric=True, note="share"),
            Column("Emissions", numeric=True, note="share"),
        ],
        paper.BANDS,
    )
    _bullets(paper.BANDS_NOTES)


def within_industry() -> None:
    page_header("Within industry")
    callout("info", "Unresolved in all three rounds.", paper.RATIOS_SUMMARY)
    fig = go.Figure()
    for i, (round_, color) in enumerate(zip(paper.ROUNDS, SERIES[1:4], strict=True), start=1):
        cells = [row[i] for row in paper.RATIOS]
        fig.add_trace(
            go.Scatter(
                name=round_,
                x=[float(c[0]) for c in cells],
                y=[row[0] for row in paper.RATIOS],
                mode="markers",
                marker={"color": color, "size": 9},
                error_x={
                    "type": "data",
                    "symmetric": False,
                    "array": [float(c[2]) - float(c[0]) for c in cells],
                    "arrayminus": [float(c[0]) - float(c[1]) for c in cells],
                },
            )
        )
    fig.add_vline(x=1, line_dash="dot", line_color=SERIES[0])
    fig.update_layout(
        height=380,
        xaxis_title="Ratio of intensity to large factories in the same industry (95% interval)",
        yaxis={"autorange": "reversed"},
        scattermode="group",
    )
    show(fig)
    _table(
        [Column("Run"), *(Column(r, numeric=True, nowrap=True) for r in paper.ROUNDS)],
        [(row[0], *(_ci(c) for c in row[1:])) for row in paper.RATIOS],
    )
    _bullets(paper.RATIOS_NOTES)


def benchmark_headroom() -> None:
    page_header("Benchmark headroom")
    callout("ok", "Most headroom is in large factories.", paper.HEADROOM_SUMMARY)
    _table(
        [
            Column("Class"),
            Column("Above median", numeric=True),
            Column("Excess", numeric=True, note="at median"),
            Column("Above 25th pct", numeric=True),
            Column("Excess", numeric=True, note="at 25th pct"),
        ],
        paper.HEADROOM,
    )
    _bullets(paper.HEADROOM_NOTES)


def lessons_and_limits() -> None:
    page_header("Lessons and limits")
    section("What the results say")
    _pairs(paper.FINDINGS)
    section("Design lessons")
    _pairs(paper.LESSONS)
    section("Limits")
    _pairs(paper.LIMITS)
    callout("info", "Next.", paper.NEXT_STEPS.removeprefix("Next: "))


def references() -> None:
    page_header("References")
    _bullets(paper.REFERENCES, numbered=True)
    st.caption(paper.DATA_CREDIT)


PAGES = {
    "Overview": overview,
    "Related work": related_work,
    "System": system,
    "Data and method": data_and_method,
    "Size and intensity": size_and_intensity,
    "Within industry": within_industry,
    "Benchmark headroom": benchmark_headroom,
    "Lessons and limits": lessons_and_limits,
    "References": references,
}
