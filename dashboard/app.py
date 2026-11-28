"""GreenEIS site. Run with `streamlit run dashboard/app.py`.

The site shows the paper (paper/main.tex) and nothing beyond it: one page per part of the paper, with
every word and number taken from `paper.py`. Each page has its own address, e.g. `?page=ranges`.

The earlier unit tool (data entry, summary, hotspots, what-if, report) is not in this navigation; it still
runs from `dashboard/legacy_app.py`.
"""

from __future__ import annotations

import sys
from pathlib import Path

# A host that only runs `pip install -r requirements.txt` has not installed this project, so put `src/`
# (and this folder, for the page modules) on the path before importing.
for _path in (Path(__file__).resolve().parents[1] / "src", Path(__file__).resolve().parent):
    if _path.is_dir() and str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import pages_paper  # noqa: E402
import streamlit as st  # noqa: E402
import vocab  # noqa: E402
from components.app_shell import inject_styles, render_shell  # noqa: E402
from components.navigation import scroll_to_top_if_requested  # noqa: E402

st.set_page_config(
    page_title="GreenEIS",
    page_icon=":material/eco:",
    layout="wide",
    initial_sidebar_state="auto",  # open on a laptop, collapsed on a phone
)

PAGES = list(vocab.PAGES)
assert list(pages_paper.PAGES) == PAGES, "every navigation page needs a function, in sidebar order"

# A page's address picks the page on first load, so a link such as ?page=ranges can be shared.
if st.session_state.get("view") not in PAGES:
    slugs = {vocab.slug(v): v for v in PAGES}
    st.session_state["view"] = slugs.get(st.query_params.get("page", ""), PAGES[0])

inject_styles(PAGES)
page = render_shell(PAGES, None, "ASI 2022-23 to 2024-25 · aggregates only")
st.query_params["page"] = vocab.slug(page)

pages_paper.PAGES[page]()
st.caption("The system estimates; it does not certify.")
scroll_to_top_if_requested()
