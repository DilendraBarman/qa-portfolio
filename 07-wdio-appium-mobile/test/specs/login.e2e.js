import { expect } from '@wdio/globals';
import { APP_PACKAGE } from '../../wdio.conf.js';
import LoginScreen from '../screens/login.screen.js';

describe('Mobile login and cart', () => {
  beforeEach(async () => {
    // Restart the app so every test starts on a clean login screen
    await driver.terminateApp(APP_PACKAGE);
    await driver.activateApp(APP_PACKAGE);
    await LoginScreen.waitUntilDisplayed();
  });

  it('logs in a standard user @smoke', async () => {
    const products = await LoginScreen.login('standard_user');
    await expect(products.title).toBeDisplayed();
  });

  const invalidLogins = [
    { username: 'locked_out_user', error: 'locked out' },
    { username: 'not_a_user', error: 'do not match' },
  ];

  for (const { username, error } of invalidLogins) {
    it(`shows an error for ${username}`, async () => {
      await LoginScreen.loginExpectingError(username);
      await expect(LoginScreen.errorText).toHaveText(expect.stringContaining(error));
    });
  }

  it('adds an item to the cart @smoke', async () => {
    const products = await LoginScreen.login('standard_user');
    await products.addFirstItemToCart();
    await expect(products.cartBadge).toHaveText('1');
  });

  it('scrolls to a product lower in the list', async () => {
    const products = await LoginScreen.login('standard_user');
    await expect(products.scrollToProduct('Test.allTheThings() T-Shirt (Red)')).toBeDisplayed();
  });
});
