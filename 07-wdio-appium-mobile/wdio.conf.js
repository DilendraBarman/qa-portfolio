import fs from 'node:fs';
import path from 'node:path';

export const APP_PACKAGE = process.env.APP_PACKAGE ?? 'com.swaglabsmobileapp';
const APP_PATH = path.resolve(
  process.env.APP_PATH ?? './apps/Android.SauceLabs.Mobile.Sample.app.apk',
);

export const config = {
  runner: 'local',
  port: 4723,
  specs: ['./test/specs/**/*.e2e.js'],
  maxInstances: 1,

  capabilities: [
    {
      platformName: 'Android',
      'appium:automationName': 'UiAutomator2',
      'appium:deviceName': process.env.DEVICE_NAME ?? 'Android Emulator',
      ...(process.env.PLATFORM_VERSION && { 'appium:platformVersion': process.env.PLATFORM_VERSION }),
      'appium:app': APP_PATH,
      'appium:appPackage': APP_PACKAGE,
      'appium:appWaitActivity': 'com.swaglabsmobileapp.MainActivity',
      'appium:autoGrantPermissions': true,
      'appium:newCommandTimeout': 240,
      // Generous timeouts: CI emulators are slower than a local machine
      'appium:uiautomator2ServerInstallTimeout': 120000,
      'appium:adbExecTimeout': 60000,
      'appium:androidInstallTimeout': 180000,
    },
  ],
  connectionRetryTimeout: 180000,

  logLevel: 'warn',
  waitforTimeout: 15000,
  connectionRetryCount: 2,

  // Starts and stops the Appium server for you
  services: [['appium', { command: 'appium' }]],

  framework: 'mocha',
  reporters: [
    'spec',
    // Allure: rich HTML report (built afterwards with `npm run report`).
    // Screenshots taken in afterTest are attached to the failed test automatically.
    ['allure', {
      outputDir: 'reports/allure-results',
      disableWebdriverStepsReporting: true,
      disableWebdriverScreenshotsReporting: false,
    }],
    // JUnit XML: used for the pass/fail table on the GitHub Actions summary page
    ['junit', {
      outputDir: 'reports',
      outputFileFormat: ({ cid }) => `junit-${cid}.xml`,
    }],
  ],
  mochaOpts: { ui: 'bdd', timeout: 120000 },

  onPrepare() {
    if (!fs.existsSync(APP_PATH)) {
      throw new Error(`App not found at ${APP_PATH}. Download the APK into apps/ (see README).`);
    }
  },

  async afterTest(test, _context, { passed }) {
    if (!passed) {
      fs.mkdirSync('./screenshots', { recursive: true });
      const name = test.title.replace(/[^a-z0-9]+/gi, '-').toLowerCase();
      await driver.saveScreenshot(`./screenshots/${name}-${Date.now()}.png`);
    }
  },
};
