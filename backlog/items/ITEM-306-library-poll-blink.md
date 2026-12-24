---
id: ITEM-306
status: done
title: 'Media Library file list blinks every few seconds'
type: fix
priority: P1
effort: S
created: 2026-12-13
updated: 2026-12-13
spec: specs/283-library-poll-blink
branch: fix/283-library-poll-blink
pr: 727
issue: 726
closed_at: 2026-12-13
closed_reason: merged into develop (PR #727)
bump:
release_version: 1.52.0
---

# ITEM-306: Media Library file list blinks every few seconds

## Summary

The Media Library file list visibly blinks every few seconds while it sits idle. The local
companion handoff polls every 2 seconds and dispatches a `media:status` event each time, and
the library page re-renders its whole file list on every event — `replaceChildren()` rebuilds
every row even when nothing changed. Each rebuild resets hover and keyboard focus (reported
while using the spec 282 row hover/focus behaviour), and repaints the list.

## Notes

- Root cause traced 2026-12-13: `static/web/media-handoff.js` `setInterval(poll, 2000)`;
  every poll ends in `render()` dispatching `media:status`; the listener in
  `static/web/media-library.js` calls `render()` unconditionally when connected, and
  `render()` starts with `list.replaceChildren()`.
- Reproduced in the carried E2E (`tests/e2e/test_media_library_poll.py`): two identical
  `media:status` dispatches replace the row DOM nodes (red); a changed payload still redraws
  (green control).
- The poll's data genuinely changes only during a transfer (progress bytes) or the 60-second
  cloud-status refresh; idle polls carry identical `online`/`transfers` payloads.
- Spec 148 fixed the double-draw on refresh actions; this is the poll path re-drawing on a
  timer, a different trigger.

## Acceptance sketch

- Given the Media Library open and idle, when several poll cycles pass with no transfer, then
  the row DOM nodes are the same nodes (no rebuild, no blink, focus and hover survive).
- Given a status payload that actually changes (a file comes online, a transfer progresses
  or finishes), when it arrives, then the list redraws with the new state.
- Given the list, when Share/Remove/Save setting refreshes it, then it still draws exactly
  once (spec 148 behaviour preserved).

## Links

- Spec: [283](../specs/283-library-poll-blink/spec.md)
- Related: spec 148 (`specs/148-media-library-refresh-flicker/spec.md`), spec 282
  (`specs/282-media-row-hover-preview/spec.md`)
