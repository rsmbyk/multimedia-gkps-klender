# Tasks: upload progress and control for media entries and the Media Library

**Spec**: `specs/320-upload-progress-and-cancel/spec.md` (Accepted — gate 1, 2026-12-29)
**Plan**: `specs/320-upload-progress-and-cancel/plan.md`
**Verification split**: 69 test · 3 inspection · 2 manual
**Order run**: to be recorded at Implement; the tasks are sequential (no `[P]` tasks) — each surface
writes its failing tests before the change that turns them green (TDD-01)

## Phase 1 — Setup

- [X] T001 Confirm the slice at its starting point: worktree on `feat/320-upload-progress-and-cancel`
  at `origin/develop` (`3a97014e`) with the accepted spec pack and the three cards uncommitted
  (`C-SDD-GIT`); cards ITEM-350/351/352 stay in Backlog for the owner to promote (`BRD-04`); record
  the baseline of the neighbouring suites (`tests.e2e.test_media_library`,
  `test_media_library_poll`, `test_media_row_actions`, `test_media_remove_confirm_lock`,
  `test_mobile_media`, `multimedia.test_local_media`, `multimedia.web.test_media`) and name any lane
  not runnable on the machine in `converge.md` (quickstart §Not yet runnable).

## Phase 2 — Companion upload loop and the config answer (FR-010, FR-013 server part)

**Goal**: the companion checks its cancel event every 64 KB; the server answers whether online
sharing is configured.
**Independent test**: `UploadCancelTests::test_upload_sends_at_most_64_kb_after_the_cancel_event_is_set`
and `CloudConfigTests::test_cloud_config_reports_unconfigured_when_values_are_missing` — red
before T003 / T005.

- [X] T002 Write the failing unit tests in `multimedia/test_local_media.py` (class
  `UploadCancelTests`): `test_upload_sends_at_most_64_kb_after_the_cancel_event_is_set` (a local
  HTTP listener as the R2 target, a multi-megabyte file, the cancel event set after the first
  block; asserts the listener counts at most 64 KB more and the transfer row ends `cancelled`)
  and `test_upload_progress_is_written_at_most_every_256_kb` (the `transfers.bytes_done` writes
  are throttled) (FR-010, SC-006 unit, US3/AC1). Run and read the failure (TDD-02).
- [X] T003 Make T002 pass with the least change: in `multimedia/local_transfers.py` `_upload`
  read `64 * 1024` bytes per iteration (the cancel check stays at the top of the loop) and call
  `self._progress(job_id, sent)` only when `sent - reported >= 262144` or `sent == size`; the
  download loop and every endpoint are untouched (FR-010, FR-016; research D008). Run
  `multimedia.test_local_media` green.
- [X] T004 Write the failing unit tests in `multimedia/web/test_media.py` (class
  `CloudConfigTests`): `test_cloud_config_reports_unconfigured_when_values_are_missing` (`GET
  /media-library/cloud/config/` → `200 {"configured": false}` with no `GKPS_R2_*` in the
  environment), `test_cloud_config_reports_configured_when_all_values_are_set` (`{"configured":
  true}`), `test_cloud_config_refuses_other_methods_and_names_no_secret` (`405` on POST; the body
  names no variable, value or secret) (FR-013 server part, SC-008 server part,
  `contracts/README.md`). Run and read the failure.
- [X] T005 Make T004 pass: add `media_cloud_config(request)` in
  `multimedia/web/reading/views.py` (`media_handoff.config()` → `{"configured": True}`,
  `media_handoff.CloudUnavailable` → `{"configured": False}`) and
  `path('media-library/cloud/config/', reading_views.media_cloud_config,
  name='web-media-cloud-config')` in `multimedia/web/urls.py` beside the other one-segment
  `cloud/` routes (research D009). Run T004 green and `multimedia.web.test_media` green.

## Phase 3 — US1 (P1) + US4 (P1): the media entry save

