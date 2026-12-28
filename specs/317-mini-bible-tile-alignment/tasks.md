# Tasks: align the mini Bible book and chapter tiles

**Spec**: `specs/317-mini-bible-tile-alignment/spec.md`
**Plan**: `specs/317-mini-bible-tile-alignment/plan.md`
**Verification split**: 9 test · 5 inspection · 0 manual
**Order run**: sequential, single thread — T001 → T002 → T003 → T004 → T005 (no `[P]` tasks; the test task must land before the CSS edit by TDD-01)

## Phase 1 — Setup

- [X] T001 Move card ITEM-348 `ready → in-progress` in `backlog/board.md` and its frontmatter (Implement entry, C-SDD-BOARD)

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: mini book and chapter tile tops coincide at rest (delta 0px, both themes), pitches and tile size unchanged.
**Independent test**: `test_first_tops_coincide_and_pitches_hold_at_rest` — red at +3px on the base rule, green after T003.

- [X] T002 [US1] Write the failing E2E module `tests/e2e/test_bible_mini_tile_alignment.py`: Bible fixtures (both testaments, one book with 5 chapters), open a chapter page, collapse the panel via `#panelCollapse`, assert first-top delta 0px, 44×44px tiles, 60px pitches with the 62px seam step, dark-theme delta 0px, and `.ch__body` padding-top 3px with first-tile focus at scrollTop 0. Run it and read the failure (TDD-02).
- [X] T003 [US1] Make it pass with the least change: in `static/styles/design/components.css`, `[data-nav="mini"] .panel__body` padding `0 0 8px` → `3px 0 8px`. Nothing else.

## Phase 4 — US2 + US3 guards (P2)

**Goal**: `reading/R52` reserve and all out-of-scope surfaces provably unchanged.
**Independent test**: the module's reserve test stays green; inspection rows checked against the diff and the open-state readout.

- [X] T004 [US2] Confirm by inspection: diff touches no `.ch__body` line (song mode shares the declaration); the reserve test's green run is the evidence.
- [X] T005 [US3] Confirm by inspection: open-state `#panelBody` computed padding-top still 0px (readout during the E2E session, before collapse); no ≤720px rule lines in the diff.

## Phase 5 — Polish

- [X] T006 Run the targeted module green, re-run the preview toggle readouts (before +3px with the override off is production CSS in the page; after = 0px), and run the neighbouring sidebar suites that share `.panel__body` (`tests.e2e.test_sidebar_keyboard`, `tests.e2e.test_reading` sidebar cases) for regressions.

## Phase 6 — Convergence

- Pass 1 (`converge.md`): all 14 traceability rows met by their declared method; 0 gaps.
  New module red at exactly +3px on the base rule, 3/3 green after T003; neighbours
  (sidebar keyboard + reading mini cases) 13/13 green. Converged. Version/changelog
  remain the pre-merge delivery step (VER-04), deliberately not claimed here.
