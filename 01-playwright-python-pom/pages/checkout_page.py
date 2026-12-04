from playwright.sync_api import expect

from pages.base_page import BasePage


class CheckoutPage(BasePage):
    """Covers the three checkout steps: details, overview, complete."""

    path = "/checkout-step-one.html"

    def __init__(self, page):
        super().__init__(page)
        self.first_name = page.get_by_test_id("firstName")
        self.last_name = page.get_by_test_id("lastName")
        self.postcode = page.get_by_test_id("postalCode")
        self.continue_button = page.get_by_test_id("continue")
        self.finish_button = page.get_by_test_id("finish")
        self.error = page.get_by_test_id("error")
        self.total = page.locator(".summary_total_label")
        self.complete_header = page.locator(".complete-header")

    def should_be_loaded(self):
        expect(self.header).to_have_text("Checkout: Your Information")
        return self

    def enter_details(self, first: str, last: str, postcode: str):
        self.first_name.fill(first)
        self.last_name.fill(last)
        self.postcode.fill(postcode)
        self.continue_button.click()
        return self

    def finish(self):
        self.finish_button.click()
        return self
