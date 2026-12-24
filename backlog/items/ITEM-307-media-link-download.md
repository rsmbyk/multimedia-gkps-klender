---
id: ITEM-307
status: done
title: 'Add a media file to the Media Library from a link'
type: feat
priority: P1
effort: L
created: 2026-12-13
updated: 2026-12-13
spec: specs/284-media-link-download
branch: feat/284-media-link-download
pr: 733
issue: 729
closed_at: 2026-12-13
closed_reason: merged into develop (PR #733)
bump: minor
release_version: 1.52.0
---

# ITEM-307: Add a media file to the Media Library from a link

## Summary

Operators currently download a file themselves (WhatsApp group, an online YouTube downloader, Google Drive) and then upload it. Add an **Add from link** action on the Media Library page: paste a YouTube, Google Drive file, or direct HTTPS file link, see what the app parses from it, begin the download, and watch it in the Transfers dialog with its service and source link. The companion downloads in the background under the unchanged 200 MB limit, verifies the real content type from the bytes, and saves supported files into the library, after which they behave like any uploaded file.

## Notes

- The feature was designed with the owner in conversation on 2026-12-13: Media Library page placement (not the entry dialog), YouTube in the first slice, automatic best-format choice, 200 MB hard stop. A first implementation attempt was discarded at the owner's request for skipping process stages; this card restarts the slice through the full loop.
- Declared metadata (HEAD headers, yt-dlp estimates) is a preview only; the binding checks stay the companion's streamed size cap and content-signature detection.
- WhatsApp stays manual (no per-file downloadable link). Google Drive folder handling is a Clarify question in the spec.

## Acceptance sketch

- Given a Drive/direct link, when parsed, then the modal shows declared filename, type, and size before downloading.
- Given a YouTube link, when parsed, then the modal shows the title and chosen format (best estimating ≤ 200 MB).
- Given Begin download, then the Transfers dialog shows service, source link, and progress, and the modal may close without cancelling it.
- Given a finished supported file ≤ 200 MB, then it is in the Media Library like an upload; oversize, unsupported, private, or non-HTTPS results fail by name with nothing saved.
- Given the companion unavailable, then Add from link is disabled.

## Links

- Spec: [284](../specs/284-media-link-download/spec.md)
- Related items: spec 103 (local Media Library), spec 112 (temporary handoff transfers), spec 273 (`media-library/R8`)
