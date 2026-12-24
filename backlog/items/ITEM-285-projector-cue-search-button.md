---
id: ITEM-285
status: done
title: 'Projector corner cue has no pointer path to passage or song search'
type: feat
priority: P1
effort: S
created: 2026-11-30
updated: 2026-11-30
spec: 263-cue-search-button
branch: feat/263-cue-search-button
pr: 680
issue: 679
closed_at: 2026-11-30
closed_reason: merged into develop (PR #680)
bump: patch
release_version: 1.52.0
---

# ITEM-285: Projector corner cue has no pointer path to passage or song search

## Summary

Passage or song Go To is keyboard-only (`G`) on the projector. The corner cue already exposes the
service list and the shortcuts sheet to a pointer operator, but not the Go To search.

## Notes

- The slice adds a magnifier button beside the service-list button. It calls the existing
  `openFind('g')` path; the panel, index, lookup, detour and Back are unchanged.
- While the panel is open the button's coordinates belong to the panel's dismiss overlay, matching
  the service-list button's layer behaviour; `aria-expanded` mirrors both pointer and keyboard
  openings.
- Measured at 1920×1080: 24×24 button at x=58, 19×19 icon, every following cue child shifted 26px,
  shortcuts button unchanged at x=1854.

## Acceptance sketch

- Clicking the magnifier opens Go To with its input focused and no extra request.
- The button is present on an empty stage, hidden with the cue by `C`, and inert while a recording
  plays or another corner layer owns the pointer.
- The overlay closes the panel on a click at the button's coordinates; `G` and `Escape` keep the
  same meaning and mirror `aria-expanded`.

## Links

- Related: capability [`projector/R19`](../../docs/spec/projector.md).
