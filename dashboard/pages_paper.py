"""The site's pages. Each follows one part of the paper; all text and numbers come from `paper.py`."""

from __future__ import annotations

import paper
import plotly.graph_objects as go
import streamlit as st
from components.alerts import callout
from components.charts import SERIES, show
from components.data_table import Column, Html, table_html
from components.kpi_card import stat_strip
from components.markup import render, section
from components.page_header import page_header

_BLANK = Html("")  # a cell left empty on purpose (a continued row), not missing data


def _table(columns: list[Column], rows: list) -> None:
    rows = [[_BLANK if cell == "" else cell for cell in row] for row in rows]
    render(table_html(columns, rows, compact=True))


def _bullets(items: list[str], numbered: bool = False) -> None:
    st.markdown("\n".join(f"{i}. {t}" if numbered else f"- {t}" for i, t in enumerate(items, 1)))


def _pairs(items: list[tuple[str, str]]) -> None:
    st.markdown("\n".join(f"- **{a}.** {b}" for a, b in items))


def _pct(value: float) -> str:
    return f"{value:,.1f}%" if value < 100 else f"{value:,.0f}%"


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
    section("Closest work")
    st.markdown(paper.CLOSEST)
    _bullets(paper.DIFFERENCES)
    st.caption(paper.SEARCH_NOTE)


def system() -> None:
    page_header("System")
    section("Pipeline")
    _bullets(paper.PIPELINE, numbered=True)
    section("Trust index and range")
    st.latex(paper.FORMULA_T)
    st.latex(paper.FORMULA_U)
    st.caption(paper.FORMULA_NOTE)
    _table(
        [Column("Class"), Column("Score", numeric=True), Column("Assumed range", numeric=True)],
        paper.CLASSES,
    )
    st.caption(paper.CLASSES_NOTE)
    section("Factors")
    _table([Column("Factor"), Column("Value", numeric=True), Column("Note")], paper.FACTORS)
    section("Checks")
    stat_strip(paper.CHECKS)
    callout("warn", "Not tested.", paper.NOT_TESTED)


def data_and_method() -> None:
    page_header("Data and method")
    section("Sample")
    _table([Column(""), *(Column(r, numeric=True) for r in paper.ROUNDS)], paper.SAMPLE)
    _bullets(paper.DATA_NOTES)
    section("Two ways to guess a missing number")
    _table([Column("Rule"), Column("Guess")], paper.RULES)
    st.caption(paper.RULES_NOTE)
    section("Four simulated profiles")
    _table([Column("Profile"), Column("What the unit records")], paper.PROFILES)
    st.caption(paper.PROFILES_NOTE)
    section("Testing")
    _bullets(paper.TESTING)


def proxy_errors() -> None:
    page_header("Proxy errors")
    st.caption("Error of each guess against the reported quantity, 2024-25.")
    fig = go.Figure(
        [
            go.Bar(
                name="Estimated",
                x=list(paper.FUELS),
                y=[r[2] for r in paper.ERRORS],
                marker_color=SERIES[1],
            ),
            go.Bar(
                name="Default",
                x=list(paper.FUELS),
                y=[r[4] for r in paper.ERRORS],
                marker_color=SERIES[2],
            ),
        ]
    )
    fig.update_traces(texttemplate="%{y}%", textposition="outside")
    fig.update_layout(
        barmode="group", height=320, yaxis_title="Median error (%)", yaxis_range=[0, 100]
    )
    show(fig)
    _table(
        [
            Column("Input"),
            Column("Records", numeric=True),
            Column("Estimated", numeric=True, note="median"),
            Column("Estimated", numeric=True, note="90th pct"),
            Column("Default", numeric=True, note="median"),
            Column("Default", numeric=True, note="90th pct"),
        ],
        [(f, n, _pct(a), _pct(b), _pct(c), _pct(d)) for f, n, a, b, c, d in paper.ERRORS],
    )
    st.caption(paper.ERRORS_OTHER)
    st.caption(paper.ERRORS_NOTE)


def hypotheses() -> None:
    page_header("Hypotheses")
    callout("ok", "All five passed.", paper.HYP_SUMMARY)
    _table(
        [
            Column(""),
            Column("Claim"),
            Column("Measure"),
            *(Column(r, numeric=True, nowrap=True) for r in paper.ROUNDS),
        ],
        [(h, claim, measure, *values) for h, claim, measure, values in paper.HYPOTHESES],
    )
    section("What each result means")
    _pairs(paper.HYP_NOTES)


def ranges() -> None:
    page_header("Ranges")
    callout("ok", "Fitted ranges held.", paper.RANGES_SUMMARY)
    names = [r[0] for r in paper.RANGES]
    fig = go.Figure(
        [
            go.Bar(
                name="Fitted range", x=names, y=[r[4] for r in paper.RANGES], marker_color=SERIES[1]
            ),
            go.Bar(
                name="Assumed range",
                x=names,
                y=[r[7] for r in paper.RANGES],
                marker_color=SERIES[2],
            ),
        ]
    )
    fig.add_hrect(y0=85, y1=95, line_width=0, fillcolor=SERIES[0], opacity=0.08)
    fig.add_hline(y=90, line_dash="dot", line_color=SERIES[0], annotation_text="target 90%")
    fig.update_traces(texttemplate="%{y}", textposition="outside")
    fig.update_layout(
        barmode="group", height=340, yaxis_title="Coverage, 2024-25 (%)", yaxis_range=[0, 105]
    )
    show(fig)
    _table(
        [
            Column("Input, class"),
            Column("Fitted range", numeric=True, note="× guess"),
            Column("2022-23", numeric=True, note="coverage %"),
            Column("2024-25", numeric=True, note="coverage %"),
            Column("Assumed", numeric=True, note="22-23 / 24-25"),
        ],
        [
            (name, rng, f"{a:.1f} ({ca})", f"{b:.1f} ({cb})", f"{p1} / {p2}")
            for name, rng, a, ca, b, cb, p1, p2 in paper.RANGES
        ],
    )
    _bullets(paper.RANGES_NOTES)


def robustness() -> None:
    page_header("Robustness")
    section("Other trust scores")
    st.markdown(paper.SCORES_NOTE)
    section("Wider or narrower assumed ranges")
    _table([Column("All ranges"), Column("Coverage", numeric=True)], paper.MULTIPLIERS)
    st.caption(paper.MULTIPLIER_NOTE)
    section("Better defaults")
    st.markdown(paper.DEFAULTS_NOTE)
    section("Survey editing")
    _table(
        [Column("Records"), Column("Electricity", numeric=True), Column("Coal, LPG", numeric=True)],
        paper.SCRUTINY,
    )
    _bullets(paper.SCRUTINY_NOTES)


def lessons_and_limits() -> None:
    page_header("Lessons and limits")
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
    "Proxy errors": proxy_errors,
    "Hypotheses": hypotheses,
    "Ranges": ranges,
    "Robustness": robustness,
    "Lessons and limits": lessons_and_limits,
    "References": references,
}
