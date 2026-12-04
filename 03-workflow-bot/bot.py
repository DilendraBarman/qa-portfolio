"""YAML-driven Playwright bot that runs multi-step web workflows end to end.

Each workflow is a YAML file of steps (goto, fill, click, expect_text, ...).
The bot retries flaky steps, records a trace, screenshots failures and writes
a JSON run report, so a non-coder can add a workflow without touching Python.

Usage:
    python bot.py workflows/saucedemo_checkout.yaml
    python bot.py workflows/saucedemo_checkout.yaml --headed --slow-mo 300

Only point this at sites you own or have permission to automate.
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Callable

import yaml
from playwright.sync_api import Page, expect, sync_playwright

log = logging.getLogger("bot")

# ${VAR} or ${VAR:-default} → environment variable, so secrets stay out of YAML
ENV_PATTERN = re.compile(r"\$\{(\w+)(?::-([^}]*))?\}")


def resolve(value):
    if not isinstance(value, str):
        return value

    def sub(match):
        name, default = match.group(1), match.group(2)
        if name in os.environ:
            return os.environ[name]
        if default is not None:
            return default
        raise KeyError(f"Environment variable {name} is not set")

    return ENV_PATTERN.sub(sub, value)


# ---------- action registry ----------
ACTIONS: dict[str, Callable[[Page, dict], None]] = {}


def action(name: str):
    def register(fn):
        ACTIONS[name] = fn
        return fn
    return register


@action("goto")
def _goto(page, step):
    page.goto(resolve(step["url"]))


@action("fill")
def _fill(page, step):
    page.locator(step["selector"]).fill(resolve(step["value"]))


@action("click")
def _click(page, step):
    page.locator(step["selector"]).click()


@action("select")
def _select(page, step):
    page.locator(step["selector"]).select_option(label=resolve(step["label"]))


@action("wait_for")
def _wait_for(page, step):
    page.locator(step["selector"]).wait_for(state=step.get("state", "visible"))


@action("expect_text")
def _expect_text(page, step):
    expect(page.locator(step["selector"])).to_contain_text(resolve(step["text"]))


@action("expect_url")
def _expect_url(page, step):
    expect(page).to_have_url(re.compile(step["pattern"]))


@action("screenshot")
def _screenshot(page, step):
    page.screenshot(path=step["_run_dir"] / f"{step['name']}.png", full_page=True)


# ---------- runner ----------
def run_step(page: Page, step: dict, retries: int) -> dict:
    kind = step["action"]
    if kind not in ACTIONS:
        raise ValueError(f"Unknown action '{kind}'. Known: {sorted(ACTIONS)}")

    attempts = step.get("retries", retries) + 1
    for attempt in range(1, attempts + 1):
        started = time.perf_counter()
        try:
            ACTIONS[kind](page, step)
            return {"name": step["name"], "action": kind, "status": "passed",
                    "attempts": attempt, "ms": round((time.perf_counter() - started) * 1000)}
        except Exception as exc:  # noqa: BLE001 - we re-raise after the last attempt
            log.warning("Step '%s' attempt %d/%d failed: %s", step["name"], attempt, attempts, exc)
            if attempt == attempts:
                raise
            time.sleep(1)


def run_workflow(path: Path, headed: bool, slow_mo: int, out_root: Path) -> int:
    workflow = yaml.safe_load(path.read_text())
    run_dir = out_root / f"{workflow['name']}-{datetime.now():%Y%m%d-%H%M%S}"
    run_dir.mkdir(parents=True, exist_ok=True)

    report = {"workflow": workflow["name"], "started": datetime.now().isoformat(), "steps": []}
    status = "passed"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not headed, slow_mo=slow_mo)
        context = browser.new_context(base_url=workflow.get("base_url"))
        context.tracing.start(screenshots=True, snapshots=True)
        page = context.new_page()
        page.set_default_timeout(workflow.get("timeout_ms", 10_000))

        try:
            for i, step in enumerate(workflow["steps"], 1):
                step.setdefault("name", f"{i:02d}-{step['action']}")
                step["_run_dir"] = run_dir
                log.info("▶ %s", step["name"])
                report["steps"].append(run_step(page, step, workflow.get("retries", 1)))
        except Exception as exc:  # noqa: BLE001
            status = "failed"
            report["error"] = str(exc).splitlines()[0]
            page.screenshot(path=run_dir / "failure.png", full_page=True)
            log.error("✖ Workflow failed: %s", report["error"])
        finally:
            context.tracing.stop(path=run_dir / "trace.zip")
            browser.close()

    report.update(status=status, finished=datetime.now().isoformat())
    (run_dir / "report.json").write_text(json.dumps(report, indent=2))
    log.info("%s Workflow %s — artefacts in %s", "✔" if status == "passed" else "✖", status, run_dir)
    return 0 if status == "passed" else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("workflow", type=Path)
    parser.add_argument("--headed", action="store_true")
    parser.add_argument("--slow-mo", type=int, default=0)
    parser.add_argument("--out", type=Path, default=Path("runs"))
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    return run_workflow(args.workflow, args.headed, args.slow_mo, args.out)


if __name__ == "__main__":
    sys.exit(main())
