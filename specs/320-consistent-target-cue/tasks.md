# Tasks: One consistent target highlight cue

**Spec**: `specs/320-consistent-target-cue/spec.md`
**Plan**: `specs/320-consistent-target-cue/plan.md`
**Verification split**: 37 test · 3 inspection · 0 manual

Run order is sequential in one thread ([P] = order-independent, not
concurrent). Under TDD each `test` row of the Plan's traceability table
becomes a failing-test task before the task that makes it pass; `inspection`
rows produce no test task.

## Phase 1 — Setup

- [X] T001 Board start: confirm the owner has promoted ITEM-351 to Ready and the card records `bump: minor` and anchor issue 1025 (BRD-04, BRD-10); set `status: in-progress`, move its row to In progress in `backlog/board.md`, and update `updated:` on both

## Phase 2 — Foundational

- [X] T002 `static/styles/design/components.css`: add `@keyframes targetFlash` (1.8 s, `var(--ease-timing)`, 0% transparent → 8% full `--active-flash` → 40% hold → 100% transparent) and `.target-flash`; bind `.row-flash`, `.tatib__flash`, `.songrow.tatib__flash` and the combined enter+flash rules to `targetFlash`; delete `@keyframes tatibFlash` and `@keyframes tatibRowFlash`; reduce `.v[data-search-target="true"]` to `scroll-margin-top: 24px` and move its border-radius to `.v.target-flash`; add the reduced-motion rule `.target-flash { animation: none; }` (D001)
- [X] T003 `static/web/reading.js`: add the one target-cue controller `startTargetCue(el)` / `releaseTargetCue()` — release the previous cue at once, strip listeners and timer, force a reflow for replay, end on `animationend`/`animationcancel` with `animationName === 'targetFlash'` plus a 2000 ms fallback timer, skip the class under `prefersReduce()`, never touch `.row-flash`/`.tatib__flash` — and the helper that collects visible target verses in a visible edition block (D002)

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: A Tata Ibadah contents row reveals and flashes its stage entry with the shared cue; repeat, keyboard and stage-replaced behavior stay; a second pick during a flash retargets at once.
**Independent test**: Open a dated Tata Ibadah, click a contents row, then another during the flash, and read the class on `#ti-<anchor>`.

- [X] T004 [P] [US1] Write failing tests in `tests/e2e/test_reading.py`: `test_tatib_quicklink_flash_uses_shared_soft_cue` (new: class and `getComputedStyle` name/duration on the stage entry); rewrite `test_tatib_quicklink_during_flash_is_ignored_not_queued` as `test_tatib_quicklink_during_flash_retargets_to_newest_pick` (old entry loses the class at once, new entry gains it and still computes 1.8 s); keep `test_tatib_quicklink_flash_repeats_after_animation_ends`, `test_tatib_quicklink_keyboard_activation_starts_flash`, `test_tatib_quicklink_flash_releases_when_stage_is_replaced` and `test_tatib_quicklink_respects_reduced_motion_without_locking` unchanged; run red and record assertions
- [X] T005 [US1] `static/web/reading.js`: make `jumpTatibItem()` use `startTargetCue`/`releaseTargetCue`; delete `activeTatibFlash`, `releaseTatibFlash`, `onTatibFlashEnd`, `flashRow()` and the `{flash: true}` path of `revealCurrent()`; run T004 green

## Phase 4 — US2 (P1)

**Goal**: A Bible passage target from an entry header or a search result scrolls into view and flashes once with the shared cue on both the full-load and in-place paths, and leaves no tint.
**Independent test**: Click a passage entry header whose verses sit partway down the chapter and read the classes and computed background on the target verses.

- [X] T006 [P] [US2] Write failing tests in `tests/e2e/test_reading.py`: `test_bible_entry_header_flashes_target_verses_and_clears`, `test_bible_target_already_in_view_flashes_without_scroll_leap`, `test_bible_search_result_target_flashes_in_place`, `test_bible_hidden_edition_target_does_not_flash`, `test_stale_target_url_opens_without_flash_or_error`; extend `test_bible_search_result_target_flashes_in_place` with the A1 case — after the cue ends, a same-URL reconcile arrival (`applyPage` for the same `?v=&to=`, as a freshness poll or an unrelated save causes) adds no `.target-flash` and leaves no tint, while a later real arrival with a different target still flashes once (D008); run red and record assertions
- [X] T007 [US2] `static/web/reading.js`: add the arrival gate `targetArrivalKey()` / `isNewTargetArrival(key)` — the key is the stage identity at arrival (`ti:<anchor>` for an item anchor, else `pathname + search + hash`), the last key is kept in one module variable and cleared on `popstate` so Back/Forward to the same URL still cues, and `isNewTargetArrival()` returns false when the key equals the last one, so a same-URL reconcile (freshness poll, unrelated save re-render) starts no cue (D008); run the target reveal on the full-load init and on the `applyPage` chapter stage-swap branch only when `isNewTargetArrival()` is true — find visible `.v[data-search-target="true"]` inside the visible `.read__ed` block, scroll the first into view (smooth; instant under reduced motion), flash all with `.target-flash`, and return quietly when no visible target exists; run T006 green

