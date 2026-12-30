# Convergence: One consistent target highlight cue (spec 320)

**Spec**: `specs/320-consistent-target-cue/spec.md`
**Passes**: 2 of 3

## Pass 1 — 2026-12-29

| Gap | Type | Requirement | Evidence |
| --- | --- | --- | --- |
| The five Bible target E2E cases named in the traceability table were absent from `tests/e2e/test_reading.py` (no `passage_entry` or SIM edition fixture) | `missing` | FR-004, FR-007, SC-002, SC-004 | `plan.md` FR-004/FR-007 rows name `test_bible_entry_header_flashes_target_verses_and_clears`, `test_bible_search_result_target_flashes_in_place`, `test_bible_target_already_in_view_flashes_without_scroll_leap`, `test_bible_hidden_edition_target_does_not_flash`, `test_stale_target_url_opens_without_flash_or_error`; none existed → T022 |
| An in-place item-level Tata Ibadah result could not cue its stage entry: the `applyPage` `result` branch called `revealVerseTargets()` only, and the `service` branch passed the bare anchor while stage entry ids are `ti-<anchor>` | `missing` | FR-006, US3/AC1–3, FR-001 | `static/web/reading.js` `applyPage` service/result branches → T023 |
| The save-class pins in `tests/e2e/test_inplace_updates.py` expected `.target-flash` on saved entries and `_entry_flash_pks` did not filter `tatib__flash`, while the save path still marks entries `.tatib__flash` and sidebar rows `.row-flash`; the shared-animation row of FR-002/FR-011 had no test | `contradicts` | FR-002, FR-011, SC-005 | `tests/e2e/test_inplace_updates.py` → T024 |
| `tests/e2e/test_reorder.py` pinned `.tatib__flash` for a contents-row target pick, which now carries `.target-flash` | `contradicts` | FR-003, SC-007 | `tests/e2e/test_reorder.py` lines 394–395 → T024 |
| T021 named `VERSION` `1.52.0` as the delivery target, but the tree is already `1.52.0` and the card declares `bump: minor` | `contradicts` | C-SDD-VER, card `bump: minor` | `VERSION`, `plan.md:8`, `backlog/items/ITEM-351-consistent-target-cue.md` → T025 |

**Outcome**: 5 findings appended as `## Phase 9 — Convergence` tasks (T022–T025).

## Pass 2 — 2026-12-29

| Gap | Type | Requirement | Evidence |
| --- | --- | --- | --- |
| (none) | — | — | Every traceability row checked by its declared method; see evidence below |

**Checked**: every row of `plan.md`'s traceability table (FR-001–FR-012,
SC-001–SC-007, US1–US5 scenarios) against the working tree — `static/web/reading.js`,
`static/styles/design/components.css`, `multimedia/web/reading/views.py`,
`multimedia/web/templates/reading/song.html`, `tests/e2e/test_reading.py`,
`tests/e2e/test_inplace_updates.py`, `tests/e2e/test_reorder.py`,
`multimedia/web/tests.py` — each row by the method it declared.

**Evidence**

- `test` rows for FR-001, FR-003, SC-001, SC-006: `test_tatib_quicklink_flash_uses_shared_soft_cue`,
  `test_tatib_quicklink_during_flash_retargets_to_newest_pick`,
  `test_new_target_during_save_flash_keeps_save_cue` and the repeated-pick/keyboard/release
  cases pass in `tests.e2e.test_reading`; the cue controller is one `startTargetCue` /
  `releaseTargetCue` pair (`reading.js`) with the 2000 ms fallback release.
- `test` rows for FR-004, SC-002: `test_bible_entry_header_flashes_target_verses_and_clears`
  (verses 21–22 marked, unique `.target-flash` on both, computed `targetFlash` 1.8 s, page
  scrolled, class and tint gone after the cue) and
  `test_bible_search_result_target_flashes_in_place` (in-place from a passage search result,
  D008 same-URL arrival adds none, new target flashes once) and
  `test_bible_target_already_in_view_flashes_without_scroll_leap`
  (chapter 20 verse 1, `scrollY` 0, cue plays and clears) pass.
- `test` rows for FR-005, SC-003: `test_song_entry_header_flashes_named_verses_and_scrolls_first`,
  `test_song_entry_header_without_named_verses_flashes_whole_lyric_body`,
  `test_song_entry_header_with_no_active_verses_opens_without_flash` pass; the server rows
  `test_song_entry_jump_carries_named_verse_ids`,
  `test_song_detail_marks_only_target_verses`,
  `test_song_entry_jump_without_named_verses_targets_whole_body` and
  `test_song_detail_marks_all_verses_for_whole_body_target` pass in
  `multimedia.web.tests`.
