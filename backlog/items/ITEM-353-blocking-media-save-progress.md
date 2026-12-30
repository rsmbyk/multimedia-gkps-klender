---
id: ITEM-353
status: done
title: 'Live saving progress on the Save button while a media entry saves, with the save non-cancellable and the file non-replaceable'
type: feat
priority: P2
effort: S
created: 2026-12-29
updated: 2026-12-30
spec: specs/321-upload-progress-and-cancel
branch: feat/321-upload-progress-and-cancel
pr: 1031
issue: 1029
closed_at: 2026-12-30
closed_reason: merged into develop via #1031
bump: patch
release_version:
---

# ITEM-353: Live saving progress on the Save button while a media entry saves, with the save non-cancellable and the file non-replaceable

## Summary

Saving a media entry that uploads bytes looks stale: the Save button disables,
but its label stays `Save` while the companion imports the file (measured on the
develop stack: `Save` at +0.28 s, +0.49 s, +1.34 s; the dialog just closes at
+2.29 s) and the modal shows nothing — the same still dialog whether the app is
working or hung. After choosing a file the drop area also keeps the previous
state for ~1 s while the companion checks it. Show live progress on the Save
button from the press (the online path's `Uploading… N%` on the companion import
too, `Saving…` for every phase without a total), a `Checking…` state in the drop
area while a chosen file is checked, make the save non-cancellable: the Cancel
button disabled and a backdrop click or Escape doing nothing while it runs, and
make the chosen file non-replaceable while saving (neither from the file picker
nor from the Media Library picker). Owner, gate 1 (2026-12-29): "no, use the
current progress on the button" then "the modal stales when i click the save
button while the app doing something i dont know what. and the upload indicator
on the button does not show" then "the save process should not be cancelable.
disable the cancel button and the modal's overlay click while saving the
media/file" then "also prevent them from replacing the files (either from file
picker or media library picker)".

## Notes

- Owner report (2026-12-29): "i want the app to show a blocking upload (or save)
  progress when saving the media entry modal"; gate-1 follow-ups (2026-12-29):
  "the current productionthe modal stales when i click the save button while the
  app doing something i dont know what. and the upload indicator on the button
  does not show", "the save process should not be cancelable. disable the cancel
  button and the modal's overlay click while saving the media/file", and "also
  prevent them from replacing the files (either from file picker or media library
  picker)".
- Owner at gate 1 (2026-12-29), in order: "can you show me some previews first?"
  → nested dialog → full-width bar → withdrawn → "no, use the current progress on
  the button" → the stale-modal report → the non-cancellable save → the
  non-replaceable file (final shape).
- Probe on the develop stack (6.1 MB PDF, companion reachable, inspect/import
  slowed 300 ms): after choosing, the drop area keeps the idle prompt at +250 /
  +500 / +750 ms (selected at +1000 ms); after Save the button reads `Save` at
  +0.28 s, +0.49 s, +1.34 s, `POST /v1/import` runs unseen, and the dialog closes
  at +2.29 s from the press.
- Today (`static/web/media-entry.js`): the companion import uses `fetch` (no
  upload progress); only `putOnline`'s XHR sets `Uploading… N%` during the PUT —
  not during the register/begin requests before it or the completion after. A
  save can be cancelled today through `#mediaCancelUploadDialog` (spec 273), and
  the chosen file can be replaced mid-save: the Choose another file buttons
  (`[data-media-choose]`), the hidden file input (`[data-media-file]`), a drop
  and the Media Library picker rows (`[data-media-library-list] [data-media-hash]`)
  all stay live while `uploadState.busy` is true.

- Push 2026-12-30: PR #1031 opened as a draft on `develop` with `Refs #1029`; the card moves to `In review` with the PR number (C-BOARD-GIT).

## Acceptance sketch

- Pressing Save disables the button and changes its label in the same frame —
  `Saving…` at once, `Uploading… N%` while the bytes move (companion import as
  online), `Saving…` again while registering; the label never reads `Save` again
  while the save runs; no dialog, overlay, bar or spinner is added.
- After choosing or dropping a file the drop area shows the file's name with
  `Checking…` and Save stays disabled until the check answers.
- While the save runs the modal cannot be cancelled: the Cancel button is
  disabled, a click on the modal's backdrop does nothing and Escape does nothing;
  `#mediaCancelUploadDialog` does not open for a media entry save (modifies
  `media-library/R8`'s confirmation-first rule). When the save ends — success
  closes the modal; failure returns it editable with `Save` on the button — the
  Cancel button is enabled and the modal closes normally. The `Checking…` state
  stays dismissible; the row's Share online cancel and the Transfers dialog are
  untouched.
- While the save runs the chosen file cannot be replaced: the Choose another file
  buttons (`[data-media-choose]`) and the file input (`[data-media-file]`) are
  disabled, a file dropped on the drop area is ignored, and the Media Library
  picker rows (`[data-media-library-list] [data-media-hash]`) are disabled;
  switching tabs stays possible (viewing only). When the save ends — success
  closes the modal; failure returns it editable with the chosen file intact —
  those controls are enabled again. The `Checking…` state stays replaceable as
  today (a second file abandons the check).
- A failed save puts `Save` back on the enabled button and the error dialog names
  the cause; a successful save closes the modal as today.

## Links

- Spec: specs/321-upload-progress-and-cancel/spec.md
- Related items: ITEM-352, ITEM-354
