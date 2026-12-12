# Feature Specification: Preview the current value in a service entry's new/edit modal

**Slice**: `specs/281-entry-modal-preview`
**Branch**: `feat/281-entry-modal-preview`
**Card**: ITEM-305
**Created**: 2026-12-13
**Status**: Draft — implementation and tests green; owner review pending
**Input**: "Every service entry modal — Text, Passage, Song and Media, in Create and Edit — carries only Save and Cancel. A Preview control opens the same read-only entry preview the stage uses, built from what the form currently holds, so the operator sees the rendered text, passage, selected verses or media before saving. The preview is built live from the form, not from the saved row, so unsaved changes appear; a media file chosen but not yet saved is read from the browser's file bytes, because the file is only copied to the Media Library on save."

Every entry modal now ends its action row with a **Preview** control at the left end, before
**Cancel** and **Save**. Pressing it opens the existing read-only `#previewModal` — the dialog the
stage uses — populated from the form's current values: the text and its screen mode, the passage's
book/chapter/range, the song's label and ticked verses, or the chosen media. The preview never
edits: it shows the value and sends no save request, and screen-break editing stays on the stage's
own preview, which has a saved entry to save breaks to. A text entry whose line shape has changed
shows the reset split the way Save will store it, with the reset notice. A media file chosen but
not saved is read from the browser's file bytes; a library file is read by its sha256; a slides
file chosen but not saved is imported to the Media Library first so its slides can render. The
control is disabled until the form can be previewed and mirrors Save's availability. Escape or an
overlay click closes only the preview; the entry modal stays open with its values and focus returns
to Preview. The dialog sits above the page sidebars, and its confirm layer is hidden while its
popover is closed. No Save payload, model field, migration or route other than the read-only
preview endpoint changes.

This adds `reading/R83`. It reuses the preview dialog and its renderers (spec 032, its header by
spec 085, its verse tabs by spec 153, read-only previews by spec 279) and adds one read-only
server endpoint plus the form's Preview control. It does not change what Save submits.

## User Scenarios & Testing

### US1 — Every entry modal gets Preview, for every kind and both modes (P1)

**Why this priority**: the owner's request is the whole of it. The operator must be able to see
what a new or edited entry will become before saving, for text, passage, song and media.

**Independent Test**: open a service, create or edit one entry of each kind (Text, Passage, Song,
Media), press Preview, and read the dialog: it shows the form's current value read-only. Repeat
for Create and Edit, and for each media family (image, audio, video, PDF, slides).

**Acceptance scenarios**

1. **Given** a new Text entry with non-blank text and a selected mode, **when** Preview is pressed,
   **then** the dialog shows the words under that mode, read-only, with no editable gap and the
   mode in the footer.
2. **Given** an existing Text entry edited so its text and line shape are unchanged, **when**
   Preview is pressed, **then** the dialog shows the current words and the saved custom split.
3. **Given** an existing Text entry edited so its line shape changed, **when** Preview is pressed,
   **then** the dialog shows the default-mode split with no custom breaks and the reset notice.
4. **Given** a Passage with book, chapter and start verse (and an end verse), **when** Preview is
   pressed, **then** the dialog shows the reference and every verse in the range.
5. **Given** a Song with a song and at least one verse ticked, **when** Preview is pressed, **then**
   the dialog shows the heading and the selected verses under their tabs.
6. **Given** a Media entry with a chosen file (image, audio, video or PDF) or a library item,
   **when** Preview is pressed, **then** the dialog shows that media from the browser's bytes or
   the library's sha256.
7. **Given** a slides file chosen but not saved, **when** Preview is pressed, **then** the file is
   imported to the Media Library and the dialog shows the slides.

### US2 — The preview is built live, so unsaved changes appear (P1)

**Why this priority**: the value must be the form's, not the saved row's; otherwise Preview would
show stale content exactly when the operator is editing.

**Independent Test**: open an existing Text entry, change its textarea without saving, press Preview,
and read the dialog: it shows the new words; the stage still shows the old words.

**Acceptance scenarios**

1. **Given** an existing Text entry with unsaved textarea changes, **when** Preview is pressed,
   **then** the dialog shows the unsaved words and the stage is unchanged.
2. **Given** a Media entry in Edit with a newly chosen file, **when** Preview is pressed, **then**
   the dialog shows that file from the browser, not the previously saved media.
