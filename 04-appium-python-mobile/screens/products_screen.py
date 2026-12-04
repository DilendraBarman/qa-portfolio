from appium.webdriver.common.appiumby import AppiumBy

from screens.base_screen import BaseScreen

TITLE = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("PRODUCTS")')
ADD_TO_CART = (AppiumBy.ACCESSIBILITY_ID, "test-ADD TO CART")
CART_BADGE = (AppiumBy.XPATH, '//*[@content-desc="test-Cart"]//android.widget.TextView')


class ProductsScreen(BaseScreen):
    ready_locator = TITLE

    def is_loaded(self) -> bool:
        return self.is_displayed(TITLE)

    def add_first_item_to_cart(self):
        self.visible(ADD_TO_CART)
        self.driver.find_elements(*ADD_TO_CART)[0].click()
        return self

    def cart_count(self) -> str:
        return self.text_of(CART_BADGE)

    def scroll_to_product(self, name: str):
        return self.scroll_to_text(name)
