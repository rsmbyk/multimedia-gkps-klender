# Tasks: Escape or right-click cancels a reorder drag

**Spec**: `specs/308-drag-cancel-escape-right-button/spec.md`
**Plan**: `specs/308-drag-cancel-escape-right-button/plan.md`
**Verification split**: 11 test · 0 inspection · 0 manual
**Bump**: `patch` (declared at Plan; applied pre-merge with the changelog line)

## Phase 1 — Setup

- [X] T001 Confirm the worktree `../multimedia-gkps-klender-308` on branch `feat/308-drag-cancel-escape-right-button` off `develop`; main checkout untouched (GIT-01, GIT-02).
- [X] T002 Card ITEM-332 created and moved Backlog → Speccing → Ready at gate 1, anchor issue #977 written to `issue:` (BRD-10).

## Phase 2 — Foundational (failing tests first, TDD-01/02)

- [X] T003 Write the failing test for FR-001 in `tests/e2e/test_reorder.py`: drag the first contents row over the third, press Escape; assert pre-drag sidebar + stage order and numbers, ghost 0, no reorder request, reload unchanged. Read the failure before implementing.
- [X] T004 Write the failing test for FR-002 beside it: same drag, right-button press; assert the same restore, no context menu effect, and neither releasing button afterwards posts or navigates.
- [X] T005 Create `tests/e2e/test_verse_reorder.py` (desktop context, ordinary song, 3 verses) with the failing FR-003 case: grip-drag verse 1 past verse 3, Escape; assert original order, full lines and add row back, no reorder request.
- [X] T006 Add the failing FR-004 case (right-button press) and the failing FR-005 case (`pointercancel` mid-drag restores, server untouched) to `tests/e2e/test_verse_reorder.py`.

## Phase 3 — US1: a grabbed service entry can be put back (P1) 🎯 MVP

**Goal**: Escape and the right button cancel an entries drag with no write.
**Independent test**: T003 + T004 green; T008 keeps every existing drop case green.

- [X] T007 [US1] Make FR-001 pass in `static/web/reorder.js`: capture-phase `keydown` Escape while `drag` — consume the key, call `cancelDrag()`, and set `swallow` when the drag had moved (D001, D002).
- [X] T008 [US1] Make FR-002 pass: right-button `pointerdown`/`contextmenu` while `drag` cancels and consumes; a `button === 2` `pointerup` while `drag` cancels instead of dropping (D004). Re-run T003+T004, then the whole `test_reorder.py`.

## Phase 4 — US2: a grabbed song verse can be put back (P1)

**Goal**: Escape and the right button cancel a verse drag with no write; an abandoned verse drag restores.
**Independent test**: T005 + T006 green; the phone hold suite (`test_mobile_verses.py`) stays green.

- [X] T009 [US2] Make FR-003 pass in `static/web/songs_verse.js`: capture `drag.order` (verse elements at grab); add `cancelDrag()` — clear ghost, restore elements into their slots, `setCompact(false)`, repaint numbers, clear arranging state and the `touchmove` guard — and call it from the Escape listener (D002).
- [X] T010 [US2] Make FR-004/FR-005 pass: right-press/`contextmenu` while `drag` cancels the same way; reroute `pointercancel` from `endDrag(null)` to `cancelDrag()` (D003, D004). Re-run `test_verse_reorder.py` and `test_mobile_verses.py`.

## Phase 5 — US3: a completed drop is untouched (P2)

**Goal**: drops and keyboard moves keep their single-write behaviour.
**Independent test**: T011 green with no new failures against the `develop` baseline.

- [X] T011 [US3] Re-run `test_reorder.py`, `test_verse_reorder.py`, `test_mobile_verses.py`, `test_stage_keyboard.py` and the Escape-ownership cases in `test_drawer_shell.py` (FR-006, FR-007); record any pre-existing reds against unmodified `develop` rather than fixing them here.

## Phase 6 — Polish

- [X] T012 Write `analysis.md` (artifact SHAs, metrics, findings with dispositions, one-line History).
- [X] T013 Converge against the traceability table; append `## Phase 7: Convergence` tasks only if gaps appear.
- [X] T014 Fold the typed delta into `docs/spec/reading.md` (R40, R60 modified; slices header gains `308-drag-cancel-escape-right-button`) and write `fold.md`.
- [X] T015 Move ITEM-332 to In progress on the board (same PR diff), then commit at Fold with a green suite (GIT-06); report and ask before any push (GIT-07, SDD-27).
