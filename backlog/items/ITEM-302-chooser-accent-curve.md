---
id: ITEM-302
status: done
title: 'The Generate chooser chosen-option accent curves with the row'
type: fix
priority: P2
effort: S
created: 2026-12-12
updated: 2026-12-12
spec: specs/278-chooser-accent-curve
branch: feat/278-chooser-accent-curve
pr: #712
issue: 960
closed_at: 2026-12-12
closed_reason: merged into develop (PR #712)
bump: —
release_version: 1.52.0
---

# ITEM-302: The Generate chooser chosen-option accent curves with the row

## Summary

The Generate chooser marks the already-chosen option with a 3px accent bar down the row's
left edge. Today that bar is a straight slab clipped by the row's corner. The notification
toast marks itself with a 3px left border that curves inside its 10px corner. Make the
chooser marker use the same construction so the accent follows the row's corner instead of
meeting it as a straight edge.

## Notes

Follow-up to spec 266 FR-021 (the chosen-option marker). No new route, server view or
colour literal. The row and the toast both use a 10px corner; the marker should be the
row's left border on a full-size layer, not a 3px box clipped by the row's overflow.
Spec 266's pack stays untouched as the record of what shipped then. The two screenshots
sent with the request did not reach the agent, so the target is read from the code; the
slice is reopenable if they showed a different strip.

## Acceptance sketch

- Given the Generate chooser with a chosen option, when it opens, the chosen row's left edge
  shows a 3px accent that follows the row's 10px corner at the top and bottom, and the row's
  box, content and position do not move.
- Given an unchosen option row, no accent is drawn; the row's 1px divider stays.
- Given the notification toast, its 3px left accent uses the same 10px corner; the chooser
  marker matches it.
- Given hover, press, selected or chosen states, the marker remains and the row's other
  states are unchanged.

## Links

- Spec: [278](../specs/278-chooser-accent-curve/spec.md)
- Related: spec 266 FR-021 (`specs/266-button-family-states/spec.md`)