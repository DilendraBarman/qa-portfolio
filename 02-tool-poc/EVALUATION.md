# Tooling PoC: Playwright vs Cypress

**Decision needed:** which end-to-end tool should the team standardise on?
**Date:** 7 December 2026 · **Author:** Dilendra Barman

## Summary

**Recommendation: Playwright (Python).** Both tools passed every test in a fair head-to-head
(0 failures in 30 tests each), so the choice comes down to fit. Playwright was about
**3.8× faster** per suite run, covers **Safari's engine (WebKit)** as well as Chromium and
Firefox, and lets a **Python-first team** stay in one language. Cypress's interactive
runner remains the better debugging experience.

Weighted score: **Playwright 90 / 95**, **Cypress 67 / 95**.

## Context

- **Team language skills:** Python first (the rest of this portfolio is Python), some JavaScript.
- **Browsers we must support:** Chrome, Edge, Firefox and Safari. GOV.UK services are expected
  to work in Safari on macOS and iOS.
- **Needs:** multi-page journeys, possible cross-domain sign-in (e.g. GOV.UK One Login),
  API calls to set up test data, network mocking for error states.
- **CI:** GitHub Actions.
- **What was compared:** the same 3 scenarios (login, locked-out user, full checkout) against
  saucedemo.com, written in each tool. Code: [`playwright-python/`](playwright-python) and
  [`cypress/`](cypress).

## Measurements

From the **PoC benchmark** workflow (`.github/workflows/poc-benchmark.yml`): each tool ran the
suite once to warm up, then 10 measured times, on identical GitHub-hosted Ubuntu runners.
Retries and video/trace recording were off for both, so every failure counts and neither
tool paid for recording.

| Metric | Playwright (Python) | Cypress |
|---|---|---|
| Median suite time (3 tests, incl. start-up) | **1.8 s** | 6.9 s |
| Fastest – slowest run | 1.8 – 2.1 s | 6.9 – 7.1 s |
| Median time per test | **0.6 s** | 2.3 s |
| Failed tests in 10 repeated runs | **0 / 30** | **0 / 30** |
| Failed runs | 0 / 10 | 0 / 10 |
| Lines of test code (non-blank) | 34 | **30** |
| Browser used | Chromium | Chrome |

Notes:
- Times include each tool's start-up. Cypress starts its own app and bundles the spec before
  any test runs, so part of the gap is a fixed cost per run. On a large suite the
  difference per test would be smaller than 3.8×, but Playwright would still be faster.
- Both tools were steady: run times barely varied, and nothing failed.
- Cypress needed slightly less code. The Playwright file also contains the fixture that tells
  Playwright to use saucedemo's `data-test` attributes.

## Scorecard (1 = poor, 5 = excellent)

| Criterion | Weight | Playwright | Cypress | Evidence / notes |
|---|---|---|---|---|
| Cross-browser coverage (Chromium, Firefox, WebKit) | 3 | 5 | 3 | Playwright runs Chromium, Firefox and WebKit; the PoC CI job runs all three. Cypress supports Chrome-family browsers and Firefox; WebKit support is experimental, which matters for Safari users. |
| Language support for our team | 3 | 5 | 2 | Playwright has official Python, JS/TS, Java and .NET APIs, so this team stays in Python. Cypress is JavaScript/TypeScript only. |
| Reliability (failures in repeated runs) | 3 | 5 | 5 | 0 failures in 30 tests for both, with retries off. |
| Execution speed / parallelism in CI | 2 | 5 | 3 | Median 1.8 s vs 6.9 s per suite run. Playwright's parallel runs and sharding are built in and free; Cypress parallelisation across machines relies on the paid Cypress Cloud. |
| Debugging (trace viewer vs time-travel runner) | 2 | 4 | 5 | Playwright's trace viewer shows every step, snapshot and network call, and works on CI failures. Cypress's interactive runner, with time travel over each command, is the nicer experience while writing tests. |
| Multi-tab, iframes, multiple origins | 2 | 5 | 3 | Playwright handles several tabs and domains in one test. Cypress needs `cy.origin()` for other domains and does not support multiple tabs. |
| API testing & network mocking | 2 | 4 | 4 | Both are strong: Playwright's request context and `page.route()`, and Cypress's `cy.request()` and `cy.intercept()`. |
| Learning curve / docs / community | 1 | 4 | 4 | Both have good docs and large communities. Locally, Cypress's default Electron browser crashed on macOS ("Terminating renderer for bad IPC message") until I switched to Chrome; Playwright needed only `pip install` plus a browser download. |
| Licensing & cost of parallel/dashboard features | 1 | 5 | 3 | Both are free, open source (MIT). Cypress's dashboard, analytics and cross-machine parallelisation are part of the paid Cypress Cloud. |
| **Weighted total** (max 95) | | **90** | **67** | |

## Recommendation

**Standardise on Playwright with Python.**

1. **It fits the team and the users.** It keeps the team in one language, and it is the only
   one of the two that properly covers Safari's engine. That matters for public-sector
   services, which must work on iPhones and Macs.
2. **It is faster in CI,** about 3.8× per suite run here, with parallel runs and sharding
   included for free.
3. **It handles complex journeys** such as cross-domain sign-in and multiple tabs, which
   Cypress either restricts or doesn't support.

**Risks and mitigations:**
- *Team familiarity:* developers who already know Cypress lose its interactive runner.
  Mitigation: use Playwright's UI mode and trace viewer, and pair on the first tests.
- *Small sample:* this PoC is 3 scenarios on one practice site. Mitigation: re-run the
  benchmark on a slice of the real service before committing fully.

**Re-check in 6 months:** whether Cypress's WebKit support has left experimental status,
and how the suite times compare at larger suite sizes.

## Things kept honest

- Both tools ran the same scenarios, on the same runner type, against the same site,
  with retries and recording off.
- Each tool got one uncounted warm-up run.
- Times include each tool's start-up, which favours Playwright on a tiny suite (see the note
  under Measurements).
- Workarounds needed: Cypress's Electron browser failed locally on macOS, so local Cypress
  runs used Chrome. No other workarounds were needed for these scenarios.
