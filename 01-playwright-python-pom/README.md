# 01 · Playwright + Python Page Object Model framework

CV line: *Built a reusable Playwright and Python framework from scratch using the Page Object Model, running in GitHub Actions.*

Target app: [saucedemo.com](https://www.saucedemo.com) (a public practice site).

```
01-playwright-python-pom/
├── config/settings.py        # env-driven config (no secrets in code)
├── pages/                    # one class per page, intent-level methods
│   ├── base_page.py
│   ├── login_page.py
│   ├── inventory_page.py
│   ├── cart_page.py
│   └── checkout_page.py
├── test_data/invalid_logins.json   # data-driven negative cases
├── tests/
│   ├── test_login.py
│   └── test_checkout.py
├── conftest.py               # fixtures: login_page, inventory (logged-in)
├── pytest.ini                # base_url, markers, trace/video on failure
└── requirements.txt
```

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
playwright install --with-deps chromium
pytest                         # everything
pytest -m smoke                # fast subset
pytest -n auto --browser firefox --headed
pytest --html=report.html --self-contained-html
```

Failures leave a screenshot, video and trace in `test-results/`.
Open a trace with `playwright show-trace test-results/<test>/trace.zip`.

## Design decisions worth talking about in interview

- **Fluent page objects**: `inventory.add_to_cart(...).go_to_cart().checkout()` reads like the user journey.
- **Navigation guards**: every page has `should_be_loaded()`, so a wrong page fails at the step that caused it, not three steps later.
- **No sleeps**: Playwright's auto-waiting plus web-first `expect` assertions.
- **Separate happy/unhappy methods** (`login` vs `login_expecting_error`) so return types stay honest.
- **Markers** split smoke (every push) from regression (nightly).
