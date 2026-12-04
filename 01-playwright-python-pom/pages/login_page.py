from playwright.sync_api import expect

from pages.base_page import BasePage


class LoginPage(BasePage):
    path = "/"

    def __init__(self, page):
        super().__init__(page)
        self.username = page.get_by_test_id("username")
        self.password = page.get_by_test_id("password")
        self.submit = page.get_by_test_id("login-button")
        self.error = page.get_by_test_id("error")

    def should_be_loaded(self):
        expect(self.submit).to_be_visible()
        return self

    def login(self, username: str, password: str):
        """Happy path: returns the inventory page."""
        self._submit(username, password)
        from pages.inventory_page import InventoryPage  # avoid circular import
        return InventoryPage(self.page).should_be_loaded()

    def login_expecting_error(self, username: str, password: str):
        """Unhappy path: stays on the login page so the test can read the error."""
        self._submit(username, password)
        return self

    def _submit(self, username: str, password: str):
        self.username.fill(username)
        self.password.fill(password)
        self.submit.click()
