---
id: ITEM-293
status: done
title: 'Upload a media entry file without the companion'
type: feat
priority: P1
effort: L
created: 2026-12-11
updated: 2026-12-11
spec: specs/273-upload-media-without-companion/spec.md
branch: feat/273-upload-media-without-companion
pr: 703
issue: 700
closed_at: 2026-12-11
closed_reason: merged into develop (PR #703)
bump: minor
release_version: 1.52.0
---

# ITEM-293: Upload a media entry file without the companion

## Summary

Creating a media entry today sends the file bytes to the loopback companion
(`media-entry.js`: `/status`, `/inspect`, `/import`) and only the verified
metadata to Django. When the companion is not running or not installed on
this computer, choosing a file fails and Save stays disabled — no media
entry can be created, and the spec 271 file replacement cannot be used
either. This slice gives the Upload tab a companion-free path so the entry
can be created anyway; where the bytes are held in that path is the first
Clarify decision (spec §Open questions).

## Notes

- The companion-present flow is unchanged: local copy first, existing note
  copy, existing Media Library tab.
- Candidate byte homes to decide in Clarify: the existing temporary R2
  handoff (`multimedia/media_handoff.py` signed URLs, seven-day expiry,
  projector companion acquires by SHA-256), Django/server storage, the
  browser until the companion returns, or metadata-only.
- Family detection today is the companion's signature check
  (`detect_family`); the companion-free path needs an authority for family
  (browser mirror, extension mapping, or server inspection) — Clarify.
- Limits stay: five families, plain filename, 1 byte–200 MB.
- Tests will follow the slice's traceability table; expect unit coverage of
  any new register/share ordering plus E2E with the companion unreachable.

## Acceptance sketch

- With the companion unreachable, New media → Upload a supported file →
  Save: the entry is created and points at the uploaded file's identity.
- The same file with the companion present behaves exactly as today.
- An unconfigured or failed companion-free destination refuses the save
  with a named cause and leaves no half-created entry (final wording per
  Clarify).
- `multimedia.web.test_media`, the editor tests and
  `tests.e2e.test_media_library` stay green; new E2E covers the
  companion-down upload.

## Links

- Spec: [273 — upload a media entry file without the companion](../../specs/273-upload-media-without-companion/spec.md)
- Builds on: [271 — replace the file on a media entry](../../specs/271-replace-media-entry-file/spec.md), [103 — local media library](../../specs/103-local-media-library/spec.md)
