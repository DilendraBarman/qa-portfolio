from playwright.sync_api import Page, expect


class BasePage:
    """Shared behaviour for every page object.

    Rules this framework follows:
    - Page objects expose *intent* (login, add_to_cart), never raw selectors.
    - Actions that navigate return the next page object (fluent chaining).
    - Assertions live in tests, except `should_be_loaded` which guards navigation.
    """

    path: str = "/"

    def __init__(self, page: Page):
        self.page = page

    def open(self):
        self.page.goto(self.path)
        self.should_be_loaded()
        return self

    def should_be_loaded(self):
        """Override in subclasses with a check that proves the page rendered."""
        return self

    @property
    def header(self):
        return self.page.locator(".title")

    def assert_header(self, text: str):
        expect(self.header).to_have_text(text)
        return self
