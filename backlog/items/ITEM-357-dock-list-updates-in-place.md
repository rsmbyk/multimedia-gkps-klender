---
id: ITEM-357
status: done
title: 'The dock''s runner list updates in place when a service changes'
type: fix
priority: P2
effort: M
created: 2026-12-31
updated: 2026-12-31
spec: specs/323-dock-download-progress
branch: feat/323-dock-download-progress
pr: 1037
issue: 1035
closed_at: 2026-12-31
closed_reason: merged into develop via #1037
bump: patch
release_version:
---

# ITEM-357: The dock's runner list updates in place when a service changes

## Summary

When a service changes while the OBS dock is showing it, the dock rebuilds the
whole runner list (`renderList()` → `entryList.replaceChildren()`): every row and
block is a new DOM node, hover and pointer state are lost, hand-opened blocks are
rebuilt, the scroll position is re-clamped and one edited entry repaints every
row. The dock's own rule (`dock/R21`) already says only rows that changed shall be
repainted; the code does not. The list should reconcile by entry key in place and
flash the changed row with the reading shell's shared soft cue.

## Notes

- Owner request (2026-12-31): "i want to fix and revamp some of the in-place
  update behavior in the dock"; asked which symptom they had seen: "i dont know if
  they are actually happen, but make sure both of those are fixed" - the whole-list
  rebuild and the jump / lost open block / lost hover.
- Today (`static/web/obs-dock.js`): the 10 s version re-read
  (`applyFreshData`) and the same-browser `update` message run `renderList()`,
  which clears `#entryList` and rebuilds every `li.entryli`, the three pinned
  slots and the NEXT band; `sync()` then re-marks rows. `loadServiceData` skips an
  identical payload only for its own quiet path.
- The reading shell's in-place rule (reading/R85) and its shared flash cue
  (`targetFlash`, spec 320) are the precedent; the dock has no flash today.

- Push 2026-12-31: PR #1037 opened as a draft on `develop` with `Refs #1035`; the card moves to `In review` with the PR number (C-BOARD-GIT).

## Acceptance sketch

- Edit one entry elsewhere: within a poll the changed header row updates in place
  and flashes with the shared soft cue; every other row keeps its DOM node.
- An added row enters at its ordered position, a removed row leaves, neighbours
  slide; the live row, open blocks, scroll offset and pinned strips stay as they
  were.
- Reduced motion lands the change instantly with only the flash colour.

## Links

- Spec: specs/323-dock-download-progress/spec.md
- Related items: ITEM-356
