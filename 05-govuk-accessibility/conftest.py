from pathlib import Path

import pytest
from axe_playwright_python.sync_playwright import Axe

# HTML report enhancements (descriptions, tags, environment, failure evidence)
pytest_plugins = ["reporting"]

FIXTURES = Path(__file__).parent / "fixtures"

# Rule tags up to and including WCAG 2.2 AA
WCAG_22_AA = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]


@pytest.fixture(scope="session")
def axe():
    return Axe()


@pytest.fixture
def name_page(page):
    page.goto((FIXTURES / "name-question.html").as_uri())
    return page


@pytest.fixture
def scan(axe):
    """Run axe against the current page and fail with a readable summary."""

    def _scan(page, *, tags=WCAG_22_AA):
        results = axe.run(page, options={"runOnly": {"type": "tag", "values": tags}})
        violations = results.response["violations"]
        summary = "\n".join(
            f"- [{v['impact']}] {v['id']}: {v['help']} ({len(v['nodes'])} node(s)) {v['helpUrl']}"
            for v in violations
        )
        assert not violations, f"{len(violations)} accessibility violation(s):\n{summary}"
        return results

    return _scan
