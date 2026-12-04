"""Device and app settings. Override any of them with environment variables
(or a .env file) to switch emulator, real device or cloud device farm."""
import os
from pathlib import Path

from appium.options.android import UiAutomator2Options
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[1]

APPIUM_SERVER = os.getenv("APPIUM_SERVER", "http://127.0.0.1:4723")
APP_PACKAGE = os.getenv("APP_PACKAGE", "com.swaglabsmobileapp")
APP_ACTIVITY = os.getenv("APP_ACTIVITY", "com.swaglabsmobileapp.MainActivity")
APP_PATH = Path(os.getenv("APP_PATH", PROJECT_ROOT / "apps" / "Android.SauceLabs.Mobile.Sample.app.apk"))
EXPLICIT_WAIT = int(os.getenv("EXPLICIT_WAIT", "15"))


def android_options() -> UiAutomator2Options:
    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.device_name = os.getenv("DEVICE_NAME", "Android Emulator")
    if version := os.getenv("PLATFORM_VERSION"):
        options.platform_version = version
    options.app = str(APP_PATH)
    options.app_package = APP_PACKAGE
    options.app_wait_activity = APP_ACTIVITY
    options.new_command_timeout = 240
    options.auto_grant_permissions = True
    # Generous timeouts: CI emulators are slower than a local machine
    options.set_capability("appium:uiautomator2ServerInstallTimeout", 120_000)
    options.set_capability("appium:adbExecTimeout", 60_000)
    options.set_capability("appium:androidInstallTimeout", 180_000)
    return options