**Goal**: pressing Save shows the live progress on the Save button itself from the press; a
chosen file shows `Checking…` while it is checked; the save cannot be cancelled and the chosen
file cannot be replaced; an unconfigured server with the companion unreachable is named before a
file is chosen.
**Independent test**: `tests/e2e/test_media_entry_save_progress.py` — red as a module before
T007–T011.

- [X] T006 [US1] Write the failing E2E module `tests/e2e/test_media_entry_save_progress.py`
  (`MediaEntrySaveProgressE2ETests`, `@tag('e2e')`, the media harness of
  `tests/e2e/test_media_library.py`: the stub companion and the unconfigured/unreachable
  fixtures): `test_checking_state_shows_the_chosen_file_until_the_check_answers` (US1/AC1,
  FR-017, SC-010), `test_save_button_label_changes_on_the_press_and_never_reads_save_again`
  (sampling every 100 ms; US1/AC2, FR-001, FR-002, SC-001),
  `test_button_reads_uploading_percent_on_the_import_then_saving_while_registering`
  (US1/AC3, FR-002, SC-001), `test_online_path_button_reads_saving_uploading_percent_saving`
  (US1/AC4, FR-002), `test_button_reads_saving_when_the_length_is_not_computable` (US1/AC5),
  `test_cancel_button_is_disabled_while_saving` (SC-002, FR-003),
  `test_cancel_escape_and_backdrop_do_nothing_while_saving` (US1/AC6, FR-003, SC-003),
  `test_failed_save_restores_the_save_button_and_names_the_cause` (US1/AC7, FR-004),
  `test_successful_save_closes_the_modal` (US1/AC8, FR-004),
  `test_edit_save_shows_button_progress_and_check_state` (US1/AC9, FR-005),
  `test_settled_fillin_saved_unchanged_is_not_relabelled` (FR-005),
  `test_chosen_file_cannot_be_replaced_while_saving` (US1/AC10, FR-018, SC-011),
  `test_file_controls_return_after_a_failed_save` (FR-018, SC-011),
  `test_second_file_during_a_check_replaces_the_first` (FR-017, edge),
  `test_no_progress_overlay_bar_or_spinner_is_added` (SC-009),
  `test_unconfigured_dialog_names_the_missing_configuration_before_a_file_is_chosen`
  (US4/AC1, FR-013, SC-008),
  `test_unconfigured_save_attempt_is_refused_without_upload_or_entry` (US4/AC2, FR-013, SC-008),
  `test_configured_fallback_still_uploads_online_when_unreachable` (US4/AC3, FR-014),
  `test_reachable_local_path_is_unchanged` (US4/AC4, FR-015). Run it and read the failures.
- [X] T007 [US1] Make the checking tests pass: add the hidden `[data-media-checking]` block
  (with `[data-media-checking-name]` and the `Checking…` label) inside `[data-media-drop]` in
  `multimedia/web/templates/reading/_entry_form.html`; add the `[data-media-checking]` rules to
  the spec-320 block in `static/styles/design/components.css`; in `static/web/media-entry.js`
  `choose()` shows it synchronously (file name in, prompt and selected out) and hides it on
  every exit (research D005). Run `E::test_checking_state_shows_the_chosen_file_until_the_check_answers`
  and `E::test_second_file_during_a_check_replaces_the_first` green.
- [X] T008 [US1] Make the button-progress tests pass: in `media-entry.js` add `setSaveLabel` and
  `beginSaving`/`endSaving`; set the working label synchronously in the submit handler before the
  first `await`; replace the import `fetch` with the XHR `putImport` (`upload.onprogress` →
  `Uploading… N%`), label `putOnline`/`uploadOnline` phases (`Saving…` for every phase without a
  total; the percentage only when `lengthComputable && total`); restore `Save` on every exit;
  keep the no-byte (`item.initial && !item.sourceFile`) branch unrelabelled (FR-001, FR-002,
  FR-004, FR-005; research D001–D002). Run the label, phase, failure, success, edit and
  no-overlay tests green.
