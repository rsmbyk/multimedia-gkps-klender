# Tasks: Preview the current value in a service entry's new/edit modal

**Spec**: `specs/281-entry-modal-preview/spec.md` · **Card**: ITEM-305
**Plan**: `specs/281-entry-modal-preview/plan.md` · **Bump**: patch 1.41.3 → 1.42.1 (declared, not applied)

All tasks are `[x]` — they landed on the slice and were run/verified as listed.

## Phase 1 — Setup

- [x] T001 Confirm the spec pack against the template and the capability tail: `reading.md` ends at
  R82 and its slice list starts at 279; create `specs/281-entry-modal-preview/` with the pack files.
  Acceptance: `grep -c '^### R8' docs/spec/reading.md` shows R82 last before the fold; the directory
  has spec/plan/research/data-model/quickstart/tasks/contracts/checklists/preview.
- [x] T002 Add the read-only endpoint and the shared fragment: `views.entry_preview`,
  `_text_preview_values`, `_modal_entry`, `_screen_state_signature_parts`; route
  `editor/entry/preview/`; `_entry_preview_fragment.html` holds the media/text markup and
  `_preview_src.html` delegates to it.
  Acceptance: the endpoint returns 200/400 as contracted; the fragment is the single source for
  modal and stage markup.

## Phase 2 — Foundational

- [x] T003 Add the Preview control and status slot to `_entry_form.html` before Save/Cancel, with
  `data-entry-id` and `data-entry-preview`; keep Save/Cancel markup otherwise unchanged.
  Acceptance: the button renders first in the action row; Save/Cancel keep their order/behavior.
- [x] T004 Wire `static/web/entries.js`: `previewPayload` (text/scripture/song), `mediaPreviewMarkup`,
  `openFormPreview`, `wireEntryPreview` with `sync()` mirroring `save.disabled`.
  Acceptance: clicking Preview posts the form values and opens the dialog; a failed fetch shows the
  status line and changes nothing.
- [x] T005 Media plumbing: `media-entry.js` `source()`/`previewEntry()` (blob vs sha, slides import,
  `change` dispatch), `media-pdf.js` `loadBytes`, `preview.js` inline image/audio/video/PDF loading and
  `revokeInlineContent`.
  Acceptance: a chosen image previews from its blob; a library file by sha256; slides import then
  render; blob URLs revoke on close.
- [x] T006 CSS: `.editor__preview` (38px, 13.5px/600, 15px icon, states), `:has(.editor__preview)`
  action-row ordering/status, `.media-entry__note` centring, `#previewModal { z-index: 2147483647 }`,
  `.preview__confirm-layer:not(:popover-open) { display: none }`.
  Acceptance: Preview at the left end, Cancel/Save right, status left of Cancel, media note centred,
  dialog above sidebars, closed confirm layer hidden.

## Phase 3 — US1 (P1) 🎯 MVP: Preview for every kind, Create and Edit

**Goal**: every entry modal's Preview opens the read-only dialog built from the form's current values.
**Independent test**: open each kind in Create and Edit, press Preview, and read the dialog (SC-001).

- [x] T007 Text: saved split when the line shape matches; otherwise the selected mode with no custom
  breaks and the reset notice; new text uses the selected mode; a missing entry falls back.
  Acceptance: 200 with `data-can-edit="false"`, the saved `[1, 3]` split, or `null` + reset notice;
  new single-screen has no breaks.
- [x] T008 Passage/Song: `_modal_entry`/`_entry_preview` render the range and the selected verses under
  tabs; 400 for incomplete values.
  Acceptance: `Matius 5:2-3` + `ayat 2/3` (not 4); heading + `bait 1/3` (not 2) with tabs 1/3; 400s.
- [x] T009 Media: chosen file from the blob, library file by sha256, slides imported then rendered, or
  identity + post-save note when the import fails.
  Acceptance: the e2e's chosen PNG renders; `probe_slides.py` passes uploaded/library slides 1/2.
- [x] T010 E2E `test_the_modal_preview_shows_each_kind_before_saving` + the verse-ID fixture fix
  (`ServiceEntry.verses` stores IDs, spec 189).
  Acceptance: OK on `gkps146` (26.3 s for both new tests); red on the base (no button/route).

## Phase 4 — US2 (P1): live values, unsaved changes