3. **Given** a Song with a changed song or verse selection, **when** Preview is pressed, **then**
   the dialog shows the new selection.

### US3 — Preview is disabled until the form can be previewed, and tracks Save (P2)

**Why this priority**: a control that opens an empty or error dialog is worse than no control; the
operator should not be able to ask for something the form cannot supply.

**Independent Test**: in each kind's New form, in its empty state, Preview is disabled; fill the
minimum required values and it becomes enabled; clear the required value and it becomes disabled
again. Compare with Save's disabled state.

**Acceptance scenarios**

1. **Given** a new Text entry with empty text, **when** the form renders, **then** Preview is
   disabled, as is Save.
2. **Given** a new Passage without book, chapter or start verse, **then** Preview is disabled; with
   all three it is enabled.
3. **Given** a new Song with no song or no verses ticked, **then** Preview is disabled; with both
   it is enabled.
4. **Given** a Media form with no chosen file and no library item, **then** Preview is disabled;
   with either it is enabled.

### US4 — Closing the preview leaves the entry modal open with its values (P2)

**Why this priority**: the preview is a reading layer over the form; closing it must not drop the
form or its unsaved changes.

**Independent Test**: open an entry modal, change a value, open Preview, press Escape (and repeat
with an overlay click), then read the entry modal: it is still open, the value is still there, and
focus is on Preview.

**Acceptance scenarios**

1. **Given** Preview is open over an entry modal, **when** Escape is pressed, **then** only the
   preview closes; the entry modal stays open with its values and focus returns to Preview.
2. **Given** Preview is open, **when** the overlay is clicked, **then** only the preview closes
   and the entry modal stays open.
3. **Given** the entry modal had unsaved changes, **when** the preview closes, **then** the changes
   are still in the form and nothing was saved.

### US5 — The preview is read-only and never saves (P2)

**Why this priority**: a preview that can save or edit is not a preview; the stage's break editing
must stay where it belongs.

**Independent Test**: open Preview for each kind, activate every control it offers (gaps, tabs,
media controls), and read the network: no save or screen-break request is sent, and the entry
modal's values are unchanged. For a text split, check `data-can-edit="false"` and no save URL.

**Acceptance scenarios**

1. **Given** a text preview, **when** its gaps or mode control are activated, **then** no gap or
   save request is sent and the split stays as shown.
2. **Given** any kind's preview, **when** its controls are activated, **then** no save request is
   sent and the entry modal's values are unchanged.
3. **Given** a text preview, **then** its split carries `data-can-edit="false"` and an empty save
   URL.

## Edge Cases

- **When** a text entry is new and its text is only whitespace, **then** Preview is disabled (the
  form treats blank text as not previewable) and Save is disabled for the same reason.
- **When** a text entry's saved split has custom breaks and the edit changes the text so its line
  shape changed, **then** the preview shows the default-mode split with no custom breaks and the
  reset notice, matching what Save will store.
- **When** the saved entry no longer exists (deleted while the modal was open), **then** the text
  preview falls back to the form's text and mode with no saved split, and the passage/song preview
  still builds from the form's values.
- **When** a chosen media file cannot be read by the browser (unsupported format or missing blob),
  **then** the dialog shows the renderer's unavailable state and the form's status line explains
  that the preview could not be opened; the entry is not changed.
- **When** a slides file chosen but not saved cannot be imported, **then** the preview shows the
  file's identity and the post-save note instead of the slides.
- **When** the preview is open and the entry modal is closed behind it (for example Escape
  reaches the modal first), **then** the preview closes with the modal and no save is sent.
- **When** the viewport is narrow, **then** the action row keeps Preview at the left end, Cancel
  and Save at the right, and the dialog stays within `calc(100vw - 32px)`.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | A **Preview** control SHALL render at the left end of every service entry modal's action row, before **Cancel** and **Save**, for Text, Passage, Song and Media in Create and Edit, and SHALL be disabled exactly when the form cannot be previewed (mirroring Save). | `reading/R83` |
