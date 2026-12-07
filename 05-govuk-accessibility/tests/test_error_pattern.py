"""Checks the page follows the GOV.UK Design System error summary / error message pattern."""
import re

from playwright.sync_api import expect


def submit_empty(page):
    page.get_by_role("button", name="Continue").click()


def test_title_is_prefixed_with_error(name_page):
    """On error, the page title starts with 'Error:'."""
    submit_empty(name_page)
    expect(name_page).to_have_title(re.compile(r"^Error: "))


def test_error_summary_receives_focus(name_page):
    """On error, focus moves to the error summary."""
    submit_empty(name_page)
    expect(name_page.locator(".govuk-error-summary")).to_be_focused()


def test_summary_link_moves_focus_to_field(name_page):
    """The error summary link moves focus to the field with the problem."""
    submit_empty(name_page)
    name_page.get_by_role("link", name="Enter your full name").click()
    expect(name_page.get_by_label("What is your full name?")).to_be_focused()


def test_error_message_is_associated_with_input(name_page):
    """The inline error is linked to the input for screen readers."""
    submit_empty(name_page)
    field = name_page.locator("#full-name")
    expect(field).to_have_attribute("aria-describedby", "full-name-error")
    # Screen readers announce "Error: Enter your full name" via the visually hidden prefix
    expect(name_page.locator("#full-name-error")).to_have_text("Error: Enter your full name")


def test_summary_and_inline_messages_match(name_page):
    """Error summary and inline error say the same thing."""
    submit_empty(name_page)
    summary_text = name_page.locator(".govuk-error-summary__list a").inner_text()
    inline_text = name_page.locator("#full-name-error").inner_text().replace("Error:", "").strip()
    assert summary_text == inline_text


def test_valid_answer_shows_confirmation_panel(name_page):
    """A valid answer shows the GOV.UK confirmation panel."""
    name_page.get_by_label("What is your full name?").fill("Ada Lovelace")
    name_page.get_by_role("button", name="Continue").click()
    expect(name_page.get_by_role("heading", name="Application complete")).to_be_visible()
