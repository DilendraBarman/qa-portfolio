# 03 · Playwright workflow bot

CV line: *Developed a Playwright bot to run multi-step web workflows end to end.*

Workflows are YAML, not code. The bot reads the steps, runs them in a real browser,
retries flaky steps, and leaves evidence for every run.

```
03-workflow-bot/
├── bot.py                          # runner + action registry
├── workflows/
│   ├── saucedemo_checkout.yaml     # 17-step login → checkout journey
│   └── the_internet_dynamic.yaml   # waiting for dynamically loaded content
├── tests/test_resolve.py           # unit tests (no browser needed)
└── requirements.txt
```

## Run

```bash
pip install -r requirements.txt && playwright install chromium
python bot.py workflows/saucedemo_checkout.yaml --headed --slow-mo 250
SAUCE_USER=problem_user python bot.py workflows/saucedemo_checkout.yaml
pytest tests
```

Each run writes `runs/<workflow>-<timestamp>/` containing `report.json`,
`trace.zip` (open with `playwright show-trace`), any `screenshot` steps, and
`failure.png` if a step fails.

## Adding an action

```python
@action("press")
def _press(page, step):
    page.locator(step["selector"]).press(step["key"])
```

## Ideas to extend it
- Read a CSV and run the same workflow once per row (bulk data entry testing)
- Schedule it in GitHub Actions as a synthetic monitor and alert on failure
- Add `api_call` steps to seed data before the UI journey
