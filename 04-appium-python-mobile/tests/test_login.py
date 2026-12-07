import pytest


@pytest.mark.smoke
def test_standard_user_can_log_in(login_screen):
    """A standard user logs in and sees the products screen."""
    products = login_screen.login("standard_user")
    assert products.is_loaded()


@pytest.mark.parametrize("username, expected", [
    ("locked_out_user", "locked out"),
    ("not_a_user", "do not match"),
])
def test_invalid_login_shows_error(login_screen, username, expected):
    """Invalid or locked-out users see the right error message."""
    login_screen.login_expecting_error(username)
    assert expected in login_screen.error_message()


@pytest.mark.smoke
def test_add_item_to_cart(login_screen):
    """Adding a product updates the cart badge to 1."""
    products = login_screen.login("standard_user").add_first_item_to_cart()
    assert products.cart_count() == "1"


def test_can_scroll_to_product_lower_in_list(login_screen):
    """Scrolling reaches a product near the bottom of the list."""
    products = login_screen.login("standard_user")
    product = products.scroll_to_product("Test.allTheThings() T-Shirt (Red)")
    assert product.is_displayed()
