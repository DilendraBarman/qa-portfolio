from datetime import datetime
from pathlib import Path

import pytest
from appium import webdriver

from config.capabilities import APP_PACKAGE, APP_PATH, APPIUM_SERVER, android_options
from screens import LoginScreen

# HTML report enhancements (descriptions, tags, environment, failure evidence)
pytest_plugins = ["reporting"]

SCREENSHOTS = Path(__file__).parent / "screenshots"


@pytest.fixture(scope="session")
def driver():
    """One Appium session for the whole run (starting a session is slow)."""
    if not APP_PATH.exists():
        pytest.exit(f"App not found at {APP_PATH}. Download the APK into apps/ (see README).")
    drv = webdriver.Remote(APPIUM_SERVER, options=android_options())
    yield drv
    drv.quit()


@pytest.fixture
def login_screen(driver, request):
    """Restart the app so every test starts on a clean login screen."""
    driver.terminate_app(APP_PACKAGE)
    driver.activate_app(APP_PACKAGE)
    yield LoginScreen(driver).wait_until_displayed()

    # Screenshot on failure
    report = getattr(request.node, "rep_call", None)
    if report and report.failed:
        SCREENSHOTS.mkdir(exist_ok=True)
        driver.save_screenshot(str(SCREENSHOTS / f"{request.node.name}-{datetime.now():%H%M%S}.png"))


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Expose each test's result to fixtures (used for failure screenshots)."""
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)
