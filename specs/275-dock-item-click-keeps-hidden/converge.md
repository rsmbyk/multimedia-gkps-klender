# Converge: Dock item click keeps hidden words

**Pass**: 1 (2026-12-11)
**Outcome**: Converged — no `missing`, `partial`, `contradicts` or `unrequested` gaps in slice scope.

## What was checked

Each traceability row by its declared method, against the code in this worktree
(`static/web/display.js`, `static/web/obs-dock.js`, `static/web/projector.js`,
`tests/e2e/test_dock_item_click_keeps_hidden.py`).

| Row | Method | Evidence |
| --- | --- | --- |
| FR-001, US1/AC1, US1/AC2, SC-002 | test | `test_shown_words_stay_shown_on_screen_row_click` and the hidden screen-row test pass (module: 5 tests OK in 8.4 s) |
| FR-002, US1/AC3 | test | `test_hidden_words_stay_hidden_on_next_band_click` passes |
| US1/AC4 | test | `test_hidden_words_stay_hidden_when_item_switches_service` passes |
| FR-003, US2/AC1 | test | `test_idle_item_click_still_shows_words` passes (also passed pre-fix, as the guard requires) |
| FR-004, SC-001 | test | the hidden screen-row test's projector `words-hidden` wait and second-dock stored-state assertions pass; red before the fix at the stored-`on` poll, for the right reason |
| FR-005, US2/AC2 | inspection | `git diff` on `obs-dock.js` shows only `projectScreen` and its two item-click call sites changed; the omitted-argument default (`shown !== false`) keeps every other caller — transport, keys, the eye's resume, `applyFreshData` — byte-identical in behaviour |
| SC-003 | test | sibling suites run unchanged: 66/69 pass. The 2 remaining reds and 1 flake are below, each checked against clean `develop` |

## Findings

- **Pre-existing, reproduced on clean `develop` (detached worktree at `b889d203`), not slice gaps:**
  `test_a_wide_dock_keeps_the_picker_in_one_column` (539 ≠ 544 px row width in this environment)
  and `test_opening_the_service_on_air_enters_following` (timeout opening a service) fail
  identically without this slice's changes. `multimedia.web.test_obs_dock`'s
  `test_the_standard_properties_stay_out_of_blink` also fails on `develop` (stale 5 px scrollbar
  assertion after spec 270). Recorded here so the push-step full run is read against them;
  they belong to the existing known-red cards (ITEM-184/215/220 family), not to spec 275.
- **Flake, passes standalone on both trees:** `test_the_chevron_marks_the_state_and_the_eligible_rows`
  timed out once inside the 69-test sibling run and passes alone on this branch (2.9 s) and on
  `develop` — the known pointer-race class (ITEM-220).
- **Projector surface:** the two existing projector tests that drive `gkpsDisplay.screen`
  (`test_reopening_returns_the_window_to_the_screen_on_air`,
  `test_reopening_writes_no_display_state`) pass unchanged.

## Outcome

Converged on pass 1. Fold proceeds: `dock/R14` and `dock/R15` modified, `display-state/R2`
modified — see `fold.md`.
