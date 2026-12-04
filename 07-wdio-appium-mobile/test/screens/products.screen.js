import BaseScreen from './base.screen.js';

const SELECTORS = {
  title: 'android=new UiSelector().text("PRODUCTS")',
  addToCart: '~test-ADD TO CART',
  cartBadge: '//*[@content-desc="test-Cart"]//android.widget.TextView',
};

class ProductsScreen extends BaseScreen {
  constructor() {
    super(SELECTORS.title);
  }

  get title() {
    return $(SELECTORS.title);
  }

  get cartBadge() {
    return $(SELECTORS.cartBadge);
  }

  async addFirstItemToCart() {
    await $(SELECTORS.addToCart).waitForDisplayed();
    const buttons = await $$(SELECTORS.addToCart);
    await buttons[0].click();
    return this;
  }

  scrollToProduct(name) {
    return this.scrollToText(name);
  }
}

export default new ProductsScreen();
