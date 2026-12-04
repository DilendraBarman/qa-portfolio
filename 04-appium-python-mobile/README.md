# 04 · Appium + Python mobile practice suite

Native Android automation with the Appium Python client and pytest,
using the same screen-object pattern as the web POM framework (project 01).

Target app: the Sauce Labs sample React Native app.

```
04-appium-python-mobile/
├── apps/                        # put the APK here (not committed)
├── config/capabilities.py       # UiAutomator2 options, env-driven
├── screens/                     # screen objects (mobile POM)
│   ├── base_screen.py           # waits, tap/type, swipe + scroll helpers
│   ├── login_screen.py
│   └── products_screen.py
├── tests/test_login.py          # login, errors, cart, scrolling
├── conftest.py                  # Appium session, app reset, failure screenshots
├── scripts/run_ci.sh            # start Appium, wait, run pytest (used by CI)
├── pytest.ini
└── requirements.txt
```

## Run in the cloud (no local setup)

The `Mobile tests` workflow (`.github/workflows/mobile.yml`) downloads the app,
starts an Android emulator on GitHub's servers and runs this suite.
Push a change to this folder, or open the repo's **Actions** tab →
**Mobile tests (Android emulator)** → **Run workflow**.
The HTML report, Appium log and any failure screenshots are attached to the run.

## Run locally (optional)

1. **Android SDK & emulator:** install Android Studio, create an emulator
   (e.g. Pixel 7, API 34) and set `ANDROID_HOME`.
2. **Appium server** (it runs on Node.js even though the tests are Python):
   ```bash
   npm install -g appium
   appium driver install uiautomator2
   appium            # leave running in its own terminal
   ```
3. **App:** download the Android APK from the
   [saucelabs/sample-app-mobile releases](https://github.com/saucelabs/sample-app-mobile/releases)
   into `apps/`, and set `APP_PATH` if the filename differs.
4. **Tests:**
   ```bash
   pip install -r requirements.txt
   pytest                     # all tests
   pytest -m smoke            # quick subset
   pytest --html=report.html --self-contained-html
   ```

Failed tests save a screenshot to `screenshots/`.

## Configuration
Set these as environment variables or in a `.env` file:
`APPIUM_SERVER`, `DEVICE_NAME`, `PLATFORM_VERSION`, `APP_PATH`, `APP_PACKAGE`, `APP_ACTIVITY`, `EXPLICIT_WAIT`.

## Notes
- Locators differ between app versions; confirm them in **Appium Inspector** first.
- Prefer accessibility ids → resource ids → UiAutomator → XPath (last resort).
- iOS: add `XCUITestOptions` in `config/capabilities.py` (needs macOS + Xcode).
- Cloud devices (BrowserStack / Sauce Labs): change `APPIUM_SERVER` and the options only; tests stay the same.
