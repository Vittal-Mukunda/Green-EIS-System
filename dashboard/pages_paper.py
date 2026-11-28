"""The site's pages. Each explains one part of the paper's findings; all text and numbers come from
`paper.py`."""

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


def _pairs(items: list[tuple[str, str]], numbered: bool = False) -> None:
    st.markdown(
        "\n".join(
            f"{i}. **{a}.** {b}" if numbered else f"- **{a}.** {b}"
            for i, (a, b) in enumerate(items, 1)
        )
    )


def _ci(cell: tuple[str, str, str]) -> str:
    ratio, low, high = cell
    return f"{ratio} ({low}-{high})"


def _range(text: str) -> tuple[float, float]:
    """'59-60%' -> (59.0, 60.0); '51%' -> (51.0, 51.0)."""
    parts = text.rstrip("%").split("-")
    return float(parts[0]), float(parts[-1])


def _qa_table() -> None:
    _table([Column("Research question"), Column("Main finding")], paper.QUICK_REVISION)


# ---- Paper ---------------------------------------------------------------------------------------
def overview() -> None:
    page_header(paper.TITLE)
    st.caption(paper.SUBTITLE)
    st.caption(paper.AUTHORS)
    callout("ok", "In one line.", paper.CENTRAL_MESSAGE)
    stat_strip(paper.HEADLINE)
    section("The two questions and what we found")
    _qa_table()
    section("The study at a glance")
    _pairs(paper.STUDY_AT_A_GLANCE)


def research_questions() -> None:
    page_header("Research questions")
    callout("info", "Why ask.", paper.WHY)
    for rq, question, plain in paper.RQS:
        section(rq)
        st.markdown(f"**{question}**")
        st.markdown(f"In simple words: {plain}")
    section("The hypothesis, fixed in advance")
    st.markdown(paper.HYPOTHESIS)
    section("What the paper adds")
    _bullets(paper.CONTRIBUTIONS, numbered=True)


def related_work() -> None:
    page_header("Related work")
    stat_strip(paper.CONTEXT)
    section("What exists and what is missing")
    _table([Column("Stream"), Column("Gives"), Column("Missing here")], paper.STREAMS)
    st.caption(paper.SEARCH_NOTE)


def method_and_data() -> None:
    page_header("Method and data")
    section("Six steps")
    _pairs(paper.STEPS, numbered=True)
    section("Factories studied")
    _table([Column(""), *(Column(r, numeric=True) for r in paper.ROUNDS)], paper.SAMPLE)
    _bullets(paper.DATA_NOTES)
    section("How the comparison works")
    _pairs(paper.METHOD)
    section("Excess above the benchmark")
    st.latex(paper.FORMULA_X)
    st.caption(paper.FORMULA_NOTE)


# ---- Results -------------------------------------------------------------------------------------
def rq1() -> None:
    page_header("RQ1: Small vs large")
    callout("warn", "Hypothesis not supported.", paper.RQ1_VERDICT)
    stat_strip(paper.RQ1_STATS)

    section("Why large factories look worse overall")
    st.markdown(paper.POOLED_POINT)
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
    st.caption(paper.BANDS_NOTE)

    section("Within the same industry")
    fig = go.Figure()
    for i, (year, color) in enumerate(zip(paper.ROUNDS, SERIES[1:4], strict=True), start=1):
        cells = [row[i] for row in paper.RATIOS]
        fig.add_trace(
            go.Scatter(
                name=year,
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
        xaxis_title="Intensity relative to large factories in the same industry (95% interval)",
        yaxis={"autorange": "reversed"},
        scattermode="group",
    )
    show(fig)
    _table(
        [Column("Run"), *(Column(r, numeric=True, nowrap=True) for r in paper.ROUNDS)],
        [(row[0], *(_ci(c) for c in row[1:])) for row in paper.RATIOS],
    )
    _bullets(paper.RATIOS_NOTES)


def rq2() -> None:
    page_header("RQ2: Benchmark headroom")
    callout("ok", "Most room for improvement is in large factories.", paper.RQ2_VERDICT)
    classes = [h[0] for h in paper.HEADROOM]
    fig = go.Figure()
    for label, col, color in (
        ("Against the median", 2, SERIES[1]),
        ("Against the 25th percentile", 4, SERIES[2]),
    ):
        spans = [_range(h[col]) for h in paper.HEADROOM]
        fig.add_trace(
            go.Bar(
                name=label,
                x=classes,
                y=[lo for lo, _ in spans],
                marker_color=color,
                text=[h[col] for h in paper.HEADROOM],
                textposition="outside",
                error_y={
                    "type": "data",
                    "array": [hi - lo for lo, hi in spans],
                    "arrayminus": [0] * len(spans),
                },
            )
        )
    fig.update_layout(
        barmode="group",
        height=340,
        yaxis_title="Excess, % of the class's emissions",
        yaxis_range=[0, 100],
    )
    show(fig)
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
    _bullets(paper.HEADROOM_READ)
    callout("warn", "A gap to peers, not a proven saving.", paper.HEADROOM_CAUTION)


def other_findings() -> None:
    page_header("Other findings")
    section("1. Electricity is the exception")
    st.markdown(paper.ELECTRICITY)
    section("2. Large factories carry most of the emissions")
    stat_strip(paper.SHARES)
    st.caption(paper.SHARES_NOTE)
    section("3. A fifth of energy spend cannot be tracked")
    _table(
        [Column("Class"), Column("Untracked share of energy spend", numeric=True)], paper.UNTRACKED
    )
    st.markdown(paper.UNTRACKED_NOTE)
    section("4. Similar factories differ widely")
    st.markdown(paper.SPREAD)


# ---- System --------------------------------------------------------------------------------------
def greeneis() -> None:
    page_header("GreenEIS")
    callout("info", "What it is.", paper.GREENEIS_INTRO)
    section("What it does")
    _bullets(paper.GREENEIS_STEPS, numbered=True)
    section("Benchmark and excess")
    st.latex(paper.FORMULA_X)
    st.caption(paper.FORMULA_NOTE)
    section("Design lessons from the results")
    _pairs(paper.DESIGN_LESSONS)
    section("Factors")
    _table([Column("Factor"), Column("Value", numeric=True), Column("Note")], paper.FACTORS)
    section("Checks")
    stat_strip(paper.CHECKS)
    callout("warn", "Prototype.", paper.PROTOTYPE_NOTE)


# ---- Takeaways -----------------------------------------------------------------------------------
def limitations() -> None:
    page_header("Limitations")
    _pairs(paper.LIMITS, numbered=True)


def conclusion() -> None:
    page_header("Conclusion")
    callout("ok", "Central message.", paper.CENTRAL_MESSAGE)
    section("What the paper concludes")
    _bullets(paper.CONCLUSION)
    section("Quick revision")
    _qa_table()
    callout("info", "Next.", paper.NEXT_STEPS)


def viva_questions() -> None:
    page_header("Viva questions")
    for i, (question, answer) in enumerate(paper.QA, 1):
        with st.expander(f"Q{i}. {question}"):
            st.markdown(answer)


def references() -> None:
    page_header("References")
    _bullets(paper.REFERENCES, numbered=True)
    st.caption(paper.DATA_CREDIT)


PAGES = {
    "Overview": overview,
    "Research questions": research_questions,
    "Related work": related_work,
    "Method and data": method_and_data,
    "RQ1: Small vs large": rq1,
    "RQ2: Benchmark headroom": rq2,
    "Other findings": other_findings,
    "GreenEIS": greeneis,
    "Limitations": limitations,
    "Conclusion": conclusion,
    "Viva questions": viva_questions,
    "References": references,
}