- `test` rows for FR-006, SC-004: `test_tata_ibadah_item_result_centres_contents_row_and_flashes_stage_entry`,
  `test_tata_ibadah_item_result_in_place_flashes_stage_entry`,
  `test_song_search_result_opens_song_without_target_flash` pass; the server row
  `test_song_search_result_url_has_no_verse_target` passes.
- `test` rows for FR-007, SC-004: `test_bible_hidden_edition_target_does_not_flash`,
  `test_stale_target_url_opens_without_flash_or_error`,
  `test_song_entry_header_with_no_active_verses_opens_without_flash` pass; the server rows
  `test_song_detail_ignores_unknown_or_deleted_target_verses` and
  `test_song_detail_marks_only_target_verses` pass.
- `test` rows for FR-008: `tests.e2e.test_inplace_updates` passes 18 tests including
  `test_edited_song_reorder_flashes_only_that_row`,
  `test_client_only_row_state_never_flashes_unchanged_rows`,
  `test_deleted_entry_leaves_without_flashing_unchanged_rows`,
  `test_added_entry_and_contents_row_enter_then_flash`,
  `test_added_entry_flashes_without_enter_under_reduced_motion`,
  `test_edited_song_row_flashes_only_that_row`, `test_edited_entry_flashes_only_that_entry`;
  `test_sidebar_selection_tint_matches_theme_for_all_current_rows` passes in the reading module.
- `inspection` row for FR-009: no `tatibFlash` / `tatibRowFlash` remains in
  `components.css`; `targetFlash` alone defines the 1.8 s 0/8/40/100% cue; the slice diff
  touches no URL, model, migration or payload — only `_entry_jump` and `SongDetailView`
  read or emit `verses`.
- `inspection` row for FR-010: `.target-flash` is a background-only rule; the controller
  adds no `pointer-events`, overlay, focus lock or input block and releases on the
  animation event or its 2000 ms fallback timer.
- `test` rows for FR-011, SC-005: `tests.e2e.test_inplace_updates` passes with the
  corrected save-class pins and `test_save_and_target_cues_share_one_computed_animation`
  (save and target cues compute the same `targetFlash` / 1.8 s / `0.18s` enter delay).
- `test` rows for FR-012, SC-001: `test_tatib_quicklink_during_flash_retargets_to_newest_pick`
  and `test_new_target_during_save_flash_keeps_save_cue` pass.
- `inspection` row for SC-007 (targeted regression): fresh runs of the four modules named
  in `quickstart.md`, first on the original base (2026-12-29) and again on the rebased
  tree after T026:
  - Original base: `tests.e2e.test_reading` — 115 tests, 1 failure
    (`ScrollbarE2ETests.test_the_panel_scrollbar_takes_three_pixels_and_the_custom_path`,
    `14 != 10`); `tests.e2e.test_inplace_updates` 18 OK; `tests.e2e.test_reorder` 35 OK;
    `multimedia.web.tests` 411 OK.
  - Rebased tree on `origin/develop`: `multimedia.web.tests` — 416 tests OK;
    `tests.e2e.test_inplace_updates` — 18 tests OK; `tests.e2e.test_reorder` — 35 tests
    OK; `tests.e2e.test_reading` — 115 tests, with the same scrollbar failure and one
    `ScrollbarE2ETests.test_the_panel_thumb_morphs_when_the_list_scrolls` error that passes
    alone (3.4 s OK). The scrollbar failure fails alone and the slice diff touches no
    scrollbar or panel-width rule (the injected native thin scrollbar measures 14 px on
    this Chromium), so both are from the test environment, not this slice. Every other
    test in the module passes, including the new Bible and song cases and the SC-007
    guard cases. `tests.e2e.test_reading_history` (not one of the named modules) shows
    order-dependent page-load timeouts in a full-module run — 1 error on clean
    `origin/develop` too, and 1 error on a second run of the rebased tree — while the
    timed-out cases pass alone.
  - `node --check static/web/reading.js` clean.
  No full-suite result is claimed.

**Outcome**: Converged — nothing remains. Ready for Fold.

**Delivery note (2026-12-29, after Fold)**: the branch was cut from an old base
and `origin/develop` had moved 29 commits ahead; delivery found that spec 312
(`312-undo-legacy-row-delete`), card ITEM-339 (`ITEM-339-emf-table-cell-backgrounds`)
and reading `R97`–`R99` were already taken there. By the owner's decision the slice
was rebased onto `origin/develop`, renumbered (spec 320, card ITEM-351, `reading/R100`,
`VERSION` `1.54.0`) and the `backlog/board.md` and `docs/spec/reading.md` conflicts
resolved (T026). No behaviour changed; the focused modules were re-run on the
rebased tree before the delivery commit (`multimedia.web.tests` 416 OK, the three E2E
modules as recorded above).

## Accepted gaps

| Gap | Type | Severity | Accepted on |
| --- | --- | --- | --- |
| (none) | — | — | — |
