---
id: ITEM-332
status: done
title: 'Escape or right-click cancels a reorder drag'
type: feat
priority: P2
effort: S
created: 2026-12-23
updated: 2026-12-23
spec: 308-drag-cancel-escape-right-button
branch: feat/308-drag-cancel-escape-right-button
pr: 978
issue: 977
closed_at: 2026-12-23
closed_reason: merged into develop via #978
bump: patch
release_version: 1.52.0
---

# ITEM-332: Escape or right-click cancels a reorder drag

## Summary

While a service entry or a song verse is grabbed for reordering, pressing Escape or
clicking the right mouse button cancels the gesture: the grabbed item goes back to
its original position, both lists show the pre-drag order, and nothing is posted to
the server.

## Notes

- Two drag engines share this absence: `static/web/reorder.js` (Tata Ibadah contents
  entries) restores on `pointercancel`/`blur` but listens for neither Escape nor a
  right-button press, and `static/web/songs_verse.js` (song verses) has no cancel
  path at all — its `pointercancel` even ends the drag with a write.
- `reading/R60` (spec 241) already promises "Escape cancels it" for entries; this
  card makes that explicit and tested, extends it to the right button, and gives
  verses the same way out.
- Pointer grabs only. Keyboard arrow moves are completed moves and stay as they are.

## Acceptance sketch

- Grab a service entry, drag it over another row, press Escape: the entry is back
  where it started, numbers and stage agree, and no reorder request was posted.
- Same with a right-button press instead of Escape; the context menu does not open,
  and letting go of either button afterwards neither drops nor navigates.
- Same two cancels for a grabbed song verse, with the full lyric lines restored.

## Links

- Spec: [308](../../specs/308-drag-cancel-escape-right-button/spec.md)
- Related items: ITEM-256 (spec 241, reorder kept), ITEM-193 (spec 189, verse editing)
