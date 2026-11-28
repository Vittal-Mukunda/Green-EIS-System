"""The site shows the paper and nothing beyond it.

Every number in dashboard/paper.py must appear in paper/main.tex, so a figure that is not in the paper
cannot reach the site. Each page must run, and the headline numbers must be on it.
"""

from __future__ import annotations

import ast
import pathlib
import re
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "dashboard"))

import pages_paper  # noqa: E402
import vocab  # noqa: E402

from test_ui_pages import run, text  # noqa: E402

NUMBER = re.compile(r"\d+(?:[.,]\d+)*")


def _tex_numbers() -> set[str]:
    tex = (ROOT / "paper" / "main.tex").read_text(encoding="utf-8").replace("{,}", ",")
    return set(NUMBER.findall(tex))


def _site_numbers() -> set[str]:
    """Every number in a string or numeric literal of paper.py (the docstring excluded)."""
    tree = ast.parse((ROOT / "dashboard" / "paper.py").read_text(encoding="utf-8"))
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            found.update(NUMBER.findall(node.value))
        elif isinstance(node, ast.Constant) and isinstance(node.value, int | float):
            found.add(f"{node.value:,}")  # shown with a thousands separator, as in the paper
    return found - set(NUMBER.findall(ast.get_docstring(tree) or ""))


def test_every_number_on_the_site_is_in_the_paper():
    missing = {
        n
        for n in _site_numbers()
        if n not in _tex_numbers() and n.replace(",", "") not in _tex_numbers()
    }
    assert not missing, sorted(missing)


def test_the_site_does_not_mention_the_old_research_gaps():
    source = (ROOT / "dashboard" / "paper.py").read_text(encoding="utf-8")
    assert "Gap 1" not in source and "seven research gaps" not in source


@pytest.mark.parametrize("page", vocab.PAGES)
def test_every_page_runs(page):
    at = run(page, example=False)
    assert not at.exception, [e.value for e in at.exception]


def test_the_headline_numbers_are_on_the_pages():
    assert "1.00-1.05" in text(run("Overview", example=False))
    t = text(run("RQ1: Small vs large", example=False))
    assert "58.4" in t and "1.02 (0.89-1.15)" in t
    assert "74-76%" in text(run("RQ2: Benchmark headroom", example=False))
    assert "16-22%" in text(run("Other findings", example=False))
    assert "50,721" in text(run("Method and data", example=False))


def test_every_page_has_a_function_in_sidebar_order():
    assert list(pages_paper.PAGES) == list(vocab.PAGES)
