---
id: ITEM-289
status: done
title: 'Reduce the rail tooltip hover delay to 150 ms'
type: fix
priority: P2
effort: S
created: 2026-12-06
updated: 2026-12-06
spec: specs/268-rail-tooltip-delay/spec.md
branch: fix/268-rail-tooltip-delay
pr: 692
issue: 691
closed_at: 2026-12-06
closed_reason: merged into develop (PR #692)
bump: patch
release_version: 1.52.0
---

# ITEM-289: Reduce the rail tooltip hover delay to 150 ms

## Summary

The main rail's hover tooltip waits 600 ms before it appears, which reads as sluggish when moving
across the rail. Shorten the shared hover delay to 150 ms so the main rail labels — and the mini
book-tile labels that use the same constant — arrive promptly. Keyboard focus stays immediate and
touch keeps no hover tooltip.

## Notes

- The knob is `HOVER_DELAY` in `static/web/reading.js`; one constant feeds both the rail tooltip
  (`bindTip`) and the floating mini book-tile tip (`bindFloatTip`).
- A shorter delay does not change the tooltip's position, appearance, or 130 ms fade.

## Acceptance sketch

- Hovering a rail button opens its label about 150 ms after pointer entry, not 600 ms.
- Hovering a mini book tile opens its floating label at the same 150 ms.
- Keyboard focus still opens a label at once; touch still raises none.

## Links

- Spec: [268 — Rail tooltip delay](../../specs/268-rail-tooltip-delay/spec.md)
- Related items: —
