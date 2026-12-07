"""Enhancements to the pytest-html report. The same file is used in every Python project.

- Title from `report_title` in pytest.ini, and a tidy Environment table
- "Description" column taken from each test's docstring
- "Tags" column showing the project's own markers (smoke, regression, ...)
- For every failed test: the page URL (web) or an embedded screenshot (mobile).
  For web tests, pytest-playwright adds its own screenshot, trace and video.
"""
import html
import platform

import pytest
import pytest_html
from pytest_metadata.plugin import metadata_key

BUILT_IN_MARKERS = {"parametrize", "skip", "skipif", "xfail", "usefixtures", "filterwarnings"}
_CONFIG = None


def pytest_addoption(parser):
    parser.addini("report_title", "Title shown at the top of the HTML report", default="Test report")


def pytest_html_report_title(report):
    if _CONFIG is not None:
        report.title = _CONFIG.getini("report_title")


@pytest.hookimpl(trylast=True)  # run after pytest-metadata has filled in its defaults
def pytest_configure(config):
    global _CONFIG
    _CONFIG = config
    if metadata_key not in config.stash:
        return
    meta = config.stash[metadata_key]
    for noisy in ("Packages", "Plugins", "Platform", "JAVA_HOME"):
        meta.pop(noisy, None)
    base_url = _option(config, "base_url") or _ini(config, "base_url")
    if base_url:
        meta["Site under test"] = base_url
    meta["Python"] = platform.python_version()
    meta["OS"] = f"{platform.system()} {platform.release()}"


def pytest_collection_modifyitems(config, items):
    """List browsers only when the collected tests actually drive a browser."""
    if metadata_key not in config.stash:
        return
    if any("page" in item.fixturenames for item in items):
        browsers = _option(config, "browser") or ["chromium"]
        config.stash[metadata_key]["Browsers"] = ", ".join(browsers)


def pytest_html_results_table_header(cells):
    cells.insert(2, "<th>Description</th>")
    cells.insert(3, "<th>Tags</th>")


def pytest_html_results_table_row(report, cells):
    cells.insert(2, f"<td>{html.escape(getattr(report, 'description', ''))}</td>")
    cells.insert(3, f"<td>{html.escape(getattr(report, 'tags', ''))}</td>")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    docstring = (getattr(item.function, "__doc__", None) or "").strip()
    report.description = docstring.splitlines()[0] if docstring else ""
    report.tags = ", ".join(
        sorted({m.name for m in item.iter_markers() if m.name not in BUILT_IN_MARKERS})
    )

    if report.when == "call" and report.failed:
        extras = getattr(report, "extras", [])
        extras.extend(_failure_evidence(item))
        report.extras = extras

    # pytest-playwright attaches the video to the teardown report (inner hook, so it
    # has already run by this point). Swap it for a player that actually plays.
    if report.when == "teardown":
        report.extras = [_playable(extra) for extra in getattr(report, "extras", [])]


def _playable(extra):
    """pytest-html's built-in media viewer sets the video's <source> after the page
    has loaded but never reloads the player, so videos sit at 0:00 and won't play.
    Show each video in a plain <video> element instead, which browsers load normally."""
    if extra.get("format_type") != pytest_html.extras.FORMAT_VIDEO:
        return extra
    content = extra.get("content") or ""
    mime = extra.get("mime_type") or "video/webm"
    self_contained = bool(_CONFIG and _option(_CONFIG, "self_contained_html"))
    src = f"data:{mime};base64,{content}" if self_contained else content
    name = html.escape(extra.get("name") or "Video")
    # Inline !important: pytest-html's script adds class="hidden" to the first <video>
    # in each result (meant for its own viewer), which would otherwise hide this one.
    return pytest_html.extras.html(
        f'<div class="failure-video"><p><strong>{name}</strong></p>'
        f'<video controls muted preload="metadata" style="display:block !important; width:640px; max-width:100%;" '
        f'src="{html.escape(src, quote=True)}"></video></div>'
    )


def _failure_evidence(item):
    """Extra evidence for a failed test, depending on what automation it used.

    Web (Playwright `page`): pytest-playwright already attaches the screenshot,
    trace and video, so we only add the page URL.
    Mobile (Appium `driver`): nothing else attaches evidence, so we add a screenshot.
    """
    page = item.funcargs.get("page")
    driver = item.funcargs.get("driver")
    try:
        if page is not None and not page.is_closed():
            return [pytest_html.extras.url(page.url, "Page URL at failure")]
        if driver is not None:
            return [pytest_html.extras.png(driver.get_screenshot_as_base64(), "Screen at failure")]
    except Exception:  # noqa: BLE001 - never let reporting hide the real failure
        pass
    return []


def _option(config, name):
    try:
        return config.getoption(name)
    except ValueError:
        return None


def _ini(config, name):
    try:
        return config.getini(name)
    except ValueError:
        return None
