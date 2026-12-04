from playwright.sync_api import expect

from pages.base_page import BasePage


class InventoryPage(BasePage):
    path = "/inventory.html"

    def __init__(self, page):
        super().__init__(page)
        self.items = page.locator(".inventory_item")
        self.cart_badge = page.locator(".shopping_cart_badge")
        self.cart_link = page.locator(".shopping_cart_link")
        self.sort = page.get_by_test_id("product-sort-container")

    def should_be_loaded(self):
        expect(self.header).to_have_text("Products")
        return self

    def item(self, name: str):
        return self.items.filter(has_text=name)

    def add_to_cart(self, *names: str):
        for name in names:
            self.item(name).get_by_role("button", name="Add to cart").click()
        return self

    def sort_by(self, option_label: str):
        self.sort.select_option(label=option_label)
        return self

    def prices(self) -> list[float]:
        return [float(t.strip("$")) for t in self.page.locator(".inventory_item_price").all_inner_texts()]

    def go_to_cart(self):
        self.cart_link.click()
        from pages.cart_page import CartPage
        return CartPage(self.page).should_be_loaded()
