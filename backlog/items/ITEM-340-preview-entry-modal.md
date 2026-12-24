---
id: ITEM-340
status: done
title: 'Preview the current value in a service entry''s new/edit modal'
type: feat
priority: P2
effort: M
created: 2026-12-12
updated: 2026-12-13
spec: specs/281-entry-modal-preview
branch: feat/281-entry-modal-preview
pr: #723
issue: #722
closed_at: 2026-12-13
closed_reason: merged into develop (PR #723)
bump: patch
release_version: 1.52.0
---

# ITEM-305: Preview the current value in a service entry's new/edit modal

## Summary

Every service entry modal — Text, Passage, Song and Media, in Create and Edit —
carries only Save and Cancel. A Preview control opens the same read-only entry
preview the stage uses, built from what the form currently holds, so the operator
sees the rendered text, passage, selected verses or media before saving. The
preview is built live from the form, not from the saved row, so unsaved changes
appear; a media file chosen but not yet saved is read from the browser's file
bytes, because the file is only copied to the Media Library on save.

The preview is read-only: it shows the value, it does not edit it. Screen-break
editing stays on the stage's own preview, which already has a saved entry to save
breaks to. For a text entry whose line shape has changed, the preview shows the
reset split the way Save will store it.

## Notes

- Reuses the preview dialog (`#previewModal`) and its renderers: text split with
  its screen mode, passage paragraphs, song verse tabs, and media by local
  identity.
- A new server endpoint builds the preview fragment from the form's current
  values; the markup stays in the template, so the stage and the modal cannot
  drift.
- Media: an image, audio, video or PDF chosen in the modal is previewed from a
  browser object URL; a file already in the Media Library is previewed by its
  sha256. Slides (PPTX) chosen but not saved have no local PDF yet, so their
  preview shows the file's identity and says the slides render after save.
- The control is disabled until the form can be previewed: empty text, a
  passage without book/chapter/start verse, a song without a song or verses, and
  media without a chosen file.
- No change to what Save submits, and no new model field.

## Acceptance sketch

- New Text with any non-blank text: Preview is enabled and shows the text under
  the selected Multi-line/Single-screen mode, with no editable gaps and the mode
  read out in the footer.
- Edit Text whose text and line shape are unchanged: Preview shows the saved
  split and the current text; with the text edited so its line shape changed,
  it shows the split Save will reset (default mode, no custom breaks).
- New or Edit Passage with book, chapter and start verse: Preview shows the
  reference and every verse in the range, and follows a changed range.
- New or Edit Song with a song and at least one verse: Preview shows the heading
  and the selected verses under their tabs, and follows a changed song or
  selection.
- New or Edit Media with a chosen file: Preview shows the image, audio, video or
  PDF from the file; a library file shows by its sha256; a chosen PPTX shows
  its identity and the post-save note.
- Preview is disabled when the form cannot be previewed yet, and enabled by the
  same rules that enable Save.
- Escape or a click on the overlay closes only the preview; the entry modal
  stays open with its values, and focus returns to Preview.

## Links

- Spec: [281](../specs/281-entry-modal-preview/spec.md)
- Related: spec 032 (`specs/032-entry-preview-modal/spec.md`), spec 085,
  spec 153, spec 210, spec 235, spec 279 (read-only previews)