# Research: a chooser text option preview is a candidate, not an entry being edited

**Date**: 2026-12-12 · **Slice**: `specs/279-chooser-preview-read-only` · **Card**: ITEM-303

## Current behaviour

- `_generate_modal.html` includes every choice option's preview with
  `{% include 'reading/_preview_src.html' with item=option %}`. The include had no
  `preview_readonly`, so the option source's `data-can-edit` was `true` for an editor. The
  preview dialog opened the first `.entry__preview-src[data-preview-for="<anchor>"]` in document
  order. The page-level source in `tatib.html` came before the generate modal's source, so the
  ordinary page source was the one the dialog used — and it was editable too.
- `_preview_src.html`'s editable-text branch set `data-can-edit` from `editor_enabled` alone:
  an editor's ordinary entry and an editor's chooser option were both editable; a viewer's
  previews were read-only. `wireSplit` already disabled gaps and hid the mode control when
  `data-can-edit` was false, so the only missing piece was the flag for candidate options.
- The preview footer: `wireSplit` sets `modeControl.hidden = !canEdit` and
  `readonlyMode.hidden = canEdit`, and `drawBreaks` labels saved gaps `Remove break` and unsaved
  ones `Add break`. A read-only multi-line preview therefore showed disabled gaps with the
  saved split; a read-only single-screen preview showed disabled gaps for every line, which
  implied a split that does not exist.
- `saveBreaks` checked `saving` and `split` but not `data-can-edit`; the click handler checked
  it, so a direct caller (a future command, a test hook) could save a read-only split.
- The page-level option source and the generate-modal option source both existed. The page
  source was first and editable; the modal source was read-only but not selected. This was the
  reason the first version of the new test still saw `canEdit=true`.
- Ordinary single-screen entries were editable before this slice (owner clarified 2026-12-12
  that they must become read-only too). The page-level source passes `preview_readonly` only
  when `item.option_of` is true, so an ordinary single-screen entry passed `false` and stayed
  editable.
- Footer label: owner confirmed 2026-12-12 that the read-only mode label stays.
- Static-vs-live: the two-way question timed out during Specify; the slice uses a static preview
  page plus the real-page E2E, and records the skipped assumption.

## Why the flag belongs at the source, not in the chooser JS

The preview dialog is shared by ordinary entries, chooser options, songs, passages, media and
PDFs. One `data-can-edit` on the split is the existing contract: the dialog already disables
gaps and hides the mode control from it. Supplying the flag per source keeps the rule in the
template that renders the option, and it also fixes the page-level source that the dialog
finds first. A chooser-only JS flag would need to know the anchor and would leave the page
source editable for any direct preview.

## Ordinary single-screen read-only

A single-screen entry has no content line after the last, so there is no split to save: the
`can_break_after` view is true for every line except the last, and the single-screen boundary
is the whole entry. The read-only path must therefore suppress gap rows for a single-screen source; there is no
editable single-screen case after the owner's decision, and the condition does not apply to
any editable single-screen path. The page-level flag
must be `item.option_of or item.default_screen_mode == 'single_screen'` for ordinary entries,
so a single-screen ordinary entry is read-only and a multi-line ordinary entry stays editable.

## Measurements and base comparison

- Live e2e at 1440×900: read-only footer 44.5px; editable footer 67px.
- Doa Damai (3 lines, multi-line, default): 2 gap rows, 1 set after line 2.
- Doa Perubahan (4 lines, custom `[1]`): 3 gap rows, 1 set after line 1.
- Doa Singkat (2 lines, single-screen): 0 gap rows.
- Ordinary Doa Penutup (3 lines, multi-line, editable): 2 gap rows, editable; footer 67px.
- Ordinary Doa Lain (3 lines, single-screen): currently 2 gap rows and editable; after the
  slice it must be 0 gap rows and footer 44.5px. The change is not yet applied (the implementation
  is behind Gate 2).
- New test on the base: the option source is editable (`canEdit=true`), so the read-only
  assertions fail; on the slice they pass.
- The full `test_tatib_templates` module has pre-existing failures on develop (dark-theme ink
  assertions in the chosen-row/Set tests, and the copy-confirmation layout/height). They are
  identical on the base and are not caused by this slice.

## No unknown variants

The request names the chooser text preview and the screen split. The relevant spec 167 FR-013/FR-015,
the preview modal and `preview.js` are all read; there is no second chooser, no separate preview
route, and no template-specific preview component.