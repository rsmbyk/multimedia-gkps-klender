---
id: ITEM-356
status: done
title: 'The dock shows each media entry''s file availability and download progress'
type: feat
priority: P2
effort: M
created: 2026-12-31
updated: 2026-12-31
spec: specs/323-dock-download-progress
branch: feat/323-dock-download-progress
pr: 1037
issue: 1034
closed_at: 2026-12-31
closed_reason: merged into develop via #1037
bump: patch
release_version:
---

# ITEM-356: The dock shows each media entry's file availability and download progress

## Summary

In the OBS dock's runner a media entry shows only its filename and kind mark: the
operator cannot tell whether its file is on this computer, only shared online, or
missing, nor whether a download is running and how far it has got. The dock should
show a download-state mark on every media entry's header row — available, available
online, not available, downloading with progress, failed — and move it in place as
the companion's transfer advances.

## Notes

- Owner request (2026-12-31): "i want the dock to display the download
  indicator/progress for media entries so that i know if a file is available or
  not, and its download progress".
- Today (`static/web/obs-dock.js`): `refreshCompanion276()` reads the companion's
  `/v1/files` and `/v1/transfers`; `maybeReconcile276()` starts a silent
  auto-download for the live media entry only (spec 314 FR-006) via
  `/media-library/cloud/manifest/` and `/media-library/cloud/<sha>/download/`;
  `startMediaBytePoll276()` polls every 2 s while the live file is not local; the
  transport row narrates no byte state (owner call of spec 314) — the only hint is
  the disabled play button when bytes are not ready.
- A media entry's block carries one `.screenerow--media` row with the family label
  only (`Image`/`Video`/`Audio`/`PDF`/`Slides`).

- Push 2026-12-31: PR #1037 opened as a draft on `develop` with `Refs #1034`; the card moves to `In review` with the PR number (C-BOARD-GIT).

## Acceptance sketch

- Every media entry in the open service - live or not - carries a state mark in its
  header row: available on this computer, available online, not available,
  downloading with progress, failed; unknown (local library unavailable) when the
  companion cannot be reached.
- Every media entry's file downloads automatically regardless of which entry is
  live (owner, 2026-12-31), and the companion keeps retrying until it is downloaded
  or the file is no longer available online.
- A poll that advances the transfer's `bytes_done` moves the mark in place - the
  same row node, no rebuild, no flash.
- Completion turns the mark available without a refresh; a failed transfer names
  its error.

## Links

- Spec: specs/323-dock-download-progress/spec.md
- Related items: ITEM-357
