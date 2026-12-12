# Tasks: Share a local file that has no server identity yet (spec 285)

**Spec**: `specs/285-share-unregistered-media/spec.md` · **Plan**: `plan.md` (Bump: patch)
**Verification split**: 16 test · 1 inspection · 1 manual
**Order run**: sequential, one agent one thread (no `[P]` batches taken). The candidate
from the gate-1 live preview is already in the tree, uncommitted
(`views.py` registration branch, `media_handoff.py` guard, `media-handoff.js`,
`media-library.js`); the unit cases were written before it and ran red on the shipped
code (404 `<!doctype html>` body — the reported alert's source). Each story's cases are
re-proven red by stashing the candidate source files, then the make-pass task restores
and reviews that candidate against the failing test before keeping it.

## Phase 1 — Setup

- [X] T001 Verify the preview harness from this worktree: dev server on `127.0.0.1:8768`
  serves `/media-library/` (200) and the candidate `media-handoff.js` (tolerant reader);
  the shipped stack's repro loop (unregistered sha → 404 HTML, registered → 200 JSON)
  is recorded in `spec.md §Introduction`.

## Phase 2 — Foundational

- [X] T002 Add the 405 unit case `test_begin_answers_json_405_to_a_get` in
  `multimedia/web/test_media.py`; confirm the new unit cases fail against the shipped
  `views.py`/`media_handoff.py` (stash the two files) for the reported reason — bodies
  starting `<!`, not imports.

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: Share works for a companion file with no server identity.
**Independent test**: E2E registers case + unit register/409 cases green; nothing else
shipped yet still passes FR-007's existing cases.

- [X] T003 [US1] Confirm red, then make pass: identity registration in `media_share` via
  the shared `_register_media` helper in `multimedia/web/reading/views.py` (candidate in
  tree; review against `test_begin_registers_an_unregistered_local_file_from_metadata`
  and `test_begin_with_conflicting_metadata_answers_json_409`).
- [X] T004 [US1] Make the browser send metadata: `share(sha, file)` body in
  `static/web/media-handoff.js`, file passed at the click site in
  `static/web/media-library.js`; E2E
  `test_share_online_registers_a_file_the_server_has_never_seen` green (asserts sent
  body, identity row, no alert), red with the static candidate stashed.

## Phase 4 — US2 (P1)

**Goal**: every share refusal is legible — JSON from the view, status-named from the
readers.
**Independent test**: unit JSON-refusal cases + alert-status E2E green.

- [X] T005 [US2] JSON refusals in `media_share` (400/403/404/405/409) and the
  `begin_share` null-expiry guard in `multimedia/media_handoff.py`; unit cases
  (unknown-sha 404, invalid 400, unknown operation 404, 405, null-expiry) green, red
  with the candidate stashed.
- [X] T006 [US2] Tolerant readers: `json()` in `static/web/media-handoff.js` (candidate
  in tree) and `responseJson()` + the direct begin parse in
  `static/web/media-entry.js`; E2E
  `test_share_online_alert_names_the_status_when_the_server_answers_html` green (HTML
  404 stub → alert names HTTP 404), red with the static candidate stashed. The
  entry-dialog reader is verified by inspection (same shape, read in the pass).

## Phase 5 — Polish

- [X] T007 Run the targeted suites green (`multimedia.web.test_media`, the share cases
  in `tests.e2e.test_media_library`) plus `manage.py check`; run the manual repro loop
  from `quickstart.md` against the candidate server (200 JSON for an unregistered sha).
- [X] T008 Converge pass against `plan.md`'s traceability table, written up in
  `converge.md`.
- [X] T009 Fold (own stage rules): typed delta into `docs/spec/media-library.md`
  (new R10), `fold.md`, board/card moves to In progress, first commit at Fold with the
  targeted suite green. No push without the owner's word.
