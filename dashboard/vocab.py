"""Page names, in sidebar order. The groups they sit in are in `components/page_header.GROUPS`.

The navigation follows the paper (paper/main.tex): its parts, its results, its lessons and its references.
The pages themselves are in `pages_paper.py`, and all their words and numbers in `paper.py`.

The unit tool (Data entry, Summary, Hotspots, What-if, Report) and the earlier reference pages are not in
this navigation. Their code is kept and runs from `dashboard/legacy_app.py`; see `LEGACY_PAGES`.
"""

from __future__ import annotations

import re
from typing import Final

PAPER_PAGES: Final = ("Overview", "Related work", "System", "Data and method")
RESULT_PAGES: Final = ("Size and intensity", "Within industry", "Benchmark headroom")
TAKEAWAY_PAGES: Final = ("Lessons and limits",)
REFERENCE_PAGES: Final = ("References",)
PAGES: Final = PAPER_PAGES + RESULT_PAGES + TAKEAWAY_PAGES + REFERENCE_PAGES

# Pages that are not in the navigation but still run (dashboard/legacy_app.py).
LEGACY_UNIT_PAGES: Final = ("Data entry", "Summary", "Hotspots", "What-if", "Report")
LEGACY_REFERENCE_PAGES: Final = ("Study results", "Factors and method", "About")
LEGACY_PAGES: Final = LEGACY_UNIT_PAGES + LEGACY_REFERENCE_PAGES

# One line under each page name: what the page is for.
PAGE_NOTES: Final = {
    "Overview": "The question, the answer and the headline numbers",
    "Related work": "What exists and what is missing",
    "System": "How the system benchmarks a factory against its industry",
    "Data and method": "The survey data and the test fixed in advance",
    "Size and intensity": "Emissions per rupee by factory size",
    "Within industry": "Small against large in the same industry",
    "Benchmark headroom": "How much emission lies above the industry benchmark",
    "Lessons and limits": "What the results say, what to build, what is not shown",
    "References": "Sources cited in the paper",
    "Data entry": "Enter a month of energy, fuel and cost data",
    "Summary": "Total emissions and how far to believe them",
    "Hotspots": "Where emissions and cost come from",
    "What-if": "Try a change before spending money",
    "Report": "A one-page summary to share",
    "Study results": "Does the trust score predict real error?",
    "Factors and method": "Every factor, its source, and the formulas",
    "About": "What this system is, and where it stops",
}


def slug(text: str) -> str:
    """A page name as it appears in a web address: 'What-if' becomes 'what-if'."""
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