- [X] T009 [US1] Make the non-cancellable tests pass: add `uploadState.saving` to the save span;
  in the `editorDialog.close` override return without closing and without the confirmation while
  saving; the Escape capture handler `preventDefault` + `stopPropagation` with no confirmation
  while saving; disable the editor's Cancel button while saving; keep `askCancelUpload` for the
  check (`busy && !saving`). Rewrite the two existing cases in `tests/e2e/test_media_library.py`
  (`MediaEntryWithoutCompanionTests::test_cancel_during_online_upload_aborts_without_saving`,
  `::test_closing_during_online_upload_asks_for_confirmation`) to the FR-003 rule: the
  confirmation opens during the check and not during a save (FR-003, SC-002, SC-003; research
  D003). Run `E::test_cancel_button_is_disabled_while_saving`,
  `E::test_cancel_escape_and_backdrop_do_nothing_while_saving`, the two rewritten tests green.
- [X] T010 [US1] Make the replace-prevention tests pass: add `lockFileControls(locked)` (the two
  `[data-media-choose]` buttons, the `[data-media-file]` input and every
  `[data-media-library-list] [data-media-hash]` row), guard `choose()` and the picker rows'
  `onclick` on `uploadState.saving`, and re-apply the lock at the end of `renderLibrary()`;
  tabs stay enabled (FR-018, SC-011; research D004). Run
  `E::test_chosen_file_cannot_be_replaced_while_saving` and
  `E::test_file_controls_return_after_a_failed_save` green.
- [X] T011 [US4] Make the unconfigured-dialog tests pass: in `media-entry.js` `refreshLibrary()`
  catch fetch `/media-library/cloud/config/` once (same-origin, `cache: 'no-store'`), store
  `onlineConfig`; when `configured === false`, name the missing configuration in the Upload
  tab's note before a file is chosen, replace the seven-day promise in the `uploaded.online`
  note and in the library tab's unavailable message with the missing-configuration text; leave
  the configured fallback and the reachable path untouched (FR-013, FR-014, FR-015; research
  D010). Run the four unconfigured/configured/reachable tests green.
- [X] T012 Bump the cache busters in `multimedia/web/templates/reading/base.html` for the three
  changed scripts (`media-entry.js?v=1`, `media-library.js?v=6`, `media-handoff.js?v=1`; research
  D011) and no other script tag.

## Phase 4 — US2 (P1), US3 (P1), US5 (P2): the Media Library row

**Goal**: Share online shows an indefinite ring at once and turns into the determinate ring when
the transfer is active; cancel answers at once, stops the upload and the row returns to Share
online without a poll wait; polls update the ring in place; the rest of the surface is unchanged.
**Independent test**: `tests/e2e/test_media_library_share_progress.py` — red as a module before
T014–T017.

- [X] T013 [US2] Write the failing E2E module
  `tests/e2e/test_media_library_share_progress.py` (`LibraryShareProgressE2ETests`, `@tag('e2e')`,
  the harness of `tests/e2e/test_media_library.py`): `test_share_online_shows_the_pending_ring_before_the_network_answers`
  (US2/AC1, FR-006, SC-004), `test_pending_ring_ignores_a_second_click_and_keeps_the_slot`
  (US2/AC1, AC4, FR-006), `test_pending_ring_becomes_the_determinate_ring_when_the_transfer_is_active`
  (US2/AC2, FR-007, SC-005, 1024 of 2048 → 50%),
  `test_share_refusal_returns_the_button_and_names_the_cause` (US2/AC3, FR-008),
  `test_cancel_disables_at_once_and_the_row_returns_to_share_without_a_poll` (US3/AC2, FR-011,
  SC-006), `test_cancel_failure_restores_the_control_and_names_the_failure` (US3/AC4, FR-012),
  `test_progress_poll_updates_the_ring_in_place` (US3/AC3, FR-009, SC-007),
  `test_idle_poll_rebuilds_no_row` (US5/AC1, FR-009),
  `test_stop_in_transfers_dialog_cancels_the_upload_as_the_row_does` (US5/AC2, FR-016),
  `test_online_available_row_keeps_its_glyph_and_days` (US5/AC3, FR-015),
  `test_share_click_on_a_row_that_leaves_still_shows_the_transfer` (edge),
  `test_two_rows_upload_independently` (edge),
  `test_cancel_after_an_upload_finished_changes_nothing` (US3/AC5). Run it and read the failures.
