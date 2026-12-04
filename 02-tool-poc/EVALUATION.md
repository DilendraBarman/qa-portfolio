# Tooling PoC: Playwright vs Cypress

**Decision needed:** which end-to-end tool should the team standardise on?
**Date:** ____ **Author:** ____

## Context
- Team language skills: ____ (e.g. Python + JS)
- Browsers we must support: ____
- Needs: multi-tab / multi-domain flows? file downloads? API setup in tests? mobile web?
- CI: GitHub Actions

## Scorecard (1 = poor, 5 = excellent)

| Criterion | Weight | Playwright | Cypress | Evidence / notes |
|---|---|---|---|---|
| Cross-browser coverage (Chromium, Firefox, WebKit) | 3 | | | |
| Language support for our team | 3 | | | |
| Reliability (failures in 20 repeated runs) | 3 | | | |
| Execution speed / parallelism in CI | 2 | | | |
| Debugging (trace viewer vs time-travel runner) | 2 | | | |
| Multi-tab, iframes, multiple origins | 2 | | | |
| API testing & network mocking | 2 | | | |
| Learning curve / docs / community | 1 | | | |
| Licensing & cost of parallel/dashboard features | 1 | | | |
| **Weighted total** | | | | |

## Measurements

| Metric | Playwright | Cypress |
|---|---|---|
| Median suite time (5 runs) | | |
| Failures in 20 repeated runs | | |
| Lines of test code (3 scenarios) | | |
| Time to first passing test (new starter) | | |

## Recommendation
State the choice, the top 2–3 reasons, the risks, and what you'd re-check in 6 months.

## Things to keep honest
- Run both on the same CI runner type, same app, same scenarios.
- Note anything you had to work around (e.g. cross-origin limits, iframe handling) — those are the real cost.
