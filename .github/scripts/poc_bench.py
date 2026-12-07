"""Benchmark helper for the Playwright vs Cypress PoC.

bench:   run a test command once to warm up, then N measured times, recording the
         duration, exit code and JUnit pass/fail counts of every run.
    python poc_bench.py bench --runs 10 --junit "reports/junit*.xml" --clean reports \
        --out bench-playwright.json --tool "Playwright (Python)" -- python -m pytest -q

summary: turn the JSON files from `bench` into a Markdown table.
    python poc_bench.py summary bench-playwright.json bench-cypress.json \
        --loc "Playwright (Python)=02-tool-poc/playwright-python/test_checkout.py" \
        --loc "Cypress=02-tool-poc/cypress/cypress/e2e/checkout.cy.js"
"""
from __future__ import annotations

import argparse
import glob
import json
import shutil
import statistics
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path


def junit_counts(pattern: str) -> tuple[int, int]:
    tests = failures = 0
    for path in glob.glob(pattern):
        root = ET.parse(path).getroot()
        for suite in [root] if root.tag == "testsuite" else root.iter("testsuite"):
            tests += int(suite.get("tests", 0) or 0)
            failures += int(suite.get("failures", 0) or 0) + int(suite.get("errors", 0) or 0)
    return tests, failures


def bench(args) -> int:
    cmd = args.cmd[1:] if args.cmd and args.cmd[0] == "--" else args.cmd
    runs = []
    for i in range(args.runs + 1):  # run 0 is the warm-up (installs, caches, first launch)
        if args.clean:
            shutil.rmtree(args.clean, ignore_errors=True)
        start = time.perf_counter()
        code = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT).returncode
        seconds = round(time.perf_counter() - start, 2)
        tests, failures = junit_counts(args.junit)
        label = "warm-up" if i == 0 else f"run {i}/{args.runs}"
        print(f"{label}: {seconds}s, exit {code}, {tests} tests, {failures} failed", flush=True)
        if i:
            runs.append({"seconds": seconds, "exit_code": code, "tests": tests, "failures": failures})
    Path(args.out).write_text(json.dumps({"tool": args.tool, "runs": runs}, indent=2))
    return 0


def non_blank_lines(path: str) -> int:
    return sum(1 for line in Path(path).read_text().splitlines() if line.strip())


def summary(args) -> int:
    loc = dict(item.split("=", 1) for item in args.loc or [])
    rows = []
    for file in args.files:
        if not Path(file).exists():
            print(f"> ⚠️ `{file}` missing, so that tool's job probably failed.\n")
            continue
        data = json.loads(Path(file).read_text())
        runs = data["runs"]
        secs = [r["seconds"] for r in runs]
        tests = sum(r["tests"] for r in runs)
        failed = sum(r["failures"] for r in runs)
        failed_runs = sum(1 for r in runs if r["exit_code"] != 0)
        per_test = statistics.median(s / r["tests"] for s, r in zip(secs, runs) if r["tests"]) if tests else 0
        rows.append([
            data["tool"], str(len(runs)), f"{statistics.median(secs):.1f}s",
            f"{min(secs):.1f}s – {max(secs):.1f}s", f"{per_test:.1f}s",
            f"{failed} / {tests}", str(failed_runs),
            str(non_blank_lines(loc[data["tool"]])) if data["tool"] in loc else "–",
        ])

    head = ["Tool", "Runs", "Median run time", "Fastest – slowest", "Per test (median)",
            "Failed tests / total", "Failed runs", "Lines of test code"]
    out = ["## Playwright vs Cypress benchmark", "",
           "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    out += ["",
            "- Same 3 scenarios against saucedemo.com, on identical GitHub-hosted Ubuntu runners.",
            "- Playwright on Chromium; Cypress on Chrome. Retries are off for both, so every failure counts.",
            "- One warm-up run per tool is not counted. Times include each tool's start-up.",
            "- Lines of test code: non-blank lines in the spec file."]
    print("\n".join(out))
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    b = sub.add_parser("bench")
    b.add_argument("--runs", type=int, default=10)
    b.add_argument("--junit", required=True, help="glob for the JUnit files a run writes")
    b.add_argument("--clean", help="folder to delete before each run (old results)")
    b.add_argument("--out", required=True)
    b.add_argument("--tool", required=True)
    b.add_argument("cmd", nargs=argparse.REMAINDER)
    b.set_defaults(func=bench)

    s = sub.add_parser("summary")
    s.add_argument("files", nargs="+")
    s.add_argument("--loc", action="append", help='"Tool name=path/to/spec"')
    s.set_defaults(func=summary)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
