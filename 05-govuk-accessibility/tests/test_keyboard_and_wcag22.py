"""Keyboard-only journey plus checks for criteria that are new in WCAG 2.2."""
from playwright.sync_api import expect

FOCUS_PROPS = ["outline-style", "outline-width", "box-shadow", "background-color"]


def computed(locator, props):
    return locator.evaluate(
        "(el, props) => { const s = getComputedStyle(el); return props.map(p => s.getPropertyValue(p)); }",
        props,
    )


def test_journey_can_be_completed_with_keyboard_only(name_page):
    """The whole journey can be completed with the keyboard alone (WCAG 2.1.1)."""
    # 2.1.1 Keyboard: first Tab lands on the skip link
    name_page.keyboard.press("Tab")
    expect(name_page.locator(".govuk-skip-link")).to_be_focused()

    name_page.keyboard.press("Enter")
    name_page.keyboard.press("Tab")
    expect(name_page.locator("#full-name")).to_be_focused()

    name_page.keyboard.type("Ada Lovelace")
    name_page.keyboard.press("Tab")
    expect(name_page.get_by_role("button", name="Continue")).to_be_focused()
    name_page.keyboard.press("Enter")
    expect(name_page.get_by_role("heading", name="Application complete")).to_be_visible()


def test_focus_is_visible_on_interactive_elements(name_page):
    """Interactive elements show a visible focus style (WCAG 2.4.7)."""
    # 2.4.7 Focus Visible: style must change when the element receives focus
    for selector in ["#full-name", ".govuk-button"]:
        el = name_page.locator(selector)
        before = computed(el, FOCUS_PROPS)
        el.focus()
        after = computed(el, FOCUS_PROPS)
        assert before != after, f"No visible focus change on {selector}"
        name_page.locator("body").click(position={"x": 1, "y": 1})


def test_focused_element_not_obscured(name_page):
    """The focused button isn't hidden off-screen on a small phone (WCAG 2.4.11)."""
    # 2.4.11 Focus Not Obscured (Minimum) — new in WCAG 2.2
    name_page.set_viewport_size({"width": 375, "height": 667})
    button = name_page.get_by_role("button", name="Continue")
    button.focus()
    box = button.bounding_box()
    assert box and box["y"] >= 0 and box["y"] + box["height"] <= 667


def test_targets_are_at_least_24px(name_page):
    """Buttons and inputs are at least 24×24px (WCAG 2.5.8)."""
    # 2.5.8 Target Size (Minimum) — new in WCAG 2.2.
    # Simplified: ignores the spacing and inline-link exceptions, so review any failure manually.
    small = []
    for el in name_page.locator("button, input, select, textarea").all():
        box = el.bounding_box()
        if box and (box["width"] < 24 or box["height"] < 24):
            small.append((el.evaluate("e => e.outerHTML.slice(0, 80)"), box))
    assert not small, f"Targets smaller than 24×24px: {small}"


def test_input_has_autocomplete_for_personal_data(name_page):
    """The name field declares its purpose with autocomplete (WCAG 1.3.5)."""
    # 1.3.5 Identify Input Purpose
    expect(name_page.locator("#full-name")).to_have_attribute("autocomplete", "name")