**Goal**: the preview shows the form, not the saved row; unsaved edits and a newly chosen media file appear.
**Independent test**: edit the textarea/new file, Preview, compare with the stage (SC-002).

- [x] T011 `previewPayload` reads the form's current values; the e2e edits the textarea and previews it.
  Acceptance: the dialog shows the unsaved words; the stage is unchanged.
- [x] T012 Inspect that Save's payload, model and routes are untouched; the only new route is the
  read-only preview.
  Acceptance: diff has no model/migration/save payload/route change; only `editor/entry/preview/`.

## Phase 5 — US3 (P2): disabled until previewable, mirrors Save

**Goal**: Preview is disabled exactly when the form cannot be previewed, like Save.
**Independent test**: empty/incomplete forms show it disabled; filling the minimum enables it (SC-008).

- [x] T013 `wireEntryPreview`'s `sync()` disables the button from `save.disabled`; the media form's
  `change` dispatch keeps it current after a file/library selection.
  Acceptance: enabled/disabled tracks Save in the reachable cases; no separate rules.
- [x] T014 Inspect the four disabled cases (empty text, incomplete passage, empty song, no media) and
  the e2e's media `expect(...).to_be_enabled` after setting a file.
  Acceptance: the four conditions match the spec; the media case enables.

## Phase 6 — US4/US5 (P2): close/focus and read-only

**Goal**: closing only the preview returns focus to it with the modal intact; the preview never saves.
**Independent test**: Escape/overlay with the modal open, and activate preview controls while watching
the network (SC-004/007).

- [x] T015 `preview.js` `openContent`/`closePreview` keep `origin`/`trigger`, restore focus, and revoke
  blob URLs on close.
  Acceptance: the dialog closes alone; focus returns to the opener; blob URLs revoked (inspection).
- [x] T016 Read-only by construction: fragment `editor_enabled=False`/`preview_readonly=True`, empty text
  save URL, `saveBreaks` guard; no save wiring in the dialog.
  Acceptance: `data-can-edit="false"` and no save URL; the JS guard returns before a fetch (inspection +
  app test).
- [x] T017 CSS layer/visibility: `#previewModal` above the sidebars, confirm layer hidden when its popover
  is closed.
  Acceptance: the two rules present; the existing scrim/layer e2e stays green.

## Phase 7 — Polish

- [x] T018 Probes: `probe_slides.py` 10 assertions (button left edge 326px, save 1114px, notice
  dx=dy=0, uploaded/library slides 1/2) and `probe_icon.py` (SVG equals the row's eye, preview opens).
  Acceptance: recorded results in `preview/README.md`; re-run needs a current server/service page.
- [x] T019 Records: `reading.md` R83 + six scenarios, the 280 slice entry after 279, `last folded`
  2026-12-13; this pack, `fold.md`, `analysis.md`, `checklists/requirements.md`, `preview/README.md`.
  Acceptance: R83 present; slice list contains 280 after 279; no placeholders.

## Phase 8 — Verification

- [x] T020 Run the 9 app tests and the 2 new E2E tests on `gkps146` with `--keepdb`.
  Acceptance: 9/9 OK (6.3 s); 2/2 OK (26.3 s).
- [x] T021 Run the full `test_entry_preview.py` module and compare with the base.
  Acceptance: 3 pre-existing errors (arrow-key/header-scroll, `#chapters` intercepts) reproduce on the
  base; not slice failures.
- [x] T022 Compare the full suite with the base.
  Acceptance: branch 104 failures/81 errors vs base 107/106; the difference is exactly the new tests
  failing on the base.

## Phase 9 — Fold and records

- [x] T023 Fold `reading.md`: append R83 and its six scenarios, add `281-entry-modal-preview` after 279,
  set `last folded` 2026-12-13.
  Acceptance: R83 present with the modal preview, read-only, reset split, disabled, close/focus and
  no-save scenarios; slice list contains 280 after 279.
- [x] T024 Leave the card and board untouched (card backlog, no bump/release_version), and do not commit,
  push or open a PR.
  Acceptance: `git status` shows the slice's files plus the pack/reading.md; no commit/PR/board move.

## Phase 10 — Convergence

- [x] T025 Converge: assess every traceability row by its declared method (not a diff), record findings
  A1–A4, escalate the slides-import conflict (A2) and the untested close/focus pairing (A3) to the owner.
  Acceptance: `analysis.md` has the Converge assessment, 0 CRITICAL, findings dispositioned; no row without
  a method.