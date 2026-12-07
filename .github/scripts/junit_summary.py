"""Turn a JUnit XML results file into a Markdown table for the GitHub Actions run page.

Usage (in a workflow step):
    python junit_summary.py reports/junit.xml "Job title" >> "$GITHUB_STEP_SUMMARY"
"""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def summarise(path: Path, title: str) -> str:
    if not path.exists():
        return f"### ⚠️ {title}\n\nNo results file found at `{path}`.\n"

    root = ET.parse(path).getroot()
    suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))

    totals = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0}
    seconds = 0.0
    problems = []
    for suite in suites:
        for key in totals:
            totals[key] += int(suite.get(key, 0))
        seconds += float(suite.get("time", 0))
        for case in suite.iter("testcase"):
            issue = case.find("failure")
            if issue is None:
                issue = case.find("error")
            if issue is not None:
                reason = (issue.get("message") or "").strip().splitlines()
                problems.append((case.get("name", "?"), reason[0][:160] if reason else ""))

    passed = totals["tests"] - totals["failures"] - totals["errors"] - totals["skipped"]
    icon = "✅" if not (totals["failures"] or totals["errors"]) else "❌"

    lines = [
        f"### {icon} {title}",
        "",
        "| Passed | Failed | Errors | Skipped | Time |",
        "|---:|---:|---:|---:|---:|",
        f"| {passed} | {totals['failures']} | {totals['errors']} | {totals['skipped']} | {seconds:.1f}s |",
        "",
    ]
    if problems:
        lines += ["| Failed test | Reason |", "|---|---|"]
        lines += [f"| `{cell(name)}` | {cell(reason)} |" for name, reason in problems]
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    print(summarise(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "Test results"))