| FR-002 | Pressing Preview SHALL open the existing read-only `#previewModal` built from the form's current values, not the saved row, and SHALL send no save request. | `reading/R83` |
| FR-003 | A Text preview SHALL use the form's title, text and selected screen mode; for an Edit it SHALL use the saved split when the line shape is unchanged, otherwise the default-mode split with no custom breaks and the reset notice. | `reading/R83` |
| FR-004 | A Passage preview SHALL use the form's book, chapter, start verse and end verse and show the reference and every verse in the range; a Song preview SHALL use the form's song and ticked verse IDs and show the heading and the selected verses under their tabs. | `reading/R83` |
| FR-005 | A Media preview SHALL read a chosen file from the browser (object URL) and a library file by sha256; a chosen slides file SHALL be imported to the Media Library first so its slides render, or show its identity and post-save note when the import fails. | `reading/R83` |
| FR-006 | The preview SHALL be read-only: no save or screen-break request, no editable gaps, and no change to the entry modal's values or Save payload. | `reading/R83` |
| FR-007 | Escape or an overlay click SHALL close only the preview; the entry modal stays open with its values and focus returns to Preview. | `reading/R83` |
| FR-008 | The preview dialog SHALL sit above the page sidebars, and its confirm layer SHALL be hidden while its popover is closed. | `reading/R83` |
| FR-009 | The slice SHALL add one read-only endpoint (`POST /editor/entry/preview/`) and no model field, migration, Save payload key or route for saving; the template and renderers stay shared with the stage. | `reading/R83` |

### Key Entities

No database entity is added. The slice's render-time/DOM entities are:

