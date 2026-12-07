# QA Automation Portfolio

Seven small, focused projects — one for each area of my test automation experience.
Each folder has its own README, dependencies and run instructions.

| # | Project | Stack | Evidences |
|---|---|---|---|
| 01 | [Playwright POM framework](01-playwright-python-pom) | Python, pytest, Playwright, GitHub Actions | Framework design, POM, data-driven tests, CI |
| 02 | [Playwright vs Cypress PoC](02-tool-poc) | Python, Cypress | Tool evaluation and recommendation |
| 03 | [Workflow bot](03-workflow-bot) | Python, Playwright, YAML | End-to-end multi-step automation, evidence capture |
| 04 | [Mobile suite – Python](04-appium-python-mobile) | Python, pytest, Appium (UiAutomator2) | Native Android automation, screen objects, gestures |
| 05 | [GOV.UK accessibility](05-govuk-accessibility) | Playwright, axe-core, GOV.UK Frontend | WCAG 2.2 AA, Design System patterns, Service Standard |
| 06 | [Chatbot testing](06-chatbot-testing) | Python, pytest, YAML | Conversation-flow accuracy, safety, consistency |
| 07 | [Mobile suite – WebdriverIO](07-wdio-appium-mobile) | JavaScript, WebdriverIO, Appium, Mocha | Same mobile tests in WebdriverIO, cross-language comparison |

## Repository layout

```
qa-portfolio/
├── .github/workflows/ci.yml        # one pipeline, a job per project
├── 01-playwright-python-pom/
├── 02-tool-poc/
│   ├── playwright-python/
│   └── cypress/
├── 03-workflow-bot/
├── 04-appium-python-mobile/
├── 05-govuk-accessibility/
├── 06-chatbot-testing/
└── 07-wdio-appium-mobile/
```

## CI
- **Push / PR:** POM smoke tests (Chromium + Firefox), accessibility, chatbot, bot unit tests and one bot run
- **Weekday schedule and manual runs:** full POM regression (all 10 tests); pushes run the 2 smoke tests
- **Manual:** Playwright Python PoC
- **Mobile (`mobile.yml`):** both mobile suites run on a GitHub-hosted Android emulator
  when their code changes, or on demand from the Actions tab. No local Android setup needed.
- Reports, traces, videos, screenshots and bot run artefacts are uploaded on every run

## Live test reports

**[View the latest reports →](https://dilendrabarman.github.io/qa-portfolio/)**

The **Publish test reports** workflow (`publish-reports.yml`) rebuilds the site
whenever the main CI or the mobile tests finish on `main`, using each project's latest
report: pytest-html for the Python projects and Allure for WebdriverIO. Failed web tests
include the screenshot, video and Playwright trace; failed mobile tests include a screenshot.

One-time setup: **Settings → Pages → Build and deployment → Source: GitHub Actions**.

## Practice targets
[saucedemo.com](https://www.saucedemo.com), [the-internet.herokuapp.com](https://the-internet.herokuapp.com),
the Sauce Labs sample mobile app, a local GOV.UK Frontend page, and a mock chatbot.
All are public practice sites or local fixtures.
