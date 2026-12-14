# Tasks: In-place list updates after add/edit/delete

**Spec**: `specs/293-in-place-list-updates/spec.md`
**Plan**: `specs/293-in-place-list-updates/plan.md`
**Verification split**: 11 test · 1 inspection · 0 manual

Run order is sequential in one thread ([P] = order-independent, not
concurrent). Test tasks come first per TDD and are run red before the
implementation task that greens them.

## Phase 1 — Setup

- [x] T001 Move `ITEM-313` to In progress: `backlog/items/ITEM-313-in-place-list-updates.md` (`status: in-progress`) and its row in `backlog/board.md`

## Phase 2 — Foundational

- [x] T002 [US1] Add `.row-exit` (150ms `modal-out`, `pointer-events: none`) and its reduced-motion suppression to `static/styles/design/components.css`, beside the existing `freshness-row-enter` rule

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: A sidebar record's edit/delete settles in place — no placeholder, the changed row cued, neighbours preserved and sliding.
**Independent test**: Edit a song; frame sampler sees no placeholder, the row flashes, the neighbour node is identical.

- [x] T003 [P] [US1] Write failing tests in `tests/e2e/test_inplace_updates.py`: `test_edited_song_row_updates_in_place_without_a_placeholder_frame`, `test_unchanged_neighbour_row_keeps_its_dom_node_after_a_save`, `test_deleted_sidebar_row_exits_and_neighbours_keep_their_nodes`; run red
- [x] T004 [US1] `static/web/reading.js`: add the `quiet` option to `navigate()` (no placeholder/bar/aria-busy/lock when quiet); pass `quiet: true` from the `editor:saved` same-page refresh and from `editors.js`'s on-stage delete navigation
- [x] T005 [US1] `static/web/reading.js`: around the existing reconcile in `applyPage` (quiet refreshes only), snapshot sidebar rows by `nodeIdentity` (element, top, outerHTML), then apply entered (`freshness-row-enter`), edited (`row-flash` on the row link) and FLIP for moved rows; respect reduced motion
- [x] T006 [US1] `static/web/editors.js`: `applyDelete` gains exit-then-remove (150ms, then group retirement and neighbour focus as today); run T003 green

## Phase 4 — US2 (P2)

**Goal**: Service entries add/edit/delete in place on stage and contents list.
**Independent test**: Add an entry to an open service; it enters on both surfaces, no placeholder frame, other entries' nodes preserved.

- [x] T007 [P] [US2] Write failing tests in `tests/e2e/test_inplace_updates.py`: `test_added_entry_enters_and_deleted_entry_leaves_with_neighbours_sliding`, `test_edited_entry_flashes_on_the_stage`; run red
- [x] T008 [US2] Extend the T005 diff to stage entries (`[data-entry-pk]`/`[data-old-item-pk]` in the read body): entered gets `freshness-row-enter`, changed gets `tatib__flash`, moved entries FLIP; run T007 green

## Phase 5 — US3 (P2)

**Goal**: Media Library files reconcile by `data-sha`; only the affected row changes.
**Independent test**: Remove a file; its row exits, survivors keep nodes/focus, count drops by one.

- [x] T009 [P] [US3] Write failing test in `tests/e2e/test_inplace_updates.py`: `test_media_library_remove_exits_only_that_row_and_survivors_keep_their_nodes`; run red
- [x] T010 [US3] `static/web/media-library.js`: rewrite `render()` to reconcile the desired heading/row sequence against live nodes by `data-sha` (signature-on-element for changed rows, exit-then-remove for left rows, enter + FLIP for new/moved, none on first paint), then `syncRowStops()` as today; run T009 green

## Phase 6 — Polish

- [x] T011 [P] [US1] Write failing test `test_in_place_changes_are_instant_under_reduced_motion` (emulated reduced motion) in `tests/e2e/test_inplace_updates.py`; run red, then green against T002/T005/T008/T010
- [x] T012 Run the sibling modules named in `quickstart.md` (`test_navigation_pending`, `test_editor`, `test_entries`, `test_media_library`, `test_song_sort_retained`, `test_empty_date_group`) and record the targeted result for Converge (SC-004, inspection)

## Phase N+1 — Convergence

<!-- written by Converge only; absent until it runs -->