- **Form preview payload** — the JSON the control POSTs: `kind` (`text`/`scripture`/`song`/`media`),
  `entry` (the edited entry's pk or empty), and the form's current `title`, `text`,
  `default_screen_mode`, `book_translation`, `chapter`, `verse_start`, `verse_end`, `song` and
  `verses`. Media is read from the form's media source, not the payload.
- **Preview fragment** — the server-rendered HTML for one value: a text split (`breaks_json`,
  `default_screen_mode`, `single_screen_paragraphs`, `screen_state_signature`, `signature`,
  `save_url` empty, `reset_notice`), a passage reference/paras, a song heading/verses or paras, or
  a media host (`data-preview-image`/`audio`/`video`/`pdf`/`slides`, optionally
  `data-preview-inline="true"`).
- **Media source** — a chosen file as a blob URL (`mode: blob`) or a library file as its sha256
  (`mode: sha`), with filename/title/family/size; slides chosen but unsaved are imported first.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | The modal preview shows each kind before saving: a passage reference and both verses, a song heading with the two selected verses and their tabs, and a media image from a chosen PNG. | Playwright `test_the_modal_preview_shows_each_kind_before_saving` — OK on `gkps146` (26 s run for both new tests). |
| SC-002 | An unsaved textarea change appears in the modal preview and not on the stage. | Playwright `test_the_modal_preview_shows_the_edited_text_before_saving` — OK on `gkps146`. |
| SC-003 | The endpoint builds the fragment from the form's values: saved split kept when the line shape matches, reset split plus notice when it changed, new text uses the selected mode with no breaks, a missing entry falls back, and incomplete passage/song/unknown kinds return 400. | 9 Django tests in `multimedia/web/reading/test_entry_preview.py` — OK (6.3 s) on `gkps146`. |
| SC-004 | The modal fragment is read-only: `data-can-edit="false"`, an empty save URL for text, and `saveBreaks` refuses a non-editable split. | inspection — the fragment and `preview.js` guard; the app test asserts `data-can-edit="false"` and the saved/reset splits. |
| SC-005 | The action row puts Preview at the left end, Cancel/Save at the right, the status line left of Cancel, and centres the media note. | inspection of the CSS/HTML + the 10-assertion `probe_slides.py` run (button left edge 326px, save 1114px, notice dx=dy=0, uploaded/library slides painting 1/2). |
| SC-006 | The dialog sits above the page sidebars and its confirm layer is hidden while its popover is closed. | inspection — `#previewModal { z-index: 2147483647 }` and `.preview__confirm-layer:not(:popover-open) { display: none }`; the existing scrim/layer e2e stays green. |
| SC-007 | Escape or an overlay click closes only the preview; the entry modal stays open with its values and focus returns to Preview. | inspection — `openContent` keeps `origin`/`trigger`, `closePreview` restores focus; the e2e's existing preview close tests cover the dialog, not the modal-preview pairing. |
| SC-008 | Preview is disabled in the empty/unpreviewable states and enabled by the same rules that enable Save; a media file chosen in the modal enables it. | inspection of `wireEntryPreview`/`sync` + the e2e's media case (`expect(...).to_be_enabled` after setting a file). |
| SC-009 | Save is untouched: no model field, migration, payload key or save route; the only new route is the read-only preview; the suite delta versus base is exactly the new tests failing on the base. | inspection of the diff (no model/migration/save change) + the reported full-suite counts (branch 104 failures/81 errors vs base 107/106, difference = new tests on base). |

## UI/UX

Live: the service page `/tatib/<pk>/` → an entry's **Edit** (or **Add text/Passage/Song/Media**)
→ the entry modal's action row → **Preview**. The dialog is the same `#previewModal` the stage
uses; its header, body and tabs are unchanged.

- **Layout / position**: the preview dialog is unchanged (`min(44rem, calc(100vw - 32px))`,
  max-height `calc(100vh - 48px)`). The entry modal's action row is a flex row: the status line
  (`margin: 0 auto 0 0`, 12px/18px) sits left of Cancel, **Preview** is `order: 0` at the left
  end, **Cancel** `order: 1` with `margin-left: auto`, **Save** `order: 2`. Measured at
  1440×900: Preview's left edge 326px, Save's left edge 1114px. The media note is
  `width: fit-content; max-width: 100%; margin-inline: auto; text-align: center` (centred, dx=dy=0).
- **Size / spacing**: the Preview button is 38px tall, `padding: 0 14px`, 13.5px/600, a 15px icon,
  `gap: 6px`, 9px radius, 1px `var(--divider)` border. The status line is 12px/18px. The dialog
  keeps its existing width/height; no new spacing token.
- **Colour / typography**: the button uses `var(--ink)` on a transparent background with a
  `var(--divider)` border; hover `border-color: var(--focus)` and `var(--icon-hover-bg)`;
  active a 14% `var(--focus)` mix; focus-visible a 2px `var(--focus)` outline with 2px offset;
  disabled `opacity: .5` and `not-allowed`. No new colour literal.
- **States**: default (enabled/disabled), hover (border/background), active (darker background),
  focus-visible (ring), disabled (faded, not-allowed), empty (status hidden), error (status text:
  "The preview could not be opened. Your entry was not changed." or "Choose a file to preview."),
  loading (the dialog opens after the response; no spinner).
- **Motion**: no new motion; the dialog's existing open/close and the status swap only.
- **Responsive**: the action row keeps Preview left and Cancel/Save right at narrow widths (the
  row wraps only if the viewport forces it; the dialog stays within `calc(100vw - 32px)`); the
  media note centres and never overflows.

## Assumptions

- Preview is read-only by design: editing screen breaks stays on the stage's preview, which has a
  saved entry to save breaks to. The owner's request is to see, not to edit, from the modal.
- An unsaved slides file is imported to the Media Library so its slides can render; the import is
  the same copy Save would make, and the entry remains unsaved. (The card's sketch said an unsaved
  PPTX would show its identity and a post-save note; the implementation imports it — recorded in
  analysis A2 and escalated.)
- A chosen image/audio/video/PDF is previewed from the browser's object URL and is not imported;
  only slides need a library copy to render through the PDF companion.
- The control mirrors Save's availability, including Save's own disabled conditions (empty text,
  new media without a file).
- Bump `patch` 1.41.3 → 1.42.1: a user-visible capability on an existing modal, no new schema.

## Clarifications

### Session 2026-12-13

- Q: Does Preview belong only in the service entry new/edit modal, or also in the Generate
  fill-in modals? → A: Only the service entry new/edit modal (the card's scope); the Generate
  fill-in Edit prefill is the separate spec 280/ITEM-305 prefill slice.
- Q: Should the preview allow editing screen breaks? → A: No; it is read-only, and break editing
  stays on the stage's preview (spec 279 read-only previews).
- Q: For an unsaved slides file, import it to the Media Library or show its identity and a
  post-save note? → A: The implementation imports it so the slides render; the card's sketch said
  identity + note. Recorded as A2 and escalated to the owner for confirmation.
- Q: Are chosen non-slides media files imported, or previewed from the browser? → A: Previewed
  from the browser's object URL; only slides are imported (they need the PDF companion).
- Q: Should the control be disabled when Save is disabled for a reason other than previewability
  (for example a validation error)? → A: It mirrors Save's disabled state in the cases the form
  sets (empty text, new media without a file); other server-side validation errors do not disable
  it, and a failed preview shows the status line without changing the entry.