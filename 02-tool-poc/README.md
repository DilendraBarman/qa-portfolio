# 02 · Playwright vs Cypress proof of concept

CV line: *Ran proofs of concept on Playwright and Cypress to guide team tooling decisions.*

The same three scenarios are written in each tool so the comparison is fair:

1. Successful login
2. Locked-out user sees an error
3. Add to cart → checkout → order complete

```
02-tool-poc/
├── EVALUATION.md          # weighted scorecard + recommendation template
├── playwright-python/     # Playwright with pytest (matches project 01)
│   ├── pytest.ini
│   ├── requirements.txt
│   └── test_checkout.py
└── cypress/               # Cypress only supports JavaScript/TypeScript
    ├── package.json
    ├── cypress.config.js
    └── cypress/e2e/checkout.cy.js
```

## Run

```bash
cd playwright-python && pip install -r requirements.txt && playwright install chromium && pytest
# all three browsers: playwright install && pytest --browser firefox --browser webkit
cd cypress && npm install && npx cypress run
```

## Reports

Both halves produce an HTML report, so results can be compared side by side:

| | Report | Where |
|---|---|---|
| Playwright (Python) | pytest-html, with screenshot, video and trace for failures | `playwright-python/reports/report.html` |
| Cypress | mochawesome, with screenshot and video for failures | `cypress/reports/cypress-report/index.html` |

In CI, the two PoC jobs run when **QA portfolio CI** is started by hand, and both reports
are published to the project's GitHub Pages site.

Language fit is worth recording in EVALUATION.md: Playwright lets a Python team
stay in one language, while Cypress requires JavaScript or TypeScript.

## How to measure (fill in EVALUATION.md)

**Easiest:** run **Actions → PoC benchmark (Playwright vs Cypress) → Run workflow**.
Both tools run the same 3 scenarios 10 times each on identical GitHub runners, with
retries and recording off, and the run's Summary page shows a results table:
median time, fastest and slowest run, failures, and lines of test code.

To measure locally instead:

- Wall-clock time of 5 runs each: `time pytest` / `time npx cypress run`
- Flakiness: run each suite 20× (`pytest --count=20` in Playwright, a shell loop for Cypress) and count failures
- Lines of code and time-to-first-green-test for someone new to the tool
- Debugging experience: deliberately break a selector and compare the failure output
