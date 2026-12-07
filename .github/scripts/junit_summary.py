"""Turn JUnit XML results into a Markdown table for the GitHub Actions run page.

Usage (in a workflow step):
    python junit_summary.py reports/junit.xml "Job title" >> "$GITHUB_STEP_SUMMARY"
    python junit_summary.py "reports/junit-*.xml" "Job title" >> "$GITHUB_STEP_SUMMARY"

The first argument is a file path or a glob pattern (quote it); all matching
files are added together.
"""
import glob
import sys
import xml.etree.ElementTree as ET


def cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def summarise(pattern: str, title: str) -> str:
    files = sorted(glob.glob(pattern))
    if not files:
        return f"### ⚠️ {title}\n\nNo results file found at `{pattern}`.\n"

    totals = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0}
    seconds = 0.0
    problems = []
    for path in files:
        root = ET.parse(path).getroot()
        suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
        for suite in suites:
            for key in totals:
                totals[key] += int(suite.get(key, 0) or 0)
            seconds += float(suite.get("time", 0) or 0)
            for case in suite.iter("testcase"):
                issue = case.find("failure")
                if issue is None:
                    issue = case.find("error")
                if issue is not None:
                    reason = (issue.get("message") or issue.text or "").strip().splitlines()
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
    print(summarise(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "Test results"))
