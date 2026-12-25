---
id: ITEM-282
status: cancelled
title: 'Pause the 10 s polls on the dock and the overlay'
type: fix
priority: P0
effort: S
created: 2026-11-29
updated: 2026-12-25
spec:
branch: hotfix/1.37.19
pr:
issue: 953
closed_at: 2026-12-25
closed_reason: Retracted in 1.37.20 — no freeze reproduced; both polls live again
bump: patch
release_version: 1.37.19
---

# ITEM-282: Pause the 10 s polls on the dock and the overlay

## Summary

Stepping fast sometimes left the dock and the caption overlay showing one screen while the position
kept moving, every few seconds. Both surfaces ran a 10 s poll with a visible blind window, so the
polls are paused until the live-follow path is reworked.

## Notes

- **The dock's poll** (spec 259, ITEM-275) re-fetched the service on a version change and repainted
  the runner through `applyFreshData()`/`decide()`, which can also write the display back mid-step.
  The `update` message path still re-reads the service after a save in the same browser.
- **The overlay's poll** deleted the cached screens and called `sync()`, so between the delete and
  the arrival of a full `/projector?service=<id>` page the surface had nothing to paint and held the
  previous words — a freeze whose length is the fetch's.
- Both intervals are removed in `static/web/obs-dock.js` and `static/web/obs-overlay.js`, each with a
  comment naming this card. The projector's own version poll is untouched (hotfix 1.37.18 fixed its
  address).
- Consequence, accepted for now: a change made in **another browser** (OBS is its own browser) is no
  longer picked up while a surface stays open; it appears on the next open, or immediately for a save
  in the same browser.
- The 259 live-display E2E tests that assert the poll are red against this branch by design; they go
  green again with the rework, not by rewriting them.

## Acceptance sketch

- A fast forward/backward burst never leaves the dock or the overlay on one screen while the state
  moves on.
- A save in the same browser still repaints both surfaces at once.
- No `/freshness/page/` request originates from the dock or the overlay.

## Retraction (1.37.20)

The pause is retracted. No freeze was reproduced in either surface; the reported symptom was the
projector's empty stage (ITEM-281/283). Both polls are live again.

## Links

- Related items: [ITEM-275](ITEM-275-dock-version-aware-transitions.md), [ITEM-281](ITEM-281-projector-refresh-blank.md).