- [X] T014 [US2] In `static/web/media-handoff.js` `share()` return what it already awaits —
  `{online: true}` when the server reports the file online, else `{jobId}` from the `POST
  /v1/transfers` answer (research D007); nothing else in the file changes.
- [X] T015 [US2] Add the CSS ring block to the spec-320 block of
  `static/styles/design/components.css` (`.media-handoff__ring--pending`, its `::after` spinner,
  `@keyframes media-handoff-spin`, `.media-handoff__ring[disabled]`, the reduced-motion rule;
  research D007) and in `static/web/media-library.js` add the `sharing` map, the pending-ring
  branch in `row()` (same classes, disabled, `aria-label` "Sharing <name> online…"), the
  synchronous `render()` on the share click and the share state in the row signature (FR-006,
  FR-007, FR-008). Run the pending, slot/geometry, determinate and refusal tests green.
- [X] T016 [US3] Make the cancel tests pass: in `media-library.js` the ring's click disables and
  marks the control (`media-handoff__ring--cancelling`, title "Cancelling upload", aria-label
  "Cancelling upload of <name>"), `DELETE` → set `dismissed[upload.id]`, call
  `gkpsMediaHandoff.poll()` (no wait for the 2 s timer) and `refresh()`; on failure restore the
  control and `window.alert(error.message)`; `row()` treats a dismissed job as no upload and the
  signature carries the dismissed flag; drop the map entry once the job is no longer active
  (FR-010, FR-011, FR-012; research D007). Run
  `L::test_cancel_disables_at_once_and_the_row_returns_to_share_without_a_poll`,
  `L::test_cancel_failure_restores_the_control_and_names_the_failure`,
  `L::test_cancel_after_an_upload_finished_changes_nothing` green.
- [X] T017 [US3] Make the in-place progress tests pass: drop `upload.bytes_done` from
  `el._gkpsSignature` and add `applyUploadRing(liveRow, upload)` called from `render()` for a
  reused row with an active upload (sets `--progress` and the aria-label; research D006). Run
  `L::test_progress_poll_updates_the_ring_in_place` and `L::test_idle_poll_rebuilds_no_row`
  green, then the remaining L tests (`stop in Transfers`, glyph row, two rows, row leaves).

## Phase 5 — Polish

- [X] T018 Inspect the diff: `#mediaCancelUploadDialog` markup in `base.html` untouched;
  `setInterval(poll, 2000)` and `renderTransfers` in `media-handoff.js` untouched; the three
  cache-buster bumps only; no model, migration or companion endpoint touched (FR-003 note,
  FR-016, D011).
- [X] T019 Run the targeted modules green (`tests.e2e.test_media_entry_save_progress`,
  `tests.e2e.test_media_library_share_progress`, `multimedia.test_local_media`,
  `multimedia.web.test_media`) and the neighbouring suites of T001; re-read the preview's states
  against the shipped behaviour; record in `converge.md` any lane not runnable in the
  environment.
- [X] T020 Manual rows (plan traceability `manual`): on the develop stack look at `/media-library`
  (Share online → ring at once; press the ring → answer at once) and the media entry dialog
  (`Saving…` / `Uploading… N%`, Cancel/Escape/backdrop inert); the configured-deployment row
  (`GKPS_R2_*` set) is not available in the lane — record it as not run with the reason.
- [X] T021 Fold bookkeeping at Converge: modify `media-library/R8`, `R9`, `R10` and add the new
  requirement(s) in `docs/spec/media-library.md`, write `fold.md`, make the Fold commit; apply
  `bump: patch` with its `CHANGELOG.md` `[Unreleased]` line pre-merge (VER-04); push only on the
  owner's word; card moves follow the board rules (owner's Ready promotion, delivery's `In
  review`).

## Phase 6 — Convergence

- Recorded: `converge.md` pass 1 against the plan's traceability table
  (69 test · 3 inspection · 2 manual).
