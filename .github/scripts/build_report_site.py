"""Build the GitHub Pages site that shows the latest test reports.

Usage:
    python build_report_site.py <downloaded-artifacts-dir> <site-dir>

Each sub-folder of <downloaded-artifacts-dir> is one CI artifact (as written by
actions/download-artifact or `gh run download`). Artifacts that contain a
report.html are copied into <site-dir>, and an index.html is written that links
to each report with its pass/fail counts.
"""
from __future__ import annotations

import html
import json
import os
import shutil
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

# artifact name → (sort key, project, variant)
KNOWN = {
    "pom-chromium-report": ("01a", "01 · Playwright POM framework", "Chromium"),
    "pom-firefox-report": ("01b", "01 · Playwright POM framework", "Firefox"),
    "poc-playwright-report": ("02a", "02 · Tool PoC: Playwright (Python)", "Chromium, Firefox, WebKit"),
    "poc-cypress-report": ("02b", "02 · Tool PoC: Cypress", "Chrome · mochawesome report"),
    "bot-report-and-runs": ("03", "03 · Workflow bot", "Unit tests"),
    "appium-python-report": ("04", "04 · Mobile: Appium + Python", "Android emulator"),
    "accessibility-report": ("05", "05 · GOV.UK accessibility", "WCAG 2.2 AA"),
    "chatbot-report": ("06", "06 · Chatbot testing", "Conversation flows"),
    "wdio-report": ("07", "07 · Mobile: WebdriverIO + Appium", "Android emulator · Allure report"),
}


def find_report(artifact: Path) -> Path | None:
    """pytest-html: report.html · Allure: allure-report/index.html · Cypress: cypress-report/index.html"""
    for pattern in ("report.html", "allure-report/index.html", "cypress-report/index.html"):
        found = sorted(artifact.rglob(pattern))
        if found:
            return found[0]
    return None


def counts(artifact: Path, report: Path) -> dict | None:
    junits = [report.parent / "junit.xml"] if (report.parent / "junit.xml").exists() else sorted(artifact.rglob("junit*.xml"))
    if junits:
        c = {k: 0 for k in ("tests", "failures", "errors", "skipped")}
        for junit in junits:
            root = ET.parse(junit).getroot()
            for suite in [root] if root.tag == "testsuite" else root.iter("testsuite"):
                for k in c:
                    c[k] += int(suite.get(k, 0) or 0)
        c["passed"] = c["tests"] - c["failures"] - c["errors"] - c["skipped"]
        return c
    summary = report.parent / "summary.json"  # Allure's own totals
    if summary.exists():
        stats = json.loads(summary.read_text()).get("stats", {})
        bad = stats.get("failed", 0) + stats.get("broken", 0)
        return {"tests": stats.get("total", 0), "failures": bad, "errors": 0,
                "skipped": stats.get("skipped", 0), "passed": stats.get("passed", 0)}
    return None


def build(src: Path, site: Path) -> int:
    site.mkdir(parents=True, exist_ok=True)
    preview = Path(__file__).resolve().parents[1] / "site" / "preview.png"
    if preview.exists():  # social-media preview image (LinkedIn, Slack, etc.)
        shutil.copy(preview, site / "preview.png")
    cards = []
    for artifact in sorted(p for p in src.iterdir() if p.is_dir()):
        report = find_report(artifact)
        if report is None:
            continue
        shutil.copytree(artifact, site / artifact.name, dirs_exist_ok=True)
        key, project, variant = KNOWN.get(artifact.name, ("99", artifact.name, ""))
        cards.append({
            "key": key, "project": project, "variant": variant,
            "href": f"{artifact.name}/{report.relative_to(artifact).as_posix()}",
            "counts": counts(artifact, report),
        })
    cards.sort(key=lambda c: c["key"])
    (site / "index.html").write_text(render(cards), encoding="utf-8")
    print(f"Published {len(cards)} report(s) to {site}")
    return len(cards)


