# 07 · WebdriverIO + Appium mobile suite (JavaScript)

The same app and the same five tests as the Python mobile suite
([04-appium-python-mobile](../04-appium-python-mobile)), written with WebdriverIO
in plain JavaScript. Having both shows the screen-object pattern carries across
languages, and makes a fair comparison of the two approaches.

```
07-wdio-appium-mobile/
├── apps/                       # put the APK here (not committed)
├── test/
│   ├── screens/                # screen objects (mobile POM)
│   │   ├── base.screen.js      # waits, tap/type, swipe + scroll helpers
│   │   ├── login.screen.js
│   │   └── products.screen.js
│   └── specs/login.e2e.js      # login, 2 error cases, cart, scrolling
├── wdio.conf.js                # Android / UiAutomator2 capabilities, failure screenshots
└── package.json
```

## Run in the cloud (no local setup)

The `Mobile tests` workflow (`.github/workflows/mobile.yml`) downloads the app,
starts an Android emulator on GitHub's servers and runs this suite.
Push a change to this folder, or open the repo's **Actions** tab →
**Mobile tests (Android emulator)** → **Run workflow**.
Failure screenshots are attached to the run.

## Run locally (optional)

1. Install Android Studio, create an emulator (e.g. Pixel 7, API 34) and set `ANDROID_HOME`.
2. Download the Android APK from the
   [saucelabs/sample-app-mobile releases](https://github.com/saucelabs/sample-app-mobile/releases)
   into `apps/` (or set `APP_PATH`).
3. Start the emulator, then:

```bash
npm install
npm run appium:drivers     # installs the UiAutomator2 driver
npm test                   # all tests
npm run test:smoke         # tests tagged @smoke
```

You don't need to start Appium yourself: `@wdio/appium-service` starts and stops it.
Failed tests save a screenshot to `screenshots/`.

## Reports

Each run writes Allure results and JUnit XML to `reports/`. Build the HTML report with:

```bash
npm run report          # → reports/allure-report/index.html (a single file)
```

Failed tests include a screenshot of the phone. On GitHub Actions the Allure report is
uploaded as the `wdio-report` artifact and published to the project's GitHub Pages site,
and a pass/fail table is added to the run's Summary page.

## WebdriverIO vs the Python client

| | WebdriverIO (JS) | Appium Python client |
|---|---|---|
| Appium server | Started automatically by the service | Started manually |
| Waiting | Built into `expect(...)` matchers | Explicit `WebDriverWait` |
| Selectors | `~id`, `android=...`, XPath strings | `(AppiumBy.X, value)` tuples |
| Test runner | Mocha (or Jasmine / Cucumber) | pytest |
| Fits teams that... | already write JS for web/front end | already use Python |

## Notes
- Confirm locators for your app version in **Appium Inspector**.
- iOS: add a capability with `'appium:automationName': 'XCUITest'` (macOS + Xcode).
- Cloud devices: change the capabilities and connection details only; the specs stay the same.
