from playwright.sync_api import expect

from pages.base_page import BasePage


class CartPage(BasePage):
    path = "/cart.html"

    def __init__(self, page):
        super().__init__(page)
        self.lines = page.locator(".cart_item")
        self.checkout_button = page.get_by_test_id("checkout")

    def should_be_loaded(self):
        expect(self.header).to_have_text("Your Cart")
        return self

    def item_names(self) -> list[str]:
        return self.page.locator(".inventory_item_name").all_inner_texts()

    def checkout(self):
        self.checkout_button.click()
        from pages.checkout_page import CheckoutPage
        return CheckoutPage(self.page).should_be_loaded()
