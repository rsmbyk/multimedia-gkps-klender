# Tasks: Media Library row buttons hide again after the preview closes

**Spec**: `specs/304-media-row-preview-focus/spec.md`
**Plan**: `specs/304-media-row-preview-focus/plan.md`
**Verification split**: 13 test · 0 inspection · 0 manual

Run order actually used (one agent, one thread): diagnosis tests were
written and run red first, the candidate fix was then applied in the
worktree for the live preview (spec §Assumptions), and both cases were
re-run green. `[P]` is not used — every task here touches the same two
files or depends on the previous one.

## Phase 1 — Setup

- [X] T001 Cut `fix/304-media-row-preview-focus` in its own worktree from `origin/develop` (re-checked: spec 303 and ITEM-325 already landed in #764, so 304 / ITEM-326 are next free), card ITEM-326 created, and the targeted E2E lane verified runnable (`tests.e2e.test_media_row_actions`, baseline click case green in ~1.3s).

## Phase 2 — US1 (P1) 🎯 MVP

**Goal**: A pointer-opened preview leaves no stuck buttons: after close, with the pointer off the row, its buttons measure opacity 0 / no pointer response with no extra click.
**Independent test**: `test_closing_a_pointer_opened_preview_hides_the_row_buttons_again` — red before the fix (opacity `'1'`, row focused non-quiet, not hovered), green after.

- [X] T002 [US1] Write the failing test first in `tests/e2e/test_media_row_actions.py::test_closing_a_pointer_opened_preview_hides_the_row_buttons_again` (`FR-001`, `US1/AC1`–`US1/AC3`, `SC-001`): click a row, Escape-close, move the pointer to (5,5), assert not hovered, opacity `'0'`, `pointer-events: none`. Confirmed red on unmodified code with the measured state in SC-001.
- [X] T003 [US1] Land the implementation: row-targeted quiet restoration for `data-row-opener` triggers in `static/web/preview.js` (`FR-001`), and the quiet-excluding reveal pair in `static/styles/design/components.css` (`FR-003`) — no other production file changes.
- [X] T004 [P] [US1] Answer `/transfers` in the E2E mock companion (`research.md` D003) so the 2-second handoff poll no longer exits every row mid-test; re-confirm T002 red without the production fix and green with it.

## Phase 3 — US2 (P1)

**Goal**: A keyboard-opened preview returns visible focus to the row itself — buttons painted, Arrow keys walking rows.
**Independent test**: `test_closing_a_keyboard_opened_preview_keeps_the_row_buttons_visible` — green before and after the fix (the outcome is preserved; the mechanism becomes explicit).

- [X] T005 [US2] Write `test_closing_a_keyboard_opened_preview_keeps_the_row_buttons_visible` (`FR-002`, `US2/AC1`, `SC-002`): focus the row, Enter, Escape, assert opacity `'1'` without hover, `activeElement` is the row, Arrow Down lands on the next row's SHA.
- [X] T006 [US2] Run T002 + T005 green with the T003 fix (3.8s, OK), then the whole `tests.e2e.test_media_row_actions` file: 13/14 pass locally; the available-online glyph case fails its 10s wait identically with the fix stashed (baseline recorded in spec §Assumptions), so it is not this slice's regression.

## Phase 4 — Polish & Delivery

- [X] T007 Ran the neighbouring preview suites for FR-004: `test_tatib_hover` modal-focus subset 6/6 green; `test_entry_preview` full file locally 21 run with geometry/timing failures outside the restoration path (recorded in `converge.md`).
- [X] T008 Converged (pass 1, `converge.md`) and Folded: modified `media-library/R9` block in `docs/spec/media-library.md`, `fold.md` written; the Fold commit carries this landed state, with the declared `patch` bump (`1.50.0` → `1.50.1`) and its `CHANGELOG.md` **[Unreleased]** line in the pre-merge delivery commit. Push only on the owner's word.