## Phase 5 — US5 (P1)

**Goal**: In-place save and add flashes use the same 1.8 s cue on sidebar rows, contents rows and stage entries; recipients stay exactly as `reading/R85` requires; a target cue and a save cue do not cut each other short.
**Independent test**: Edit a sidebar row, a contents row and a stage entry, then add one entry, and read cue classes and computed animation on every row.

- [X] T008 [P] [US5] Write failing tests in `tests/e2e/test_inplace_updates.py`: `test_save_and_target_cues_share_one_computed_animation` (one saved row and one target surface compute `targetFlash` for 1.8 s); update the timing pins in `test_added_entry_and_contents_row_enter_then_flash` from `tatibFlash`/`tatibRowFlash` to `targetFlash` and 1.8 s with the 180 ms delay kept; add `tests/e2e/test_reading.py::test_new_target_during_save_flash_keeps_save_cue`, which also asserts the A1 case — an unrelated save on a page that still carries the target URL re-renders the stage but adds no `.target-flash` (D008); keep the existing recipient cases `test_edited_song_row_flashes_only_that_row`, `test_edited_song_reorder_flashes_only_that_row`, `test_edited_entry_flashes_only_that_entry`, `test_edited_entry_label_flashes_only_its_contents_row`, `test_added_entry_flashes_without_enter_under_reduced_motion`, `test_second_song_save_flashes_only_the_newly_edited_row`, `test_second_entry_save_flashes_only_the_newly_edited_entry` passing unchanged; run red and record assertions
- [X] T009 [US5] `static/web/reading.js` / `static/styles/design/components.css`: confirm the reorder and added-row paths still set `.row-flash`/`.tatib__flash` and that the target controller never strips a save class, so both surfaces compute the shared animation; adjust only what the red tests require; run T008 green

## Phase 6 — US3 (P2)

**Goal**: A song entry header opens the song at its first named verse and flashes every named verse with the shared cue; a legacy entry flashes the whole lyric body; an empty song opens with no flash.
**Independent test**: Click a song entry header that names verses and read the classes and scroll position on the song verses.

- [X] T010 [P] [US3] Write failing server tests in `multimedia/web/tests.py`: `test_song_entry_jump_carries_named_verse_ids`, `test_song_entry_jump_without_named_verses_targets_whole_body`, `test_song_detail_marks_only_target_verses`, `test_song_detail_marks_all_verses_for_whole_body_target`, `test_song_detail_ignores_unknown_or_deleted_target_verses`, `test_song_search_result_url_has_no_verse_target`; run red and record assertions
- [X] T011 [P] [US3] Write failing tests in `tests/e2e/test_reading.py`: `test_song_entry_header_flashes_named_verses_and_scrolls_first`, `test_song_entry_header_without_named_verses_flashes_whole_lyric_body`, `test_song_entry_header_with_no_active_verses_opens_without_flash`, `test_song_search_result_opens_song_without_target_flash`; run red and record assertions
- [X] T012 [US3] `multimedia/web/reading/views.py` and `multimedia/web/templates/reading/song.html`: `_entry_jump()` appends `?verses=<comma-separated verse PKs>` for a song entry with named verses and `?verses=all` for a legacy entry with none; `SongDetailView` resolves `verses` against active verses and marks target rows with `data-search-target="true"` in the template, treating missing, malformed or unmatched values as no target; run T010 green
- [X] T013 [US3] `static/web/reading.js`: run the target reveal for the song stage swap and the full-load init on the visible lyric body only when `isNewTargetArrival()` is true, so a same-URL reconcile of `/songs/<id>/?verses=...` (freshness poll, unrelated save) adds no `.target-flash` and a real arrival with new `verses` still cues once (D008); scroll the first named verse with the instant verse scroll and settle timeout, flash every marked verse; run T011 green

## Phase 7 — US4 (P2)

**Goal**: Search-result targets use the same cue; an item-level Tata Ibadah result reveals and flashes only its stage entry and centres its contents row without a flash, on both the full-load and in-place paths.
**Independent Test**: Activate a Bible passage result and a Tata Ibadah item result and compare each target with the entry-header path.

