import pytest
from playwright.sync_api import expect

BACKPACK = "Sauce Labs Backpack"
BIKE_LIGHT = "Sauce Labs Bike Light"


@pytest.mark.smoke
def test_user_can_buy_two_items(inventory):
    cart = inventory.add_to_cart(BACKPACK, BIKE_LIGHT).go_to_cart()
    assert sorted(cart.item_names()) == sorted([BACKPACK, BIKE_LIGHT])

    checkout = cart.checkout().enter_details("Ada", "Lovelace", "SW1A 1AA")
    expect(checkout.total).to_contain_text("$")
    checkout.finish()
    expect(checkout.complete_header).to_have_text("Thank you for your order!")


@pytest.mark.regression
def test_cart_badge_counts_items(inventory):
    inventory.add_to_cart(BACKPACK)
    expect(inventory.cart_badge).to_have_text("1")
    inventory.add_to_cart(BIKE_LIGHT)
    expect(inventory.cart_badge).to_have_text("2")


@pytest.mark.regression
def test_checkout_requires_postcode(inventory):
    checkout = inventory.add_to_cart(BACKPACK).go_to_cart().checkout()
    checkout.enter_details("Ada", "Lovelace", "")
    expect(checkout.error).to_contain_text("Postal Code is required")


@pytest.mark.regression
@pytest.mark.parametrize("label, reverse", [("Price (low to high)", False), ("Price (high to low)", True)])
def test_sort_by_price(inventory, label, reverse):
    prices = inventory.sort_by(label).prices()
    assert prices == sorted(prices, reverse=reverse)
