---
id: ITEM-354
status: done
title: 'Share online answers at once and its upload can be cancelled'
type: fix
priority: P2
effort: S
created: 2026-12-29
updated: 2026-12-30
spec: specs/321-upload-progress-and-cancel
branch: feat/321-upload-progress-and-cancel
pr: 1031
issue: 1030
closed_at: 2026-12-30
closed_reason: merged into develop via #1031
bump: patch
release_version:
---

# ITEM-354: Share online answers at once and its upload can be cancelled

## Summary

Clicking Share online in the Media Library leaves the row exactly as it was
until the next status poll shows the transfer, and the button can be clicked
again meanwhile; the cancel ring then reports nothing until that same poll, and
the companion stops an upload only between 1 MB blocks, so a cancelled upload
keeps sending. The row should show an indefinite upload progress the moment the
button is pressed, turn into the determinate ring when the transfer starts, and
cancel should stop the upload and answer at once.

## Notes

- Owner report (2026-12-29): "the responsiveness of the 'Share online' button
  which freezes after you click it and only turn into the upload progress after
  the upload actually starts. turn it into an indefinite upload progress while
  checking/waiting for the upload to start. the cancel upload button also kind
  of not working. even if you press it, the upload still continues."
- Today (`static/web/media-handoff.js`, `static/web/media-library.js`): the row's
  share button calls `gkpsMediaHandoff.share()`, which posts the share-begin
  request, starts the companion transfer and polls; the row only redraws from the
  handoff's 2-second poll (`media:status`). The cancel ring's click sends
  `DELETE /v1/transfers/<id>` and calls `refresh()`, which does not itself read
  `/transfers`, and the row's DOM node is rebuilt whenever a poll's `bytes_done`
  changes (`_gkpsSignature` includes it), replacing the button under a press.
- The companion's `TransferManager._upload` checks its cancel event once per
  1 MB block (`multimedia/local_transfers.py`), so the stop is observed only
  after the block in flight has been written to the socket; a cancel probe with
  a 5 MB file stopped after 2 blocks and the transfer ended `cancelled`.
- Transfers dialog's stop button already cancels a transfer in the same way.

- Push 2026-12-30: PR #1031 opened as a draft on `develop` with `Refs #1030`; the card moves to `In review` with the PR number (C-BOARD-GIT).

## Acceptance sketch

- Clicking Share online turns the button into an indefinite progress ring at
  once — before the server answers — and it becomes the determinate upload ring
  when the transfer starts; a failure returns the share button and names the
  cause.
- Pressing cancel on an upload stops it promptly (no further blocks sent), the
  row shows the cancellation at once, and the file returns to its share state.

## Links

- Spec: specs/321-upload-progress-and-cancel/spec.md
- Related items: ITEM-352, ITEM-353
