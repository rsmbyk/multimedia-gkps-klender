# Tasks: dock download state, in-place list updates and the stale-screen sweep

**Spec**: `specs/323-dock-download-progress/spec.md` (Accepted — gate 1, 2026-12-31)
**Plan**: `specs/323-dock-download-progress/plan.md`
**Verification split**: 66 test · 2 inspection · 1 manual

Tests named below are the traceability rows of `plan.md`. A `[P]` task is order-independent in
the plan, not concurrent: one agent runs them in the order written.

## Phase 1 — Setup

- [X] T001 Confirm the slice worktree on `feat/323-dock-download-progress` from `origin/develop`
  (7e6c1830); nothing to install — no dependency is added (research D011).
- [X] T002 [P] Add the companion-route fixture helper in `tests/e2e/test_dock_download_state.py`:
  `page.route('http://127.0.0.1:63174/**')` answering `/v1/status`, `/v1/files`, `/v1/transfers`,
  `/v1/auto-downloads/sync` and `POST /v1/transfers` from mutable fixtures; a `MediaIdentity` +
  shared `MediaShare` fixture so the live server answers `/media-library/cloud/manifest/` and
  `/media-library/cloud/<sha>/download/` for the SHA under test.

## Phase 2 — US1 (P1) 🎯 MVP: a media entry tells whether its file is available

**Goal**: the download-state mark in every media entry's header row.
**Independent test**: a service with a local file, an online-only file and a file in neither
shows three different marks before any step.

- [X] T003 [P] [US1] Red: `E1::test_states_at_rest_mark_available_online_missing`
  (US1/AC1, AC2; FR-001, FR-002; SC-001) — `tests/e2e/test_dock_download_state.py`.
- [X] T004 [US1] Green: `obs-dock.js` — `markState(entry, sources)` (precedence D002) and
  `markFor(state)` (span `role="img"` with `aria-label` + `title`, its glyph svg `aria-hidden`), rendered in
  `entryRowContent` before `.entryicon` for media entries only; CSS `.entrydl*` in
  `static/styles/design/obs-dock.css` (20×20 box, 16 px glyph, `margin-left:auto`, `.entrydl +
  .entryicon { margin-left: 0 }`, 10 px gap, row 38 px; research D004).
- [X] T005 [P] [US1] Red: `E1::test_unknown_when_companion_unreachable` (US1/AC3; FR-002).
- [X] T006 [P] [US1] Red: `E1::test_two_entries_same_sha_show_same_state` (US1/AC4).
- [X] T007 [P] [US1] Red: `E1::test_only_media_entries_carry_the_mark` (US1/AC5; Edge 6).
- [X] T008 [US1] Green for T005–T007.
- [X] T009 [P] [US1] Red: `E1::test_slow_companion_never_shows_missing` (Edge 1).
- [X] T010 [US1] Green for T009.

## Phase 3 — US2 (P1): every media entry auto-downloads and shows its progress

**Goal**: all media entries of the open service download regardless of the live one; the mark
shows progress in place.
**Independent test**: no entry live, three media entries online-only → three automatic download
requests and the marks reading downloading; `bytes_done` advancing moves the ring in place.

- [X] T011 [P] [US2] Red: `E1::test_auto_download_asked_for_every_media_entry`
  (US2/AC1; FR-005; SC-003).
- [X] T012 [US2] Green: `obs-dock.js` — `reconcileAutoDownloads()`: for each media entry of the
  open service whose SHA is not local and is in the manifest, sync the **manifest's whole hash
  set** to `/v1/auto-downloads/sync`, fetch `/media-library/cloud/<sha>/download/`, post the
  automatic transfer; an in-memory asked-set (cleared on manifest/service change) (D003).
- [X] T013 [P] [US2] Red: `E1::test_progress_moves_in_place_on_the_same_row`
  (US2/AC2, AC3; FR-003; SC-002).
- [X] T014 [US2] Green: `paintMarks()` updates only the `.entrydl` node of each media row
  (`--progress`, `data-progress`, `aria-label`, `title`); the 2 s companion poll runs while any
  media entry of the open service is unsettled (active/retrying transfer or unknown state),
  otherwise stops (FR-006).
