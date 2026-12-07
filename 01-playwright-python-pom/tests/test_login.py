import pytest
from playwright.sync_api import expect

from conftest import load_json
from config.settings import settings

INVALID_LOGINS = load_json("invalid_logins.json")


@pytest.mark.smoke
def test_standard_user_can_log_in(login_page):
    """A standard user logs in and sees all six products."""
    inventory = login_page.login(settings.standard_user, settings.password)
    expect(inventory.items).to_have_count(6)


@pytest.mark.regression
@pytest.mark.parametrize("case", INVALID_LOGINS, ids=[c["id"] for c in INVALID_LOGINS])
def test_invalid_login_shows_error(login_page, case):
    """Invalid or locked-out credentials show the right error message."""
    login_page.login_expecting_error(case["username"], case["password"])
    expect(login_page.error).to_contain_text(case["error"])
