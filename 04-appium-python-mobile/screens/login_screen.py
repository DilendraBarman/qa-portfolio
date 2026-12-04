from appium.webdriver.common.appiumby import AppiumBy

from screens.base_screen import BaseScreen

# Accessibility ids for the Sauce Labs React Native sample app.
# Confirm them for your app version with Appium Inspector.
USERNAME = (AppiumBy.ACCESSIBILITY_ID, "test-Username")
PASSWORD = (AppiumBy.ACCESSIBILITY_ID, "test-Password")
LOGIN_BUTTON = (AppiumBy.ACCESSIBILITY_ID, "test-LOGIN")
ERROR_TEXT = (AppiumBy.XPATH, '//*[@content-desc="test-Error message"]//android.widget.TextView')


class LoginScreen(BaseScreen):
    ready_locator = LOGIN_BUTTON

    def login(self, username: str, password: str = "secret_sauce"):
        """Happy path: returns the products screen."""
        self._submit(username, password)
        from screens.products_screen import ProductsScreen
        return ProductsScreen(self.driver).wait_until_displayed()

    def login_expecting_error(self, username: str, password: str = "secret_sauce"):
        """Unhappy path: stays on this screen so the test can read the error."""
        self._submit(username, password)
        return self

    def error_message(self) -> str:
        return self.text_of(ERROR_TEXT)

    def _submit(self, username: str, password: str):
        self.type(USERNAME, username)
        self.type(PASSWORD, password)
        self.tap(LOGIN_BUTTON)