- [X] T015 [P] [US2] Red: `E1::test_completion_turns_the_mark_available` (US2/AC4; FR-004).
- [X] T016 [P] [US2] Red: `E1::test_retrying_failed_and_online_gone_states` (US2/AC5; FR-004).
- [X] T017 [P] [US2] Red: `E1::test_live_entry_follows_the_same_transfer` (US2/AC6).
- [X] T018 [US2] Green for T015–T017 (precedence incl. `retrying` → downloading, failed with no
  retry pending → failed, cancelled → previous, online gone → not available).
- [X] T019 [P] [US2] Red: `E1::test_replaced_file_reevaluates_the_mark` (Edge 2),
  `E1::test_cancelled_transfer_returns_to_online` (Edge 7),
  `E1::test_hidden_page_stops_the_marks_poll` (Edge 3),
  `E1::test_no_media_entries_no_auto_download` (Edge 8; FR-006),
  `E1::test_mark_without_local_or_online_asks_no_download` (Edge 9).
- [X] T020 [US2] Green for T019.

## Phase 4 — US3 (P1): a changed service updates the dock's list in place

**Goal**: reconcile the runner by entry key, flash the changed row, keep nodes/hover/blocks/scroll.
**Independent test**: a title edit elsewhere flashes one row in place; other rows keep their DOM
nodes; the open block stays open; the scroll offset is unchanged.

- [X] T021 [P] [US3] Red: `E2::test_title_edit_updates_the_row_in_place_with_flash`
  (new `tests/e2e/test_dock_inplace_updates.py`; US3/AC1; FR-007, FR-009; SC-004).
- [X] T022 [US3] Green: `obs-dock.js` — `reconcileList()` replacing `entryList.replaceChildren()`
  inside `applyFreshData`: per-entry lookup by `li[data-entry-key]`; a changed header re-renders
  in place and wears the dock's `targetFlash` class (D004, D005); unchanged rows keep nodes and
  get no flash; `@keyframes targetFlash` added to `obs-dock.css`.
- [X] T023 [P] [US3] Red: `E2::test_added_entry_enters_at_its_position` (US3/AC2),
  `E2::test_removed_entry_leaves_and_live_follows_decide` (US3/AC3; FR-008).
- [X] T024 [US3] Green for T023 (enter at the ordered position, remove, neighbour slide, live
  place through `decide`).
- [X] T025 [P] [US3] Red: `E2::test_same_data_reread_keeps_hover_block_and_scroll` (US3/AC4),
  `E2::test_goto_block_is_untouched` (US3/AC5), `E2::test_picker_view_is_untouched` (US3/AC6),
  `E2::test_reduced_motion_lands_instantly` (US3/AC7),
  `E2::test_changed_row_keeps_hover_and_focus` (Edge 4),
  `E2::test_crossing_morph_finishes_then_reconciles` (Edge 5).
- [X] T026 [US3] Green for T025 (scroll restored, `entryOverrides` kept, go to block and picker
  untouched, reduced-motion instant, pinned slots/NEXT band same nodes).

## Phase 5 — US4 (P1): a changed screen arrangement reaches every surface

**Goal**: the dock's browsing re-read, `decide`'s text-layout landing, overlay and media source
through the decision, the `update` broadcast and the corrected-screen write-back.
**Independent test**: merge screens 1 and 2 from Preview; the dock's screen rows follow; the
projector from screen 2 lands on the merged screen; no surface keeps the removed screen.

- [X] T027 [P] [US4] Red: `E2::test_browsing_dock_applies_the_reread` (US4/AC3; FR-011; SC-007)
  and `E2::test_browsing_dock_writes_no_display_state` (Edge 12).
- [X] T028 [US4] Green: `obs-dock.js` `applyFreshData` drops the `state.service !== id` gate; the
  `decide`/`gkpsDisplay.screen` write stays only for the on-air, non-go-to service (D006).
- [X] T029 [P] [US4] Red: `U::test_text_layout_change_lands_on_the_screen_holding_the_lines`,
  `U::test_unchanged_text_entry_keeps_offset`, `U::test_title_only_edit_keeps_its_rule`
  (new `tests/test_display_transitions_js.py`, Node seam of `tests/test_freshness_js.py`;
  FR-014; SC-008).
- [X] T030 [US4] Green: `display-transitions.js` `decide` — text entry whose screen line text
  changed lands on the new screen holding the first line of the old screen, else
  `newEntry.start`; the passage, song and title-only branches unchanged (D008).
