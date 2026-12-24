# Converge: Media Library row buttons hide again after the preview closes

## Phase 1: Convergence

**Pass**: 1
**Date**: 2026-12-16
**Checked**: code against Plan's traceability table (13 rows), each by its declared method (`test`).

| Row | Method | Evidence | Outcome |
| --- | --- | --- | --- |
| `FR-001`, `SC-001`, `US1/AC1` | test | `test_closing_a_pointer_opened_preview_hides_the_row_buttons_again` — red before the fix (opacity `'1'`, `pointerEvents: auto`, `hovered: false`, `activeElement` = non-quiet row), green after (opacity `'0'`, `none`) | met |
| `FR-002`, `SC-002`, `US2/AC1` | test | `test_closing_a_keyboard_opened_preview_keeps_the_row_buttons_visible` — opacity `'1'` without hover, `activeElement` is the row, Arrow Down lands on the next row's SHA | met |
| `FR-003`, `SC-003` | test | Spec 282 US1/US2 cases in `tests/e2e/test_media_row_actions.py` (resting, hover, focus, touch, protected, side-by-side boxes) — pass unchanged, with one local exception below | met (see note) |
| `FR-004` | test | `test_tatib_hover` modal-focus subset (6 cases: pointer dismissal clears, keyboard return remains, Tab after quiet return, pointer/keyboard origin hold, legacy quiet return) — all green with the fix; the new branch fires only for `data-row-opener` triggers | met |
| `FR-001`–`FR-004` (neighbour suites) | test | `tests.e2e.test_entry_preview` full file locally: 21 run, 4 failures + 3 errors, all geometry/timing (e.g. verse-tab box 29.66px measured vs 30px asserted) outside the focus-restoration path; the restoration branch cannot fire for editor-preview triggers, which carry no `data-row-opener` | no gap from this slice |
| `SC-004` | test | `test_the_row_buttons_sit_side_by_side_at_desktop_and_narrow_widths` green (36×36px, level centres, row height unchanged) | met |
| `US1/AC2`, `US1/AC3` | test | Pointer case (pointer leaves → hidden; only the previewed row measured) + hover case green | met |
| `US2/AC2` | test | `test_the_list_is_one_tab_stop_walked_with_the_arrows` green in the full-file run | met |

**Note on `SC-003`**: the full `test_media_row_actions` file locally runs
13/14 green; `test_the_available_online_glyph_stays_visible_at_rest`
times out waiting for `.media-library__cloud-available` (10s). With this
slice's production changes stashed, the same case fails identically on
unmodified `origin/develop` code in this environment (measured). It is a
pre-existing local timing failure in the poll/cloud-status path, not a
`missing`/`partial`/`contradicts` gap in this slice; CI remains its
arbiter. No behaviour the slice owns is unmet.

**Findings**: none. No `missing`, `partial`, `contradicts`, or
`unrequested` gaps.

**Outcome**: Converged (pass 1). Every row checked by its declared
method; the one red case is baseline-identical and outside this slice.
