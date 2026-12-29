# Tasks: Escape minimizes the Bible book sidebar

**Spec**: `specs/319-escape-minimizes-bible-sidebar/spec.md`
**Plan**: `specs/319-escape-minimizes-bible-sidebar/plan.md`
**Order used**: one agent, one thread — T001 → T023. `[P]` means order-independent, not concurrent.
New test rows are written failing then made green; unchanged regression rows are confirmed on
base and after (no new failing test exists).

## Setup

- [ ] T001 [P] [US1] Baseline: on the live page at 1440 × 900, confirm the current Escape outcomes for an Alkitab book row, an empty/with-text filter, a contents row, `#read`, a Kidung/Tata Ibadah row, the ≤1272px stack, and a dialog; run the existing 1024px, contents, stage, filter and dialog Escape cases green. Paths: `static/web/reading.js`, `tests/e2e/test_drawer_shell.py`, `tests/e2e/test_reading.py`.

## Foundational

- [ ] T002 [P] [US1] Add the book-index page setup and the mini-row focus helper to the drawer E2E file; confirm the search-rail test's current one-Escape expectation. Paths: `tests/e2e/test_drawer_shell.py`, `tests/e2e/test_reading.py`.

## Implementation — US1

- [ ] T003 [P] [US1] Write a failing test for US1/AC1: open Alkitab, focus a book row, Escape → `data-nav=mini`, `data-ch=open`, focus the Alkitab rail tile. Path: `tests/e2e/test_drawer_shell.py`.
- [ ] T004 [P] [US1] Make US1/AC1 pass: the document `panel` branch minimizes on Alkitab `open`; leave the contents/stage/other-section branches intact. Path: `static/web/reading.js`.
- [ ] T005 [P] [US1] Write a failing test for US1/AC2: from `mini`, focus a mini book row, Escape → `data-nav=closed`, `data-ch=open`, focus the rail tile. Path: `tests/e2e/test_drawer_shell.py`.
- [ ] T006 [P] [US1] Make US1/AC2 pass: the branch closes from `mini`; do not collapse the chapter list. Path: `static/web/reading.js`.
- [ ] T007 [P] [US1] Write a failing test for US1/AC3: a Bible book-index page with its chapter list open, a book row focused, Escape → `mini`/`open`/rail. Path: `tests/e2e/test_drawer_shell.py`.
- [ ] T008 [P] [US1] Make US1/AC3 pass: the branch is page-state-independent (Alkitab + open), so the index page follows. Path: `static/web/reading.js`.
- [ ] T009 [P] [US1] Write a failing test for US1/AC4: the empty book filter focused, Escape → `mini`/`open`/rail. Path: `tests/e2e/test_drawer_shell.py`.
- [ ] T010 [P] [US1] Make US1/AC4 pass: the empty filter delegates to the document branch (no filter-handler change needed). Path: `static/web/reading.js`.
- [ ] T011 [P] [US1] Confirm US1/AC5: the existing filter-text test is green on base and after; it clears and closes nothing. No new test — the behaviour is unchanged. Path: `tests/e2e/test_drawer_shell.py`.

## Implementation — US2

- [ ] T012 [P] [US2] Confirm US2/AC5: the existing Tata Ibadah first-list test is green before/after; it closes and leaves the contents open. No new test. Path: `tests/e2e/test_drawer_shell.py`.
- [ ] T013 [P] [US2] Confirm US2/AC6: the existing contents-focused test is green before/after; only the contents closes. No new test. Path: `tests/e2e/test_drawer_shell.py`.
- [ ] T014 [P] [US2] Confirm US2/AC7: the existing stage test is green before/after; nothing closes. No new test. Path: `tests/e2e/test_drawer_shell.py`.
- [ ] T015 [P] [US2] Confirm US2/AC8: the existing dialog test is green before/after; the dialog owns Escape. No new test. Path: `tests/e2e/test_drawer_shell.py` / `test_editor.py`.
- [ ] T016 [P] [US2] Confirm US2/AC9: the existing ≤1272px stack test is green before/after; the whole stack closes. No new test. Path: `tests/e2e/test_drawer_shell.py`.
- [ ] T017 [P] [US2/Consequence] Write the failing search-rail expectation: first Escape → `mini`, second → `closed`, with the search rail current after the second. Path: `tests/e2e/test_reading.py`.
- [ ] T018 [P] [US2/Consequence] Make the search-rail expectation pass with the updated ladder. Path: `static/web/reading.js` (the same branch) / the test expectation.

## Polish

- [ ] T019 [P] [US1/US2] Inspect the preview specimen's states and edge cases; record any deviation as a task, not a silent fix. Path: `specs/319-escape-minimizes-bible-sidebar/preview/`.
- [ ] T020 [P] [US1/US2] Run the targeted modules, the preview probe, `manage.py check` and the migration check; fix until green. Paths: the E2E modules, `preview/probe.py`.

## Converge

- [ ] T021 [P] [US1/US2] Converge: compare the code against the traceability table, type each gap, append `## Phase N: Convergence`, and write `converge.md`. Paths: the slice pack.

## Delivery / Fold

- [ ] T022 [P] [US1/US2] Fold: write the typed `modified` delta for `reading/R20` into `docs/spec/reading.md`, record `fold.md`, and confirm the capability counts. Path: `docs/spec/reading.md`, `specs/319-escape-minimizes-bible-sidebar/fold.md`.
- [ ] T023 [P] [US1/US2] Delivery, gated on the owner's word: with the suite green, make the Fold commit (spec pack, code, board row, capability delta); push on the owner's word; open the PR draft; move the card to `In review` with `pr:` and the board row; then the pre-merge commit with `bump: patch`, `VERSION`, the changelog line, the card `Done` and the board `Merged` row. Paths: the slice, `VERSION`, `CHANGELOG.md`, `backlog/board.md`, the card.