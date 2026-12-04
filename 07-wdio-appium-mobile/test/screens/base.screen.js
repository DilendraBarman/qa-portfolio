/**
 * Screen objects are the mobile equivalent of page objects.
 * Locator preference: accessibility id (~) → resource id → UiAutomator → XPath.
 */
export default class BaseScreen {
  /** @param {string} readySelector an element that proves the screen has loaded */
  constructor(readySelector) {
    this.readySelector = readySelector;
  }

  async waitUntilDisplayed() {
    await $(this.readySelector).waitForDisplayed();
    return this;
  }

  async type(selector, text) {
    const field = $(selector);
    await field.waitForDisplayed();
    await field.clearValue();
    await field.setValue(text);
  }

  async tap(selector) {
    const el = $(selector);
    await el.waitForDisplayed();
    await el.click();
  }

  /** Native swipe via the UiAutomator2 driver. */
  async swipeUp(percent = 0.75) {
    const { width, height } = await driver.getWindowSize();
    await driver.execute('mobile: swipeGesture', {
      left: width * 0.1,
      top: height * 0.2,
      width: width * 0.8,
      height: height * 0.6,
      direction: 'up',
      percent,
    });
  }

  /** Scroll until an element with this exact text is on screen. */
  scrollToText(text) {
    return $(
      'android=new UiScrollable(new UiSelector().scrollable(true))' +
        `.scrollIntoView(new UiSelector().text("${text}"))`,
    );
  }
}
