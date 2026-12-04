# 05 · GOV.UK accessibility & Design System tests

CV line: *Studying the GDS Service Standard, GOV.UK Service Manual and GOV.UK Design System to apply my digital services and WCAG 2.2 experience to public sector delivery.*

A small "question page" built with GOV.UK Frontend, tested for:

- **WCAG 2.2 AA** with axe-core (including the `wcag22aa` rule tag)
- **Design System patterns**: error summary focus, `Error:` title prefix, linked error messages, confirmation panel
- **Keyboard-only** completion of the journey
- **New 2.2 criteria**: focus not obscured, 24px target size

```
05-govuk-accessibility/
├── fixtures/name-question.html     # GOV.UK Frontend page with validation
├── tests/
│   ├── test_axe_scan.py            # axe WCAG 2.2 AA (+ optional live GOV.UK pages)
│   ├── test_error_pattern.py       # Design System error pattern
│   └── test_keyboard_and_wcag22.py # keyboard, focus, target size
├── docs/wcag-2.2-checklist.md      # manual checks + Service Standard mapping
├── conftest.py
└── pytest.ini
```

## Run

```bash
pip install -r requirements.txt && playwright install chromium
pytest            # local fixture only (this is what CI runs)
pytest -m live    # scan 2 real GOV.UK pages — run locally, occasionally
```

**Live GOV.UK scans never run in CI.** They're skipped by default and also
blocked whenever `CI=true`. They only read two public pages, in line with
GOV.UK's terms. All form and journey testing uses the local fixture, never a
real government service.

The fixture loads GOV.UK Frontend CSS from a CDN, so it needs internet access.
Without the stylesheet the target-size and focus tests fail — which is a nice
demo in itself: unstyled controls are 21px tall and have no focus indicator.

## Next steps
- Build a 3–4 page journey with the GOV.UK Prototype Kit and point these tests at it
- Add a "check your answers" page and test the "Change" links
- Record a short screen-reader walkthrough and link it in the README