- [X] T031 [P] [US4] Red: `E3::test_merge_removes_the_old_screen_row` (US4/AC1; FR-010; SC-006),
  `E3::test_split_and_mode_change_follow_the_new_set` (US4/AC2),
  `E3::test_dock_screen_rows_reconciled_when_count_changes` (US4/AC6) — new
  `tests/e2e/test_dock_screen_breaks.py`.
- [X] T032 [US4] Green: `reconcileList` rebuilds only a changed entry's `.entryinner__body` rows
  to the fresh screen set (a removed row leaves, a new row appears at `data-screen`'s order)
  while the header row keeps its node.
- [X] T033 [P] [US4] Red: `E3::test_projector_lands_on_a_screen_that_exists` (US4/AC4),
  `E3::test_projector_from_screen_two_lands_on_the_merged_screen` (US4/AC9; FR-014; SC-008),
  `E3::test_edge_text_break_change_while_live_on_removed_screen` (Edge 10),
  `E3::test_song_verse_removal_lands_by_decision` (FR-012; Edge 11),
  `E3::test_deleted_entry_falls_back` (FR-012; Edge 11).
- [X] T034 [US4] Green for T033 (projector re-read + `decide`; the write-back is T040).
- [X] T035 [P] [US4] Red: `E4::test_overlay_paints_by_the_decision_after_a_count_change`
  (US4/AC5, AC7; FR-013; SC-008) and
  `E4::test_media_source_resolves_the_held_entry_by_identity` (US4/AC8; FR-013) — new
  `tests/e2e/test_stale_screen_sweep.py`.
- [X] T036 [US4] Green: `obs-overlay.js` `sync` and `obs-media.js` `sync`/`stillOn` keep the
  last-painted payload and resolve through `GKPSDisplayTransitions.decide(prev, fresh, screen)`
  instead of `fresh.screens[state.screen]` (D007).
- [X] T037 [P] [US4] Red: `E4::test_reading_save_broadcasts_update` (US4/AC10; FR-015; SC-009).
- [X] T038 [US4] Green: `reading.js` `editor:saved` listener calls `gkpsDisplay.changed()`
  (guarded); `reorder.js`'s existing call stays (D009).
- [X] T039 [P] [US4] Red: `E4::test_projector_corrected_screen_is_written_back`
  (US4/AC11; FR-016).
- [X] T040 [US4] Green: `projector.js` `reflow` — when `decide` returns a screen different from
  the stored state's, `write()` the corrected screen (and post the usual show/hide) (D010).

## Phase 6 — Polish

- [X] T041 Guard run (SC-005): `tests.e2e.test_dock_keys`, `test_dock_goto`,
  `test_dock_open_reset`, `test_dock_item_click_keeps_hidden`, `test_dock_stuck_corner`,
  `test_dock_top_pin`, `test_dock_entry_kind_icons`, `test_media_play_states`,
  `test_live_display_transitions`, `test_text_screen_breaks` — all OK.
- [X] T042 INSP-1: inspect `static/styles/design/obs-dock.css`'s `.entrydl*` rules against the
  approved preview numbers (20×20 box, 16 px glyph, 10 px gap, 38 px row) and confirm the diff
  adds no endpoint, route or model (`git diff --stat` has no `multimedia/` Python change).
- [X] T043 INSP-2: inspect the `display-transitions.js` diff — the passage, song and title-only
  branches unchanged; only the text-layout branch precedes the fall-through.
- [ ] T044 MAN-1: manual look on a real companion at the projector computer (recorded in
  `converge.md`): the mark downloads a non-local file; merging two screens drops the old row in
  the dock while the projector lands on an existing screen.

## Phase 7 — Delivery (after Converge and Fold)

- [ ] T045 Fold: `docs/spec/dock.md` — new `R23` (mark, auto-download, in-place reconcile,
  browsing re-read, sweep), `R21` modified (reconcile by entry key, text-layout landing);
  header `last folded` 2026-12-31 and prepend `323-dock-download-progress`.
- [X] T046 Delivery: cards ITEM-356/357/358 to `In review` with the PR number (anchor issues
  BRD-10 created as they enter Ready); commit; `In review` commit; bump `patch` in `VERSION`
  1.54.1 → 1.54.2 with the `CHANGELOG.md` `[Unreleased]` lines; cards `Done`; board rows; then
  ask the owner before the push.

## Phase N — Convergence

<!-- written by Converge only; absent until it runs -->
