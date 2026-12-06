# Tasks: Rail tooltip delay

**Spec**: `specs/268-rail-tooltip-delay/spec.md`
**Plan**: `specs/268-rail-tooltip-delay/plan.md`
**Verification split**: 8 test · 6 inspection · 0 manual

## Phase 1 — Setup

- [X] T001 [P] Inspect the ignore files; no new entry is needed for `specs/268-rail-tooltip-delay/preview/`.

## Phase 2 — Foundational

- [X] T002 Inspect `tests/e2e/test_reading.py` and confirm the existing 650 ms tooltip assertion is the regression baseline; no new fixture is introduced.

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: a reader hovering a main rail tile sees its label after 150 ms, not 600 ms.
**Independent test**: read `data-tip-open` at 75 ms and 150 ms after pointer entry on a rail button.

- [X] T003 [US1] Write a failing `test_rail_tooltip_opens_at_150ms_and_not_at_75ms` in `tests/e2e/test_reading.py` for FR-001, SC-001, US1/AC1 and US1/AC2.
- [X] T004 [US1] Change `HOVER_DELAY` from 600 to 150 in `static/web/reading.js` so T003 passes.
- [X] T005 [US1] Inspect the unchanged tooltip CSS and the `hideTip` dismissal calls in `reading.js` for FR-003 and FR-005.

## Phase 4 — US2 (P2)

**Goal**: the mini book-tip follows the same 150 ms delay from the same constant.
**Independent test**: in mini mode, read `#ftip.show` at 75 ms and 150 ms after pointer entry on a book tile.

- [X] T006 [US2] Write a failing `test_mini_book_tip_opens_at_150ms` in `tests/e2e/test_reading.py` for FR-002, SC-002 and US2/AC1.
- [X] T007 [US2] Confirm the shared `HOVER_DELAY` edit makes T006 pass without a second constant.
- [X] T008 [US2] Inspect the `nav !== 'mini'` guard in `showTileTip` for US2/AC2.

## Phase 5 — Edge and Polish

- [X] T009 [P] Inspect the touch guard, `:focus-visible` branch, pointerleave/blur/Escape paths and reduced-motion CSS for FR-004 and the edge cases; no edit.
- [X] T010 [P] Run the unchanged `test_sim_codes_titles_labels_and_fallback_follow_selected_edition` scenario to prove SC-003.
- [X] T011 [P] Inspect `git diff --name-only`: only `static/web/reading.js`, `tests/e2e/test_reading.py`, the spec pack, card and board row.

## Phase 6 — Delivery (each step waits for its own owner word)

- [ ] T012 Converge against the traceability table and Fold `reading/R76`; write `converge.md` and `fold.md`; make the first commit only when green.
- [ ] T013 Pre-merge delivery commit: re-read `origin/develop:VERSION`, stamp `1.38.1` (retake if taken), add the `CHANGELOG.md` line, close `ITEM-289` and move its board row.
- [ ] T014 On the `push` word: open the PR as a draft, write the card's `pr:` and move it to `In review` in its own commit, with the `board:item` anchor if one is opened.
- [ ] T015 On the `merge` word: update the PR body to the card's `Done` state and squash-merge with the explicit body.

## Phase 7 — Convergence

Pass 1 on 2026-12-06 found no gaps; no convergence tasks were appended. See `converge.md`.
