# WCAG 2.2 + GOV.UK manual test checklist

Automated scans miss most issues. Use this alongside the tests in `tests/`.

## New in WCAG 2.2 (A / AA)

| Criterion | Level | How to test | Automated here? |
|---|---|---|---|
| 2.4.11 Focus Not Obscured (Minimum) | AA | Tab through at 320px and 1280px; sticky headers/cookie banners must not fully hide focus | Partly (`test_focused_element_not_obscured`) |
| 2.5.7 Dragging Movements | AA | Anything draggable has a single-pointer alternative (buttons) | No |
| 2.5.8 Target Size (Minimum) | AA | Targets ≥ 24×24 CSS px, or enough spacing | Partly (`test_targets_are_at_least_24px`) |
| 3.2.6 Consistent Help | A | Help/contact links appear in the same place on every page | No |
| 3.3.7 Redundant Entry | A | Users aren't asked for the same info twice in one journey | No |
| 3.3.8 Accessible Authentication (Minimum) | AA | No cognitive test to sign in; paste and password managers allowed | No |

(4.1.1 Parsing was removed in 2.2.)

## Always check manually
- [ ] Screen reader pass: NVDA + Firefox/Chrome, VoiceOver + Safari (macOS and iOS)
- [ ] Zoom to 400% / 320px width — no horizontal scroll, nothing lost (1.4.10 Reflow)
- [ ] Text spacing bookmarklet (1.4.12)
- [ ] Windows high contrast / forced colours
- [ ] Page titles unique and descriptive; "Error: " prefix on validation failure
- [ ] Error messages follow Design System wording ("Enter your full name", not "Invalid input")
- [ ] One thing per page; question as the `<h1>` label

## Service Standard points this project evidences

| Point | How |
|---|---|
| 5. Make sure everyone can use the service | WCAG 2.2 AA scans, keyboard and focus tests in CI |
| 8. Iterate and improve frequently | Checks run on every pull request, so regressions are caught before release |
| 11. Choose the right tools and technology | PoC-based tool choice (project 02) |
| 12. Make new source code open | Public repo |
| 13. Use and contribute to open standards, common components and patterns | Tests assert GOV.UK Design System patterns (error summary, panel, skip link) |
| 14. Operate a reliable service | Synthetic journey bot (project 03) can run on a schedule |

References: GOV.UK Service Manual – *Testing for accessibility*; GOV.UK Design System – *Error summary*, *Error message*, *Question pages*.
