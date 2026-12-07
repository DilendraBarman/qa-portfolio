"""Same three scenarios as the Cypress and Playwright TS suites, in Python."""
import re

import pytest
from playwright.sync_api import Page, expect


@pytest.fixture(scope="session", autouse=True)
def _use_data_test_attribute(playwright):
    # saucedemo uses data-test="..." rather than Playwright's default data-testid
    playwright.selectors.set_test_id_attribute("data-test")


def login(page: Page, user: str, password: str = "secret_sauce"):
    page.goto("/")
    page.get_by_test_id("username").fill(user)
    page.get_by_test_id("password").fill(password)
    page.get_by_test_id("login-button").click()


def test_standard_user_can_log_in(page: Page):
    """A standard user logs in and lands on the products page."""
    login(page, "standard_user")
    expect(page.locator(".title")).to_have_text("Products")


def test_locked_out_user_sees_error(page: Page):
    """A locked-out user is told their account is locked."""
    login(page, "locked_out_user")
    expect(page.get_by_test_id("error")).to_contain_text(re.compile("locked out"))


def test_user_can_complete_checkout(page: Page):
    """A user buys an item and sees the order confirmation."""
    login(page, "standard_user")
    page.locator(".inventory_item", has_text="Sauce Labs Backpack") \
        .get_by_role("button", name="Add to cart").click()
    page.locator(".shopping_cart_link").click()
    page.get_by_test_id("checkout").click()
    page.get_by_test_id("firstName").fill("Ada")
    page.get_by_test_id("lastName").fill("Lovelace")
    page.get_by_test_id("postalCode").fill("SW1A 1AA")
    page.get_by_test_id("continue").click()
    page.get_by_test_id("finish").click()
    expect(page.locator(".complete-header")).to_have_text("Thank you for your order!")
