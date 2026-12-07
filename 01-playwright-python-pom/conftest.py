import json
from pathlib import Path

import pytest

from config.settings import settings
from pages import LoginPage

DATA_DIR = Path(__file__).parent / "test_data"

# HTML report enhancements (screenshots, descriptions, tags, environment)
pytest_plugins = ["reporting"]


@pytest.fixture(scope="session", autouse=True)
def _use_data_test_attribute(playwright):
    # saucedemo uses data-test="..." rather than Playwright's default data-testid
    playwright.selectors.set_test_id_attribute("data-test")


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "viewport": {"width": 1280, "height": 800}}


@pytest.fixture(autouse=True)
def _default_timeout(page):
    page.set_default_timeout(settings.default_timeout_ms)


@pytest.fixture
def login_page(page) -> LoginPage:
    return LoginPage(page).open()


@pytest.fixture
def inventory(login_page):
    """Logged-in starting point for any test that doesn't test login itself."""
    return login_page.login(settings.standard_user, settings.password)


def load_json(name: str):
    return json.loads((DATA_DIR / name).read_text())