- [X] T014 [P] [US4] Rewrite and add failing tests in `tests/e2e/test_reading.py`: replace `test_tata_ibadah_item_result_centres_and_flashes_the_contents_row` with `test_tata_ibadah_item_result_centres_contents_row_and_flashes_stage_entry` (contents row centred, no flash class; stage entry flashed) and add `test_tata_ibadah_item_result_in_place_flashes_stage_entry`; run red and record assertions
- [X] T015 [US4] `static/web/reading.js`: on the `applyPage` service arrival with an anchor (in-place `kind === 'service'`) call `revealCurrent(anchor)` and `jumpTatibItem(anchor)`, keep `jumpTatibItem(hash)` on the full-load init, and keep contents-row centring without any flash; run T014 green

## Phase 8 — Polish

- [X] T016 [P] [US1] Inspection (FR-002): search `static/styles/design/components.css` for `tatibFlash` and `tatibRowFlash`; confirm none remain and that `targetFlash` alone defines the 1.8 s 0/8/40/100% cue
- [X] T017 [P] [US2] Inspection (FR-009): read the slice diff (`git diff --stat` and `multimedia/web/urls.py`, models, migrations) and confirm no endpoint, payload, model or migration change; only `_entry_jump` and `SongDetailView` read or emit `verses`
- [X] T018 [P] [US5] Inspection (FR-010): read the `.target-flash` rule and the cue controller and confirm a background animation only — no `pointer-events`, overlay, focus lock or input blocking — with the 2000 ms fallback release
- [X] T019 Run the focused regression modules named in `quickstart.md` (`tests.e2e.test_reading`, `tests.e2e.test_inplace_updates`, `tests.e2e.test_reorder`, `multimedia.web.tests`), including the unchanged guard cases `test_sidebar_selection_tint_matches_theme_for_all_current_rows`, `test_unchanged_neighbour_row_keeps_its_dom_node_after_a_save`, `test_deleted_sidebar_row_exits_and_neighbours_keep_their_nodes`, `test_added_entry_enters_and_deleted_entry_leaves_with_neighbours_sliding`, `test_in_place_changes_are_instant_under_reduced_motion`, `test_client_only_row_state_never_flashes_unchanged_rows`, `test_deleted_entry_leaves_without_flashing_unchanged_rows`; record the targeted results for SC-007 and make no full-suite claim
- [X] T020 Fold: write `docs/spec/reading.md`'s new reading requirement for the shared target cue and the `R85` modification (1.8 s shared flash, recipients unchanged), blocked on a green focused run
- [X] T021 Delivery, after Fold and with the owner's word only: one `## [Unreleased]` line, `VERSION` `1.54.0` and the card, board row and capability delta in one pre-merge commit (C-SDD-VER); no push without the owner's word (GIT-07)

## Phase 9 — Convergence (pass 1)

The Converge findings: three traceability rows named work that was missing or wrong in the tree
(FR-004 Bible target E2E cases, FR-006 in-place item-result cue path, FR-011 save-class pins), one
guard suite pinned the retired target class, and the delivery task named the wrong next minor
version.

- [X] T022 [US2] Add the five Bible target E2E cases named in the traceability table to `tests/e2e/test_reading.py` with their `setUp` fixtures (`passage_entry`, SIM edition): entry header range flash and clear, search result in place with the D008 same-target / new-target cases, already in view with no scroll leap, hidden-edition target no flash, stale target URL opens clean (gap: `missing` FR-004, FR-007, SC-002, SC-004)
- [X] T023 [US2] Fix the in-place item-result cue path in `static/web/reading.js`: the `result` branch cues `jumpTatibItem('ti-' + resultAnchor)` for an item anchor and `revealVerseTargets()` otherwise, and the `service` branch passes the `ti-` prefixed id (gap: `missing` FR-006, US3/AC1–3)
- [X] T024 [US1] Correct the save-class pins in `tests/e2e/test_inplace_updates.py` (`tatib__flash` on entries, `row-flash` on sidebar rows; `_entry_flash_pks` filters `tatib__flash`) and add `test_save_and_target_cues_share_one_computed_animation`; change `tests/e2e/test_reorder.py`'s contents-row target pick pin to `target-flash` (gap: `contradicts` FR-002, FR-011, SC-005)
- [X] T025 Correct the delivery target in T021 to the next minor version: `1.53.0` from `1.52.0` at Converge, then `1.54.0` from `develop`'s `1.53.3` after the delivery rebase (gap: `contradicts` C-SDD-VER, card `bump: minor`)
- [X] T026 Delivery base (owner's decision 2026-12-29): rebase the slice onto `origin/develop` (29 commits ahead) on branch `feat/320-consistent-target-cue`; renumber spec 312→320, card ITEM-339→ITEM-351 and requirement R97→R100 because `develop` already carries spec 312, card ITEM-339 and reading R97–R99; resolve the `backlog/board.md` and `docs/spec/reading.md` conflicts; re-run the focused checks; keep the old branch and worktree (no behaviour gap)