def render(cards: list[dict]) -> str:
    repo = os.getenv("GITHUB_REPOSITORY", "")
    server = os.getenv("GITHUB_SERVER_URL", "https://github.com")
    owner, _, name = repo.partition("/")
    site_url = f"https://{owner.lower()}.github.io/{name}/" if repo else ""
    description = ("Live results from 7 test automation projects: Playwright, Cypress, Appium, "
                   "WebdriverIO, WCAG 2.2 accessibility and AI chatbot testing, updated on every CI run.")
    social = ""
    if site_url:
        social = f"""
  <meta name="description" content="{description}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="QA Automation Portfolio · Live test reports">
  <meta property="og:description" content="{description}">
  <meta property="og:url" content="{site_url}">
  <meta property="og:image" content="{site_url}preview.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="627">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="{site_url}preview.png">"""
    sha = os.getenv("GITHUB_SHA", "")[:7]
    when = datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M UTC")

    meta = [f"Updated {when}"]
    if sha:
        meta.append(f'commit <a href="{server}/{repo}/commit/{os.getenv("GITHUB_SHA")}"><code>{sha}</code></a>')
    if repo:
        meta.append(f'<a href="{server}/{repo}/actions">CI runs</a>')
    if repo:
        meta.append(f'<a href="{server}/{repo}">source code</a>')

    rows = []
    for c in cards:
        n = c["counts"]
        if n is None:
            status, label, detail = "unknown", "Report", ""
        else:
            bad = n["failures"] + n["errors"]
            status = "fail" if bad else "pass"
            label = f"{bad} failed" if bad else "All passed"
            parts = [f"{n['passed']} passed"]
            if bad:
                parts.append(f"{bad} failed")
            if n["skipped"]:
                parts.append(f"{n['skipped']} skipped")
            detail = " · ".join(parts)
        rows.append(f"""
      <li class="card">
        <a class="card__link" href="{html.escape(c['href'])}">
          <span class="card__project">{html.escape(c['project'])}</span>
          <span class="card__variant">{html.escape(c['variant'])}</span>
        </a>
        <span class="card__status card__status--{status}">{html.escape(label)}</span>
        <span class="card__detail">{html.escape(detail)}</span>
      </li>""")

    body = "".join(rows) or '\n      <li class="card">No reports in this build.</li>'
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>QA portfolio · Test reports</title>{social}
  <style>
    :root {{
      --bg: #ffffff; --fg: #0b0c0c; --muted: #505a5f; --line: #b1b4b6; --card: #f3f2f1;
      --link: #1d70b8; --pass: #00703c; --fail: #d4351c; --focus: #ffdd00;
    }}
    @media (prefers-color-scheme: dark) {{
      :root {{
        --bg: #111315; --fg: #f3f2f1; --muted: #b1b4b6; --line: #3d4245; --card: #1c1f21;
        --link: #8fc1ec; --pass: #5bd18b; --fail: #ff8a75;
      }}
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: var(--bg); color: var(--fg);
      font: 16px/1.5 -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
    main {{ max-width: 880px; margin: 0 auto; padding: 32px 16px 56px; }}
    h1 {{ margin: 0 0 4px; font-size: 2rem; border-bottom: 4px solid var(--link); padding-bottom: 8px; }}
    .meta {{ color: var(--muted); margin: 12px 0 28px; }}
    a {{ color: var(--link); }}
    a:focus-visible {{ outline: 3px solid var(--focus); outline-offset: 2px; background: var(--focus); color: #0b0c0c; }}
    ul {{ list-style: none; padding: 0; margin: 0; display: grid; gap: 12px; }}
    .card {{ display: grid; grid-template-columns: 1fr auto; gap: 2px 16px; align-items: center;
      background: var(--card); border: 1px solid var(--line); border-radius: 6px; padding: 14px 16px; }}
    .card__link {{ grid-row: span 2; display: flex; flex-direction: column; text-decoration: none; }}
    .card__project {{ font-weight: 700; text-decoration: underline; }}
    .card__variant {{ color: var(--muted); font-size: 0.95rem; }}
    .card__status {{ font-weight: 700; justify-self: end; }}
    .card__status--pass {{ color: var(--pass); }}
    .card__status--fail {{ color: var(--fail); }}
    .card__detail {{ color: var(--muted); font-size: 0.9rem; justify-self: end; }}
    footer {{ margin-top: 32px; color: var(--muted); font-size: 0.9rem; }}
  </style>
</head>
<body>
  <main>
    <h1>QA portfolio · Test reports</h1>
    <p class="meta">{" · ".join(meta)}</p>
    <ul>{body}
    </ul>
    <footer>
      Updated after every CI and mobile run on <code>main</code>. Python projects use pytest-html, WebdriverIO uses Allure and Cypress uses mochawesome.
      Failed web tests include a screenshot, video and Playwright trace (use Chrome for video); failed mobile tests include a screenshot.
    </footer>
  </main>
</body>
</html>
"""


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    build(Path(sys.argv[1]), Path(sys.argv[2]))
