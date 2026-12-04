import BaseScreen from './base.screen.js';
import ProductsScreen from './products.screen.js';

// Accessibility ids for the Sauce Labs React Native sample app.
// Confirm them for your app version with Appium Inspector.
const SELECTORS = {
  username: '~test-Username',
  password: '~test-Password',
  loginButton: '~test-LOGIN',
  errorText: '//*[@content-desc="test-Error message"]//android.widget.TextView',
};

class LoginScreen extends BaseScreen {
  constructor() {
    super(SELECTORS.loginButton);
  }

  get errorText() {
    return $(SELECTORS.errorText);
  }

  /** Happy path: returns the products screen once it has loaded. */
  async login(username, password = 'secret_sauce') {
    await this.submit(username, password);
    return ProductsScreen.waitUntilDisplayed();
  }

  /** Unhappy path: stays on this screen so the test can read the error. */
  async loginExpectingError(username, password = 'secret_sauce') {
    await this.submit(username, password);
    return this;
  }

  async submit(username, password) {
    await this.type(SELECTORS.username, username);
    await this.type(SELECTORS.password, password);
    await this.tap(SELECTORS.loginButton);
  }
}

export default new LoginScreen();
