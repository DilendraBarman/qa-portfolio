"""Automated WCAG 2.2 AA scans with axe-core.

Automated tools catch roughly a third of issues. The manual checklist in
docs/wcag-2.2-checklist.md covers the rest.
"""
import os

import pytest


def test_question_page_has_no_axe_violations(name_page, scan):
    """The question page has no WCAG 2.2 AA issues axe can detect."""
    scan(name_page)


def test_error_state_has_no_axe_violations(name_page, scan):
    """The page in its error state has no WCAG 2.2 AA issues axe can detect."""
    name_page.get_by_role("button", name="Continue").click()
    scan(name_page)


@pytest.mark.live
@pytest.mark.skipif(
    os.getenv("CI") == "true",
    reason="Live GOV.UK scans are for occasional local runs only, never CI",
)
@pytest.mark.parametrize("url", [
    "https://www.gov.uk/",
    "https://www.gov.uk/service-manual",
])
def test_live_govuk_pages(page, scan, url):
    """Real GOV.UK pages have no WCAG 2.2 AA issues axe can detect (local runs only)."""
    page.goto(url)
    scan(page)
