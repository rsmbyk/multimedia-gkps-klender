# Implementation Plan: upload progress and control for media entries and the Media Library

**Spec**: `specs/320-upload-progress-and-cancel/spec.md` (Accepted — gate 1, 2026-12-29)
**Branch**: `feat/320-upload-progress-and-cancel`
**Cards**: ITEM-350, ITEM-351, ITEM-352 (Backlog; Ready is the owner's move, BRD-04)
**Bump**: `patch` — user-visible behaviour change (the media entry save's progress, its
non-cancellable and non-replaceable states, the Share online ring and cancel); declared at Plan
per VER-03 / C-SDD-VER, applied pre-merge per VER-04
**Preview**: `specs/320-upload-progress-and-cancel/preview/index.html` (static; gate-1 accepted
states)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Vanilla JS in `static/web/media-entry.js`, `static/web/media-library.js`, `static/web/media-handoff.js`; HTML in `multimedia/web/templates/reading/_entry_form.html` and the cache busters in `reading/base.html`; CSS in `static/styles/design/components.css`; Python 3.12 + Django 4.0.1 for one view (`multimedia/web/reading/views.py` `media_cloud_config`) and one URL (`multimedia/web/urls.py`); Python for the companion loop (`multimedia/local_transfers.py` `_upload`) |
| Primary dependencies | None added. Playwright (Python) E2E driving the existing media harness in `tests/e2e/test_media_library.py`; Django test client for the new view; a local HTTP listener for the companion upload loop |
| Storage | None — no model, migration or persisted state; the companion `transfers` schema and its `bytes_done` meaning stay unchanged (data-model I1–I3) |
| Testing | Two new E2E modules (`tests/e2e/test_media_entry_save_progress.py`, `tests/e2e/test_media_library_share_progress.py`), unit tests in `multimedia/test_local_media.py` and `multimedia/web/test_media.py`, two existing cancel-confirmation tests rewritten to the FR-003 rule, and the neighbouring media suites green as guards |
| Target platform | The Media Library page (`/media-library`) and the media entry dialog (`#editorModal` with `form[data-entry-form="media"]`, New and Edit) in the reading shell; desktop 1440×900 and phone 390×844; light and dark themes; Chromium |
| Project type | Server-rendered Django templates, vanilla JS, static stylesheets, a local Python companion |
| Performance goals | FR-010's bound: at most 64 KB sent by the companion after a cancel; the companion progress write is throttled to one per 256 KB so the SQLite write load stays near today's while the cancel check runs per 64 KB (research D008) |
| Constraints | The Save button's own label is the only saving indicator — no dialog, overlay, bar or spinner; existing endpoints and payloads unchanged (FR-016); the check state stays cancellable and replaceable; the reachable local path makes no extra request (FR-015); the cancel-upload confirmation markup stays in the page and still serves the check state |
| Scale / scope | 3 JS files, 1 template, `base.html`, 1 stylesheet block, 1 view + 1 URL, 1 companion constant, 2 new E2E modules + unit tests, `docs/spec/media-library.md` at Fold |

## Constitution Check

| Principle | Status | Note |
| --- | --- | --- |
| 1. Each document has one job | pass | The behaviour lands in `media-library/R8`, `R9`, `R10` and new `R13`+ at Fold; this plan carries no capability text |
| 2. The owner approves; the agent never grants itself an approval | pass | Owner accepted gate 1 on 2026-12-29 after nine rounds of revision; the cards' move to Ready stays the owner's (BRD-04); gate 2 precedes Implement |
| 3. Evidence beats assertion | pass | Every FR and SC row is a red-first `test` (a real Playwright run or a Django/companion unit test) except three named readouts (`inspection` ×3, `manual` ×2) |
| 4. The record keeps what it retracts | pass | FR-003 records that `media-library/R8`'s confirmation-first rule is modified, not deleted; the confirmation dialog stays; the superseded XHR-abort question stays in the spec's Clarifications marked SUPERSEDED |
| 5. Reversible by default | pass | One endpoint, one companion constant, guarded JS edits; no push or commit before Fold; no branch or worktree deletion |
| 6. No names, no secrets | pass | The config endpoint answers a boolean and names no variable or value; the cards' GitHub anchors are created when the cards enter Ready (BRD-10), not in this stage |
| 7. The smallest honest thing | pass | The accepted preview's rules verbatim in one stylesheet block (research D007); `fetch` → XHR only for the import that needs progress (D002); no new abstraction beyond two small helpers |

Re-checked after Phase 1: pass — no new component, dependency, markup beyond the `Checking…`
block and no endpoint beyond `config/` that the spec's FRs do not require.

## Phase 0 — Research

See [`research.md`](research.md) (D001–D011). **Unknowns remaining: 0.**

## Phase 1 — Design

- [`data-model.md`](data-model.md) — n/a: no persisted entity; invariants I1–I10 recorded from the
  requirements; the browser-side view state named.
- [`contracts/README.md`](contracts/README.md) — one new internal endpoint `GET
  /media-library/cloud/config/` → `{"configured": bool}`, plus the unchanged contracts the plan
  relies on.
- [`quickstart.md`](quickstart.md) — preview, targeted E2E and unit commands, the rewrites the
  FR-003 rule forces on two existing tests, and the manual look on the develop stack.
- Preview components: the gate-1 accepted states in `preview/index.html` (the Save button label
  sequence, `Checking…`, the dimmed disabled Cancel and picker rows, the pending / cancelling
  ring) are this plan's design entries; the implementation carries their behaviour and the
  preview's `PROPOSED_CSS` selectors (research D005, D007).

## Traceability

Every `FR-###`, `SC-###` and story scenario, with its component and verification method.
`E` = `tests/e2e/test_media_entry_save_progress.py` (class `MediaEntrySaveProgressE2ETests`);
`L` = `tests/e2e/test_media_library_share_progress.py` (class
`LibraryShareProgressE2ETests`); `U` = `multimedia/test_local_media.py`; `V` =
`multimedia/web/test_media.py`. A `test` row becomes two TDD tasks (red, then green) per
C-SDD-TDD.

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 Save button disabled, its own label shows the saving state | `media-entry.js` `setSaveLabel` + `beginSaving` | `test` → `E::test_save_button_label_changes_on_the_press_and_never_reads_save_again`, `E::test_no_progress_overlay_bar_or_spinner_is_added` | label only; no dialog/overlay/bar |
| FR-002 label in the same frame as the press; never `Save` again while saving | `media-entry.js` submit handler (synchronously before the first `await`) | `test` → `E::test_save_button_label_changes_on_the_press_and_never_reads_save_again` | sampled every 100 ms from the press |
| FR-002 `Uploading… N%` with a total on the companion import | `media-entry.js` `putImport` (XHR `upload.onprogress`), D002 | `test` → `E::test_button_reads_uploading_percent_on_the_import_then_saving_while_registering` | bytes against `file.size` |
| FR-002 `Uploading… N%` on the online PUT, `Saving…` otherwise | `media-entry.js` `putOnline`, `uploadOnline` (register/begin/complete), `ensureInLibrary` | `test` → `E::test_online_path_button_reads_saving_uploading_percent_saving`, `E::test_button_reads_saving_when_the_length_is_not_computable` | `Saving…` before the PUT and at completion |
| FR-003 the save is non-cancellable (Cancel disabled; backdrop and Escape do nothing; no confirmation) | `media-entry.js` `uploadState.saving`, close override, Escape capture handler, `cancel` button disabled, D003 | `test` → `E::test_cancel_escape_and_backdrop_do_nothing_while_saving`, `E::test_cancel_button_is_disabled_while_saving` | modifies `media-library/R8` |
| FR-003 the confirmation dialog stays in the page and still serves the check | `base.html` (no deletion), `media-entry.js` `askCancelUpload` | `inspection` — `git diff` shows `#mediaCancelUploadDialog` markup untouched and `askCancelUpload` still called for `busy && !saving`; `tests/e2e/test_media_library.py::MediaEntryWithoutCompanionTests::test_closing_during_online_upload_asks_for_confirmation` rewritten to assert the confirmation opens during the **check** and not during a save | keeps the record |
| FR-004 failure restores `Save`, names the cause, keeps the file | `media-entry.js` `catch` → `endSaving` + `showError` | `test` → `E::test_failed_save_restores_the_save_button_and_names_the_cause` | |
| FR-004 success closes the modal | `media-entry.js` success path (`mediaReady`, re-dispatch submit) | `test` → `E::test_successful_save_closes_the_modal` | |
| FR-005 progress on the replace-file (edit) save | `_edit` form uses the same `wire()` | `test` → `E::test_edit_save_shows_button_progress_and_check_state` | |
| FR-005 no-byte save not relabelled | `media-entry.js` `item.initial && !item.sourceFile` branch unchanged | `test` → `E::test_settled_fillin_saved_unchanged_is_not_relabelled` | |
| FR-006 Share online → indefinite indicator before any network answer | `media-library.js` `sharing` map + `row()` pending ring; `components.css` `.media-handoff__ring--pending` | `test` → `L::test_share_online_shows_the_pending_ring_before_the_network_answers` | share-begin response held |
| FR-006 same 36×36 slot, no row height, hover/focus rules kept, further clicks ignored | `media-library.js` pending `<button disabled>` with the same classes; `components.css` block | `test` → `L::test_pending_ring_ignores_a_second_click_and_keeps_the_slot` | box 36×36 (40×40 ≤ 600px); row height equal |
| FR-006/FR-007 handoff answers the job id to the row | `media-handoff.js` `share()` resolves `{jobId}` or `{online: true}` | `test` → `L::test_pending_ring_becomes_the_determinate_ring_when_the_transfer_is_active` | same call, return value only |
| FR-007 determinate ring when the companion reports the transfer active | `media-library.js` `row()` existing ring branch | `test` → `L::test_pending_ring_becomes_the_determinate_ring_when_the_transfer_is_active` | 1024 of 2048 → 50% |
| FR-008 refusal returns Share online and the alert names the cause | `media-library.js` share `.catch` | `test` → `L::test_share_refusal_returns_the_button_and_names_the_cause` | |
| FR-009 poll advancing `bytes_done` updates in place | `media-library.js` signature (no `bytes_done`) + `applyUploadRing` | `test` → `L::test_progress_poll_updates_the_ring_in_place` | same node across two polls |
| FR-009 no rebuild while the upload state is unchanged | `media-library.js` reconciler (kept node) | `test` → `L::test_idle_poll_rebuilds_no_row` | idle poll leaves the list untouched |
| FR-010 companion observes cancel after ≤ 64 KB more, marks `cancelled` | `local_transfers.py` `_upload` 64 KB block, D008 | `test` → `U::UploadCancelTests::test_upload_sends_at_most_64_kb_after_the_cancel_event_is_set`, `L::test_cancel_disables_at_once_and_the_row_returns_to_share_without_a_poll` | cancel bound as a number |
| FR-011 cancel answers at once (disabled) and Share online returns without a poll wait | `media-library.js` cancel click + `dismissed` map + `handoff.poll()` | `test` → `L::test_cancel_disables_at_once_and_the_row_returns_to_share_without_a_poll` | no 2 s wait |
| FR-012 cancel failure restores the control and names the failure | `media-library.js` cancel `.catch` | `test` → `L::test_cancel_failure_restores_the_control_and_names_the_failure` | |
| FR-013 dialog names the missing configuration in the Upload tab before a file is chosen, no promise | `media-entry.js` `refreshLibrary` catch → config fetch → notes, D010 | `test` → `E::test_unconfigured_dialog_names_the_missing_configuration_before_a_file_is_chosen` | `{"configured": false}` |
| FR-013 save attempt refused, no upload request, no entry | `media-entry.js` `problem.unconfigured` → error dialog (existing) | `test` → `E::test_unconfigured_save_attempt_is_refused_without_upload_or_entry` | |
| FR-013 the server answer `configured` | `views.py` `media_cloud_config`, `urls.py` `web-media-cloud-config` | `test` → `V::CloudConfigTests::test_cloud_config_reports_unconfigured_when_values_are_missing`, `V::CloudConfigTests::test_cloud_config_reports_configured_when_all_values_are_set`, `V::CloudConfigTests::test_cloud_config_refuses_other_methods_and_names_no_secret` | `contracts/README.md` |
| FR-014 configured fallback unchanged (identify → register → PUT → complete) | `media-entry.js` `uploadOnline`, `identifyLocal` (unchanged) | `test` → `E::test_configured_fallback_still_uploads_online_when_unreachable` | survives `tests/e2e/test_media_library.py::MediaEntryWithoutCompanionTests::test_unconfigured_online_sharing_refuses_save_and_keeps_file` |
| FR-014 a configured deployment (real R2) | `media_handoff.py` (unchanged) | `manual` — on a deployment with `GKPS_R2_*` set, open New media with the companion stopped and save a file: it is identified in the page, uploaded to the temporary store and the entry is created | the lane has no R2 account |
| FR-015 companion reachable: local path and row readings unchanged | `media-entry.js` import path (XHR only), `media-library.js` row at rest | `test` → `E::test_reachable_local_path_is_unchanged`, `L::test_online_available_row_keeps_its_glyph_and_days`, `tests/e2e/test_media_library.py::MediaLibraryE2ETests::test_selected_library_file_creates_media_entry`, `::test_edit_media_replaces_the_file_by_upload_and_keeps_the_old` | green, unchanged |
| FR-016 companion endpoints, poll cadence and Transfers drawing unchanged | `media-handoff.js` (poll interval, `renderTransfers`), `local_media.py` | `inspection` — `git diff` shows `setInterval(poll, 2000)`, `renderTransfers`, the `/v1/transfers` handlers untouched; `tests/e2e/test_media_library_poll.py` and `tests/e2e/test_media_library.py::MediaLibraryE2ETests::test_the_status_poll_leaves_the_list_where_it_is` stay green | |
| FR-016 Transfers dialog stop cancels as the row does | `media-handoff.js` stop button (unchanged) + the 64 KB loop | `test` → `L::test_stop_in_transfers_dialog_cancels_the_upload_as_the_row_does`, existing `MediaLibraryE2ETests::test_link_download_can_be_stopped_from_the_transfers_dialog` | green |
| FR-017 `Checking…` in the drop area, Save disabled until the check answers | `_entry_form.html` `[data-media-checking]` block; `media-entry.js` `choose()`; `components.css` | `test` → `E::test_checking_state_shows_the_chosen_file_until_the_check_answers` | shown synchronously |
| FR-017 the check stays cancellable and replaceable | `media-entry.js` `cancelUpload()` on a second `choose()` | `test` → `E::test_second_file_during_a_check_replaces_the_first` | |
| FR-018 choose buttons, file input and picker rows disabled; a drop ignored; tabs allowed | `media-entry.js` `lockFileControls`, `choose()` guard, row `onclick` guard, `renderLibrary` re-lock, D004 | `test` → `E::test_chosen_file_cannot_be_replaced_while_saving` | tab switch stays enabled |
| FR-018 controls enabled again when the save ends | `media-entry.js` `endSaving()` / `unlockFileControls` | `test` → `E::test_file_controls_return_after_a_failed_save`, `E::test_chosen_file_cannot_be_replaced_while_saving` (success path) | |
| FR-018 cache busters | `base.html` `media-entry.js?v=1`, `media-library.js?v=6`, `media-handoff.js?v=1`, D011 | `inspection` — `git diff` shows the three query strings bumped and no other script tag touched | |
| SC-001 live working label from the press, tracking the bytes | `media-entry.js` | `test` → `E::test_save_button_label_changes_on_the_press_and_never_reads_save_again`, `E::test_button_reads_uploading_percent_on_the_import_then_saving_while_registering` | sampling every 100 ms; never `Save` again |
| SC-002 Save and Cancel both disabled while saving | `media-entry.js` | `test` → `E::test_cancel_button_is_disabled_while_saving` | |
| SC-003 Cancel, backdrop and Escape do nothing; the save completes | `media-entry.js` | `test` → `E::test_cancel_escape_and_backdrop_do_nothing_while_saving` | no confirmation opens; entry created |
| SC-004 indefinite indicator before the network answers | `media-library.js` | `test` → `L::test_share_online_shows_the_pending_ring_before_the_network_answers` | |
| SC-005 determinate ring at 50% when the transfer reports 1024 of 2048 | `media-library.js` | `test` → `L::test_pending_ring_becomes_the_determinate_ring_when_the_transfer_is_active` | |
| SC-006 cancel stops the upload and shows at once | `local_transfers.py`, `media-library.js` | `test` → `U::UploadCancelTests::test_upload_sends_at_most_64_kb_after_the_cancel_event_is_set`, `L::test_cancel_disables_at_once_and_the_row_returns_to_share_without_a_poll` | unit + E2E |
| SC-007 the cancel control's element survives a progress poll | `media-library.js` | `test` → `L::test_progress_poll_updates_the_ring_in_place` | |
| SC-008 unconfigured + unreachable dialog says so, no request, no entry | `media-entry.js`, `views.py` | `test` → `E::test_unconfigured_dialog_names_the_missing_configuration_before_a_file_is_chosen`, `E::test_unconfigured_save_attempt_is_refused_without_upload_or_entry`, `V::CloudConfigTests::*` | |
| SC-009 button carries the progress on both paths, no overlay/bar/spinner | `media-entry.js` | `test` → `E::test_no_progress_overlay_bar_or_spinner_is_added` | no `.editor__progress`, `.editor__loading-spinner`, `.media-entry__saving`, `[inert]` |
| SC-010 `Checking…` after a file is chosen (not the idle prompt) until the check answers | `_entry_form.html`, `media-entry.js` | `test` → `E::test_checking_state_shows_the_chosen_file_until_the_check_answers` | `/v1/inspect` held |
| SC-011 the chosen file cannot be replaced while saving; controls return after | `media-entry.js` | `test` → `E::test_chosen_file_cannot_be_replaced_while_saving`, `E::test_file_controls_return_after_a_failed_save` | |
| US1/AC1 `Checking…` and Save disabled | `_entry_form.html`, `media-entry.js` | `test` → `E::test_checking_state_shows_the_chosen_file_until_the_check_answers` | |
| US1/AC2 working label on the press | `media-entry.js` | `test` → `E::test_save_button_label_changes_on_the_press_and_never_reads_save_again` | |
| US1/AC3 `Uploading… N%` on the import, `Saving…` registering, no dialog | `media-entry.js` | `test` → `E::test_button_reads_uploading_percent_on_the_import_then_saving_while_registering` | |
| US1/AC4 `Uploading… N%` on the online PUT | `media-entry.js` | `test` → `E::test_online_path_button_reads_saving_uploading_percent_saving` | |
| US1/AC5 not computable → `Saving…`, no percentage | `media-entry.js` | `test` → `E::test_button_reads_saving_when_the_length_is_not_computable` | |
| US1/AC6 Cancel / backdrop / Escape do nothing | `media-entry.js` | `test` → `E::test_cancel_escape_and_backdrop_do_nothing_while_saving` | |
| US1/AC7 failure restores `Save`, error dialog, file kept | `media-entry.js` | `test` → `E::test_failed_save_restores_the_save_button_and_names_the_cause` | |
| US1/AC8 success closes the modal | `media-entry.js` | `test` → `E::test_successful_save_closes_the_modal` | |
| US1/AC9 edit save: same progress and check state | `media-entry.js` | `test` → `E::test_edit_save_shows_button_progress_and_check_state` | |
| US1/AC10 file not replaceable while saving | `media-entry.js` | `test` → `E::test_chosen_file_cannot_be_replaced_while_saving` | |
| US2/AC1 pending ring before any answer; a second click starts nothing | `media-library.js`, `components.css` | `test` → `L::test_share_online_shows_the_pending_ring_before_the_network_answers`, `L::test_pending_ring_ignores_a_second_click_and_keeps_the_slot` | |
| US2/AC2 determinate ring follows `bytes_done` against size | `media-library.js` | `test` → `L::test_pending_ring_becomes_the_determinate_ring_when_the_transfer_is_active` | |
| US2/AC3 refusal returns the button and names the cause | `media-library.js` | `test` → `L::test_share_refusal_returns_the_button_and_names_the_cause` | |
| US2/AC4 row height, slot, hover and focus rules unchanged | `media-library.js`, `components.css` | `test` → `L::test_pending_ring_ignores_a_second_click_and_keeps_the_slot` | |
| US3/AC1 ≤ 64 KB more, marked `cancelled` | `local_transfers.py` | `test` → `U::UploadCancelTests::test_upload_sends_at_most_64_kb_after_the_cancel_event_is_set` | |
| US3/AC2 control answers at once; Share online returns without a poll wait | `media-library.js` | `test` → `L::test_cancel_disables_at_once_and_the_row_returns_to_share_without_a_poll` | |
| US3/AC3 progress updates in place; the cancel element stays | `media-library.js` | `test` → `L::test_progress_poll_updates_the_ring_in_place` | |
| US3/AC4 cancel failure restores the control and names it | `media-library.js` | `test` → `L::test_cancel_failure_restores_the_control_and_names_the_failure` | |
| US3/AC5 cancel on a finished upload changes nothing | `media-library.js` | `test` → `L::test_cancel_after_an_upload_finished_changes_nothing` | |
| US4/AC1 unconfigured + unreachable: the Upload tab names it, no promise | `media-entry.js` | `test` → `E::test_unconfigured_dialog_names_the_missing_configuration_before_a_file_is_chosen` | |
| US4/AC2 save refused with that cause, no request, no entry | `media-entry.js` | `test` → `E::test_unconfigured_save_attempt_is_refused_without_upload_or_entry` | |
| US4/AC3 configured + unreachable: fallback unchanged | `media-entry.js` | `test` → `E::test_configured_fallback_still_uploads_online_when_unreachable` | |
| US4/AC4 companion reachable: local path unchanged | `media-entry.js` | `test` → `E::test_reachable_local_path_is_unchanged` | |
| US5/AC1 idle poll rebuilds nothing | `media-library.js` | `test` → `L::test_idle_poll_rebuilds_no_row` | |
| US5/AC2 Transfers stop cancels as US3 | `media-handoff.js` | `test` → `L::test_stop_in_transfers_dialog_cancels_the_upload_as_the_row_does` | |
| US5/AC3 available-online row keeps its glyph and days | `media-library.js` | `test` → `L::test_online_available_row_keeps_its_glyph_and_days` | |
| Edge — two rows upload at once, cancelled independently | `media-library.js` | `test` → `L::test_two_rows_upload_independently` | |
| Edge — share clicked on a row that leaves the list | `media-library.js` | `test` → `L::test_share_click_on_a_row_that_leaves_still_shows_the_transfer` | no error; transfer in Transfers |
| Edge — second file during a check abandons the first | `media-entry.js` | `test` → `E::test_second_file_during_a_check_replaces_the_first` | |
| Edge — a look at the worked states on the develop stack | the running stack (`127.0.0.1:63404`, companion `63174`) | `manual` — `/media-library`: Share online on a row, press the ring; a Tata Ibadah media entry: choose a file, press Save | the ring at once, the cancel at once, `Saving…` / `Uploading… N%`, Cancel/Escape/backdrop inert |

## Out of scope (recorded, not done here)

- The Transfers dialog's own drawing (kept; its stop button keeps its existing handler and
  simply benefits from the 64 KB loop).
- The download direction's loop granularity (unchanged; FR-016).
- An upload-cancel control on the media entry dialog itself (the owner's gate-1 answer is that the
  save is not cancellable at all).
