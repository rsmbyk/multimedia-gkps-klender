# Tasks: upload a media entry file without the companion

**Spec**: `specs/273-upload-media-without-companion/spec.md`
**Plan**: `specs/273-upload-media-without-companion/plan.md`
**Verification split**: 21 test · 1 inspection · 1 manual

Run order (one agent, one thread; `[P]` = order-independent, not concurrent): T001 → T002 → T003–T005 (red) → T006 → T007 → T008 (red) → T009 → T010 (red where copy differs) → T011 → T012 → T013.

## Phase 1 — Setup

- [X] T001 Confirm the baseline is green before touching anything: `python manage.py test multimedia.web.test_media tests.e2e.test_media_library --noinput -v 1` and record the result in the working notes.

## Phase 2 — Foundational

- [X] T002 [US1] Add the fake-R2 E2E harness to `tests/e2e/test_media_library.py`: companion-abort route, `GKPS_R2_*` env patch with an in-process fake boto client (presigned URL on a `.test` host, `head_object` reporting the captured PUT length), and PUT capture — shared by every companion-down case below.

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: create a media entry by uploading a file while the companion is unreachable.
**Independent test**: companion aborted, upload a small real PNG in New media, save; entry exists with the fixture's sha and the captured bytes hash to it.

- [X] T003 [US1] Write the failing E2E test `test_create_entry_by_upload_when_companion_unreachable` in `tests/e2e/test_media_library.py`; run it red for the right reason (Save never enables / entry not created), per TDD-02.
- [X] T004 [US1] Write the failing E2E test `test_families_detected_from_content_without_companion` (real-byte PDF and minimal PPTX-zip fixtures; a PDF renamed `.jpg` is detected as PDF) in `tests/e2e/test_media_library.py`.
- [X] T005 [US1] Write the failing E2E tests `test_unsupported_and_empty_files_refused_when_companion_unreachable`, `test_unconfigured_online_sharing_refuses_save_and_keeps_file` (no `GKPS_R2_*` → real begin 503), and `test_failed_transfer_creates_no_entry` (PUT aborted) in `tests/e2e/test_media_library.py`.
- [X] T006 [US1] Create `static/web/media-identify.js` — streaming SHA-256 over 1 MiB slices and the `detect_family` port including PPTX central-directory/inflate checks and the OLE marker scan (research D002/D003) — and load it in `multimedia/web/templates/reading/base.html` immediately before `media-entry.js`.
- [X] T007 [US1] Wire the companion-free path in `static/web/media-entry.js`: network-failure engagement at `/status`/`/inspect`/`/import` vs companion error refusals (D004); offline identification at choose; save sequence register → begin (already-online short-circuit) → XHR PUT with `Uploading… N%` Save label → complete → form submit; unconfigured/failed outcomes refuse with the file retained (D005, FR-008). Make T003–T005 green.

## Phase 4 — US2 (P1)

**Goal**: replace a media entry's file via Edit while the companion is unreachable.
**Independent test**: companion aborted, Edit a media entry, upload a different file, save; entry repointed, title/order kept, old identity resolvable.

- [X] T008 [US2] Write the failing E2E test `test_replace_entry_file_by_upload_when_companion_unreachable` in `tests/e2e/test_media_library.py`.
- [X] T009 [US2] Make T008 green in `static/web/media-entry.js`: offline current-file strip state, replacement through the same online sequence, and the re-identify-and-compare check when the fallback engages at save (D004).

## Phase 5 — US3 (P2)

**Goal**: companion-present flow and the unavailable Library tab behave as before.
**Independent test**: existing companion-present E2E cases pass unmodified; offline Library tab shows unavailable with no pick.

- [X] T010 [US3] Write `test_library_tab_stays_unavailable_without_companion` in `tests/e2e/test_media_library.py` (unavailable heading, upload-offering helper text, no selectable rows).
- [X] T011 [US3] Adjust the unavailable-library copy in `static/web/media-entry.js` (`renderLibrary`) so T010 passes; run the existing companion-present cases to prove FR-006.

## Phase 6 — Polish

- [X] T012 Document the fallback in `docs/local-media-companion.md`: when it engages, where bytes go, the seven-day consequence, and the R2 CORS prerequisite (research D007).
- [X] T013 Run the full verify matrix from `quickstart.md` (unit media, E2E media/projector/dock, then the local fast lane) and the preview-parity inspection (plan traceability, UI/UX row) in light and dark at 1280×900 and 780×437.

## Phase 7 — Convergence

- [X] T014 [US1] Write the failing E2E test `test_cancel_during_online_upload_aborts_without_saving` (owner manual-test finding: Cancel during an online upload did not stop it; a retry continued the old progress). Run red.
- [X] T015 [US1] Make T014 green: abort the in-flight transfer and identification on Cancel/dialog close in `static/web/media-entry.js` + `static/web/media-identify.js`, and never save an entry from a cancelled attempt. Recorded as Converge pass 2 in `converge.md`.
- [X] T016 [US1] Write the failing E2E test `test_closing_during_online_upload_asks_for_confirmation` (owner request: prompt before closing mid-upload; the slow transfer is held by a test-only Django endpoint, not a blocking route handler).
- [X] T017 [US1] Make T016 green: busy tracking in `static/web/media-entry.js`, close interception + Escape capture, and the `mediaCancelUploadDialog` confirmation in `base.html`; preview updated to match. Recorded as Converge pass 3 in `converge.md`.
