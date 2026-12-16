# Tasks: Edit hymn-book verse lyrics for the signed-in owner

**Spec**: `specs/303-hymn-verse-lyric-editing/spec.md`
**Plan**: `specs/303-hymn-verse-lyric-editing/plan.md`
**Verification split**: 13 test · 1 inspection · 0 manual

## Phase 1 — Setup

- [X] T001 Board card `ITEM-325` (status `speccing`, bump `minor`) and its board row; spec pack written from the owner-approved planning-session plan (gate 1 recorded in `spec.md`); baseline lane run on untouched develop: `test_verses` green, `api.songs.tests` one pre-existing failure (stale book-payload `version` expectation, recorded in Plan traceability).

## Phase 2 — US1 (P1) 🎯 MVP

**Goal**: The signed-in owner can correct a hymn verse's words on its reading page, lyric only.
**Independent test**: `HymnOwnerVerseEditTests` owner cases green; E2E owner flow (T007).

- [X] T002 [P] [US1] Write the failing tests first in `multimedia/web/reading/test_verses.py::HymnOwnerVerseEditTests`: owner-session hymn lyric save keeps number/order and logs one activity row (FR-002, SC-001); blank → 400 and unchanged → no-op with zero new rows (US1/AC3); run red for the right reason (403 today).
- [X] T003 [US1] Make them pass: hymn+owner branch in `multimedia/web/reading/verses.py::verse_save` (owner session via `app_settings.auth.get_owner_session` as an alternative to `editors_allowed` for this verb; hymn without owner stays 403) (FR-002).
- [X] T004 [P] [US1] Failing tests for the modal/song-page seams: `HymnOwnerSongPageTests` in `multimedia/web/reading/test_verse_add_gate.py` (flag true only with owner session; ordinary `can_edit_verses` untouched) and a fragment test that `/editor/verse/<hymn pk>/` renders lyric-only for the owner and 404s anonymously (FR-001, FR-004); run red.
- [X] T005 [US1] Implement the seams: `SongDetailView` context flag + `song.html` pencil-only branch; `editors.build_form` verse-pk hymn+owner condition; `editor_form` owner alternative gate; `_editor_fragment_context` `lyric_only`; `_editor_form.html` hides delete (and refnote) when lyric-only (FR-001, FR-003 modal limb, FR-004).

## Phase 3 — US2 (P1)

**Goal**: Everyone else, and every non-lyric verb, stays locked.
**Independent test**: the refusal cases in `HymnOwnerVerseEditTests` (anonymous, Django-login-only, expired owner; owner add/delete/reorder) green with stored rows and log counts unchanged.

- [X] T006 [P] [US2] Write the failing refusal tests (guard behaviour — run against untouched code first and record the green baseline where the rule already holds): anon/Django-login/expired-owner hymn saves 403; owner `verse_new`/`verse_delete`/`verse_reorder` on hymns 403; ordinary-song controls still 200 (FR-003, FR-004, SC-002). Then confirm T003/T005 introduced no regression by running the whole `test_verses` file (existing `test_hymn_song_refuses` included).

## Phase 4 — US3 (P2)

**Goal**: The songs API cannot bypass the lock.
**Independent test**: `HymnApiWriteRefusalTests` green — every FR-005/FR-006 matrix cell 403 with zero changes; ordinary controls unchanged.

- [X] T007 [P] [US3] Write the failing API tests in `multimedia/api/songs/tests.py::HymnApiWriteRefusalTests`: hymn verse create/update (lyric, number, song)/delete 403; hymn song update/delete/create-into-hymn 403; hymn book update/delete, `is_hymn_book` create/change 403; ordinary counterparts 201/200/204; activity-row counts (FR-005, FR-006, FR-007, SC-003); run red (201/200/204 today).
- [X] T008 [US3] Implement the guards in `multimedia/api/songs/views.py`: `PermissionDenied` before save in each viewset's create/update/destroy path when the stored target or the validated payload lands in the hymn corpus; reads untouched; activity mixin untouched (FR-005, FR-006).

## Phase 5 — Visible acceptance

**Goal**: The owner-visible flow works end to end in a real browser.
**Independent test**: `tests/e2e/test_hymn_verse_owner_edit.py` green where the browser lane is available; otherwise the live preview walk (preview README states table) recorded in Converge.

- [X] T009 [US1] E2E in `tests/e2e/test_hymn_verse_owner_edit.py`: sign in at `/settings/` (password), open the hymn song, pencil present / grip and Add absent, edit verse 1, reload shows new lyric; sign out, pencil absent; coarse-pointer tap opens the modal (US1/AC1–2, US2/AC1).

## Phase 6 — Polish

- [X] T010 Run the targeted lanes green (`test_verses`, `api.songs.tests` modulo the recorded baseline failure, `HymnOwnerSongPageTests`, `app_settings` activity lane) and the neighbouring reading/editor suites that touch the changed seams; name any lane not run in Converge.
- [X] T011 Analyze (`analysis.md`: zero CRITICAL required at gate 2), board card `Ready`→`In progress` bookkeeping at delivery, anchor issue once past `Speccing` (reported in the closing report per BRD-10).

## Phase 7 — Convergence & Fold

- [X] T012 Converge pass(es) in `converge.md` against Plan's traceability table; Fold: modified `reading/R40` block in `docs/spec/reading.md` (owner lyric exception + API hymn refusal), `fold.md`, Fold commit; `minor` bump applied pre-merge with its `CHANGELOG.md` [Unreleased] line at delivery; push only on the owner's word.

## Phase 8 — Convergence

- [X] Pass 1 (2026-12-16): 14/14 rows converged, zero gaps — see `converge.md`. Fold: `reading/R40` + `R90` modified blocks, `fold.md`.
