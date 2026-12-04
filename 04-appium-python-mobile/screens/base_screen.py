"""Screen objects are the mobile equivalent of page objects.

Locators are (strategy, value) tuples. Preference order for stability:
accessibility id → resource id → UiAutomator selector → XPath (last resort).
"""
from appium.webdriver.common.appiumby import AppiumBy
from appium.webdriver.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config.capabilities import EXPLICIT_WAIT

Locator = tuple[str, str]


class BaseScreen:
    ready_locator: Locator  # an element that proves the screen has loaded

    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.wait = WebDriverWait(driver, EXPLICIT_WAIT)

    # --- waits & lookups ---
    def wait_until_displayed(self):
        self.visible(self.ready_locator)
        return self

    def visible(self, locator: Locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def clickable(self, locator: Locator):
        return self.wait.until(EC.element_to_be_clickable(locator))

    def is_displayed(self, locator: Locator) -> bool:
        elements = self.driver.find_elements(*locator)
        return bool(elements) and elements[0].is_displayed()

    # --- actions ---
    def tap(self, locator: Locator):
        self.clickable(locator).click()

    def type(self, locator: Locator, text: str):
        field = self.visible(locator)
        field.clear()
        field.send_keys(text)

    def text_of(self, locator: Locator) -> str:
        return self.visible(locator).text

    # --- gestures (UiAutomator2 "mobile:" commands) ---
    def swipe_up(self, percent: float = 0.75):
        size = self.driver.get_window_size()
        self.driver.execute_script("mobile: swipeGesture", {
            "left": size["width"] * 0.1, "top": size["height"] * 0.2,
            "width": size["width"] * 0.8, "height": size["height"] * 0.6,
            "direction": "up", "percent": percent,
        })

    def scroll_to_text(self, text: str):
        return self.driver.find_element(
            AppiumBy.ANDROID_UIAUTOMATOR,
            "new UiScrollable(new UiSelector().scrollable(true))"
            f'.scrollIntoView(new UiSelector().text("{text}"))',
        )
