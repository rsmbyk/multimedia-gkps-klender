---
id: ITEM-291
status: done
title: 'Replace the file on a media entry'
type: feat
priority: P1
effort: M
created: 2026-12-10
updated: 2026-12-11
spec: specs/271-replace-media-entry-file/spec.md
branch: feat/271-replace-media-entry-file
pr: 697
issue: 958
closed_at: 2026-12-11
closed_reason: merged into develop (PR #697)
bump: minor
release_version: 1.52.0
---

# ITEM-291: Replace the file on a media entry

## Summary

A media entry's edit form currently lets the operator rename the entry only; the file reference is
read-only and the stated recovery is to create a new entry and delete the old one. This slice lets
the operator replace the file in place, from the same Upload and Media Library sources used to
create it, while keeping the entry's title, position and kind. The old file stays in the Media
Library, unused. The change supersedes spec 103's "Edit changes only the title" rule.

## Notes

- The replacement must go through the companion's `/files`, `/inspect` and `/import` paths and the
  existing `/editor/media/register` endpoint before the entry save, so the server has the new
  `MediaIdentity` and the file is present on this computer.
- `MediaEntryForm` must stop disabling `media`/`media_filename` on edit while still disabling
  `kind`; the version guard and `entry_save` already handle the write.
- The edit dialog becomes a 480px / up-to-736px dialog with a current-file strip, Upload/Media
  Library tabs, a scrolling library panel, the title field and a fixed Save/Cancel row. The preview
  is `specs/271-replace-media-entry-file/preview/preview.html`.
- The old `MediaIdentity` is never deleted or modified; the library's existing cleanup is untouched.
- Tests: form validation (media change allowed, kind change rejected), E2E replacement from the
  library and by upload, missing-current-file recovery, failed-replacement leaves the entry
  unchanged, and the existing media/projector/dock suites.

## Acceptance sketch

- Open a media entry, Edit, choose a different file from the Media Library (or upload one), save:
  the entry keeps its title and position, points at the new file, and the stage/projector show it.
- A missing current file can be replaced; the entry becomes available again.
- The old file remains in the Media Library and is not deleted by the replacement.
- A failed replacement (library unavailable / un-inspectable file) leaves the entry unchanged and
  shows a clear error.
- `multimedia.web.test_media`, the editor/projector tests, `tests.e2e.test_media_library`,
  `test_projector` and `test_obs_dock` stay green.

## Links

- Spec: [271 — replace the file on a media entry](../../specs/271-replace-media-entry-file/spec.md)
- Supersedes the title-only rule in [103 — local media library](../../specs/103-local-media-library/spec.md)
