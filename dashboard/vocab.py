"""Page names, in sidebar order. The groups they sit in are in `components/page_header.GROUPS`.

The navigation follows the paper (paper/main.tex): its parts, its results, its lessons and its references.
The pages themselves are in `pages_paper.py`, and all their words and numbers in `paper.py`.

The unit tool (Data entry, Summary, Hotspots, What-if, Report) and the earlier reference pages are not in
this navigation. Their code is kept and runs from `dashboard/legacy_app.py`; see `LEGACY_PAGES`.
"""

from __future__ import annotations

import re
from typing import Final

PAPER_PAGES: Final = ("Overview", "Research questions", "Related work", "Method and data")
RESULT_PAGES: Final = ("RQ1: Small vs large", "RQ2: Benchmark headroom", "Other findings")
SYSTEM_PAGES: Final = ("GreenEIS",)
TAKEAWAY_PAGES: Final = ("Limitations", "Conclusion", "Viva questions")
REFERENCE_PAGES: Final = ("References",)
PAGES: Final = PAPER_PAGES + RESULT_PAGES + SYSTEM_PAGES + TAKEAWAY_PAGES + REFERENCE_PAGES

# Pages that are not in the navigation but still run (dashboard/legacy_app.py).
LEGACY_UNIT_PAGES: Final = ("Data entry", "Summary", "Hotspots", "What-if", "Report")
LEGACY_REFERENCE_PAGES: Final = ("Study results", "Factors and method", "About")
LEGACY_PAGES: Final = LEGACY_UNIT_PAGES + LEGACY_REFERENCE_PAGES

# One line under each page name: what the page is for.
PAGE_NOTES: Final = {
    "Overview": "The central message and the headline numbers",
    "Research questions": "The two questions, in plain words",
    "Related work": "What exists and what is missing",
    "Method and data": "The survey data and how the comparison works",
    "RQ1: Small vs large": "Do small factories emit more per rupee?",
    "RQ2: Benchmark headroom": "How much emission lies above the industry benchmark",
    "Other findings": "Electricity, who emits most, untracked fuels",
    "GreenEIS": "The emissions information system prototype",
    "Limitations": "What the study cannot show",
    "Conclusion": "What the paper concludes",
    "Viva questions": "Likely questions and short answers",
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
