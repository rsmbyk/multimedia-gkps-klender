# Tasks: Only changed rows flash after an in-place update

**Spec**: `specs/311-in-place-changed-row-flash/spec.md`
**Plan**: `specs/311-in-place-changed-row-flash/plan.md`
**Verification split**: 18 test · 1 inspection · 0 manual

Run order is sequential in one thread ([P] = order-independent, not
concurrent). Test tasks come first per TDD and are run red before the
implementation task that greens them.

## Phase 1 — Setup

- [x] T001 Board start: confirm the owner has promoted ITEM-338 to Ready (BRD-04); create its anchor issue per BRD-10 (title `ITEM-338 — Only changed rows flash after an in-place update`, one-line pointer body, one `board:item` label), record its number in `issue:` of `backlog/items/ITEM-338-in-place-changed-row-flash.md`, set `status: in-progress`, move its row to In progress in `backlog/board.md`, and update `updated: 2026-12-24`

## Phase 2 — Foundational

- none — the shared signature helper and CSS rules are implemented inside the story phases, each after its failing tests

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: Editing a sidebar row flashes only that row; reordered, renumbered, previously flashed and client-state rows stay unflashed with their DOM nodes kept.
**Independent test**: Edit a song in an open songbook and check the `row-flash` set on every song row.

- [x] T002 [P] [US1] Write failing tests in `tests/e2e/test_inplace_updates.py`: `test_edited_song_row_flashes_only_that_row`, `test_edited_song_reorder_flashes_only_that_row`, `test_second_song_save_flashes_only_the_newly_edited_row`, `test_client_only_row_state_never_flashes_unchanged_rows`; run red and record assertions
- [x] T003 [US1] `static/web/reading.js`: add the row-signature helper (clone the row, strip listed runtime attributes and classes, remove `data-o`) and use it in `quietRecords`/`diffQuietGroup` for sidebar rows and stage entries; run T002 green for the songbook cases

## Phase 4 — US2 (P2)

**Goal**: Stage entry edits flash only that entry; contents label changes flash only that contents row; added entries and their contents rows enter then flash; deleted entries leave with unchanged and renumbered neighbours calm.
**Independent test**: Open a service, edit one entry, then add and delete an entry; inspect classes on stage entries and contents rows.

- [x] T004 [P] [US2] Write failing tests in `tests/e2e/test_inplace_updates.py`: `test_edited_entry_flashes_only_that_entry`, `test_edited_entry_label_flashes_only_its_contents_row`, `test_added_entry_and_contents_row_enter_then_flash`, `test_deleted_entry_leaves_without_flashing_unchanged_rows`, `test_second_entry_save_flashes_only_the_newly_edited_entry`, `test_added_entry_flashes_without_enter_under_reduced_motion`; run red and record assertions
- [x] T005 [US2] `static/web/reading.js`: treat a contents row's `data-num` and `.songrow__c` as position bookkeeping (detect by `data-txt`), keep a song's own number as content; in `diffQuietGroup`, give an added row its surface flash class (and `freshness-row-enter` when motion is allowed); run T004 green for the entry cases other than the CSS timing case
- [x] T006 [US2] `static/styles/design/components.css`: inside `@media (prefers-reduced-motion: no-preference)`, add `.row-flash.freshness-row-enter` and `.tatib__item.freshness-row-enter.tatib__flash` rules that run `freshness-row-in` 180ms then the existing flash keyframes after a 180ms delay; run T004 green

## Phase 5 — Polish

- [x] T007 [P] [US1] Run the existing regression modules named in `quickstart.md` (`tests.e2e.test_inplace_updates`, `tests.e2e.test_editor.EditorE2ETests.test_a_created_template_restores_focus_to_its_row`, `tests.e2e.test_sidebar_keyboard`, `tests.e2e.test_song_sort_retained`, `tests.e2e.test_empty_date_group`, `tests.e2e.test_navigation_pending`) and record the targeted result for FR-006/SC-005 (inspection)

## Phase N+1 — Convergence

<!-- written by Converge only; absent until it runs -->
