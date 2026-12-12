# Research: Preview the current value in a service entry's new/edit modal

**Spec**: `specs/281-entry-modal-preview/spec.md`
**Unknowns remaining**: 0

## D001 — Reuse the existing preview dialog and renderers rather than adding a second one

- **Decision**: Preview opens the existing `#previewModal` and its existing media/text/song
  renderers; the slice adds only a way to feed that dialog a form-built fragment.
- **Rationale**: the dialog, its scrim, header, tabs, media players and focus handling are
  already implemented and e2e-tested (spec 032/085/153/279); a second dialog would duplicate
  them and double the layer/escape surface. The endpoint returns the same fragment markup the
  stage's preview source uses.
- **Alternatives considered**: a separate modal per entry kind (more code, more layers, more
  tests); inline JS HTML in `entries.js` (duplicates the renderers and the read-only rules in a
  second place); reusing the stage's server-rendered source (it is bound to saved anchors, not
  form values).
- **Provenance**: research.

## D002 — Build the fragment server-side from the form's values through a read-only POST endpoint

- **Decision**: `POST /editor/entry/preview/` accepts a JSON payload and renders
  `reading/_entry_preview_fragment.html`; the client POSTs the form's current values and opens
  the response.
- **Rationale**: the text shape/split rules, the passage/song lookups and the media identity
  logic already exist server-side (`_text_preview`, `_entry_preview`, `line_shape`,
  `single_screen_boundaries`); reusing them guarantees the modal shows exactly what the stage
  and Save would produce, and keeps validation/error behavior in one place. The response is
  HTML, so the dialog can inject it directly.
- **Alternatives considered**: a JSON API that the client assembles into the dialog (duplicates
  renderers and escaping); a GET with the form values in the query (long, cacheable, and it
  would expose a read-only preview as a navigation); server-rendered inline in the modal
  (requires a modal per kind).
- **Provenance**: research.

## D003 — Resolve the text split from the form's text and the saved entry, and reset when the shape changes

- **Decision**: for a text preview, use the saved entry's split when
  `line_shape(saved.text) == line_shape(form text)`; otherwise use the selected mode with no
  custom breaks and `reset_notice=True`. `_text_preview_values(title, text, breaks, mode,
  reset_notice)` builds the payload without a save URL; `_text_preview(entry)` adds the save URL
  back for the stage.
- **Rationale**: Save stores the split with the text; if the line shape changes, the custom breaks
  no longer map, so the preview must show the reset split the way Save will store it. The
  line-shape check is the same function the save path uses, so the preview cannot disagree with
  Save. A new text (no `entry`) uses the selected mode and no breaks.
- **Alternatives considered**: always show the saved split (would show breaks that no longer
  apply); always reset (would hide a valid custom split on an untouched edit); compute the shape
  in JS (duplicate logic and drift).
- **Provenance**: research.

## D004 — Media: blob URLs for chosen files, sha256 for library files, and an import for unsaved slides

- **Decision**: the client reads the form's media source (`source()`): a chosen file as a blob
  URL (`mode: blob`) or a library item as its sha256 (`mode: sha`). `previewEntry()` imports an
  unsaved slides file through the existing `/media/import` helper and re-reads the source, so the
  PDF companion can render it; if the import fails, the markup shows the identity and post-save
  note. The preview JS loads inline images/audio/video/PDF from the object URL
  (`data-preview-inline="true"` → `loadInlineImage` / the blob as the URL) and library media via
  the existing companions; `media-pdf.js` gains `loadBytes` so a blob source can be read without
  a sha256 path.
- **Rationale**: a file chosen but not saved exists only as a browser object URL; the library
  companions need a sha256/path. Slides need the PDF companion, which requires a library identity,
  so they are imported (the same copy Save would make) before previewing. Non-slides files preview
  directly and are not imported, so Preview has no library side effect for them.
- **Alternatives considered**: import every chosen file (library side effect for images/audio/video/
  PDF with no need); always require a library file (unsaved files could not be previewed);
  preview slides client-side with a JS PPTX parser (new dependency, out of scope).
- **Provenance**: research.

## D005 — Read-only by construction, not by guarding every control

- **Decision**: the endpoint renders the fragment with `editor_enabled=False` and
  `preview_readonly=True`; the text split gets `data-can-edit="false"` and an empty `save_url`;
  `preview.js` already refuses to save a non-editable split. No control in the dialog is wired to
  a save.
- **Rationale**: the read-only state is the same mechanism the stage and the chooser use (spec 279),
  so the dialog cannot accidentally save; a guard in `saveBreaks` is the second line of defence.
  Adding save wiring to the dialog would be a new way to write entries.
- **Alternatives considered**: hide the gap/mode controls only (a future caller could still save);
  send the preview as an editable form (violates the read-only requirement).
- **Provenance**: research.

## D006 — Place and enable the control with CSS `:has()` and a shared disabled state

- **Decision**: the button is the first control in the action row (before Cancel/Save), and CSS
  `:has(.editor__preview)` sets `order`/packing so the status line sits left of Cancel and
  Cancel/Save stay right; the button's disabled state mirrors `.editor__save.disabled`, and a
  `change` event from the media form keeps the sync current. The status line is a `role="status"`
  paragraph, hidden when empty.
- **Rationale**: the modal markup already has Save/Cancel; inserting the button before them and
  using `:has()` avoids touching the shared action-row rules or the save flow. Mirroring
  `save.disabled` gives one source of truth for "can this form be acted on" and keeps the
  disabled/ enabled states consistent. The media form dispatches `change` on selection so the
  sync runs without extra listeners per control.
- **Alternatives considered**: reorder with JS on every input (fragile, duplicates Save logic);
  always enable and show an error dialog (bad operator experience, and the card asks for disabled);
  put Preview in a separate toolbar (changes the modal's visual design).
- **Provenance**: research.

## D007 — Fix the dialog's layer and its closed confirm layer

- **Decision**: `#previewModal { z-index: 2147483647 }` so the page sidebars (`.chapters` at
  z-index 41) cannot intercept clicks aimed at the preview body, and
  `.preview__confirm-layer:not(:popover-open) { display: none }` so the confirm layer is not
  painted/visible while its popover is closed.
- **Rationale**: the dialog is a native top-layer dialog, but the reading page's sidebars still
  sat above the preview body in the tested geometry, and the closed confirm layer could answer
  the pointer. The fixes are scoped to the preview dialog and its confirm layer; no other dialog
  changes.
- **Alternatives considered**: raise the sidebars (would affect every page), add a wrapper stacking
  context (the sidebars are outside the dialog), hide the confirm layer only when closed by a
  class (the popover state is the accurate signal).
- **Provenance**: research.

## D008 — Verify with app tests for the endpoint and E2E for the modal, plus geometry probes

- **Decision**: 9 Django tests cover the endpoint (text saved/reset/new/missing, scripture, song,
  400s); 2 Playwright tests cover the modal preview for passage/song/media-image and the unsaved
  text; `probe_slides.py`/`probe_icon.py` cover the action-row geometry and slides/media rendering.
- **Rationale**: the endpoint is deterministic and fast in Django tests; the modal's JS/layer
  behavior needs a browser. The probes capture the measured geometry and the uploaded/library
  slides cases that the E2E does not construct.
- **Alternatives considered**: only E2E (slower, more fixture setup); only app tests (would not
  prove the dialog wiring); only probes (would not prove the endpoint contracts).
- **Provenance**: research.

## Open

<!-- empty when Phase 0 is finished; anything here blocks Phase 1 -->