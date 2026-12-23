# Convergence: Escape or right-click cancels a reorder drag

**Spec**: `specs/308-drag-cancel-escape-right-button/spec.md`
**Passes**: 1 of 3

## Pass 1 — 2026-12-23

Checked against `plan.md`'s traceability table, row by row, by each row's
declared method (`test` throughout):

| Requirement | Evidence |
| --- | --- |
| FR-001 | `test_escape_cancels_a_row_drag_and_posts_nothing` — red before (ghost count 1 after Escape), green after; sidebar + stage order, numbers, no request, reload agrees, next drag drops |
| FR-002 | `test_right_button_cancels_a_row_drag_and_posts_nothing` — red before (ghost survived the right press), green after; both releases inert, no navigation/flash |
| FR-003 | `test_escape_cancels_a_verse_drag_and_posts_nothing` — red before, green after; compact undone (`is-compact` 0, add row visible), numbers 1–3 |
| FR-004 | `test_right_button_cancels_a_verse_drag_and_posts_nothing` — red before, green after |
| FR-005 | `test_pointercancel_restores_a_verse_drag_and_posts_nothing` — red before (dragged order kept and written), green after; server order untouched |
| FR-006 | `tests/e2e/test_drawer_shell.py` re-run green inside the 87-test regression batch; the new listeners return early while `drag` is null |
| FR-007 | `test_reorder.py` + `test_mobile_verses.py` + `test_stage_keyboard.py` re-run green (87 tests with the drawer suite); new `test_dragging_a_verse_grip_reorders_at_once` pins the desktop drop |

Inspection sweep for unrequested scope: `grep setPointerCapture static/web`
finds only these two reorder engines (plus scrollbar thumbs and media seek
bars, which are not reorder grabs) — no third surface was missed, and no code
outside `reorder.js` / `songs_verse.js` changed. The unit lane was not run:
this slice touches no Python, and its behaviour is browser-only by the repo's
TDD block.

One mid-pass correction, already in the code: the click-swallow is armed on
*every* cancel, not only moved ones, so releasing after an early Escape (the
spec's edge case) cannot follow the row's link either. The four targeted
entries cases were re-run green after it.

| Gap | Type | Requirement | Evidence |
| --- | --- | --- | --- |
| — none — | | | |

**Outcome**: Converged — nothing remains. No `## Phase N: Convergence` tasks
appended.

## Accepted gaps

None.

| Gap | Type | Severity | Accepted on |
| --- | --- | --- | --- |
