---
id: ITEM-336
status: done
title: 'Undo a deleted legacy Tata Ibadah row'
type: feat
priority: P2
effort: S
created: 2026-12-24
updated: 2026-12-25
spec: 312-undo-legacy-row-delete
branch: feat/312-undo-legacy-row-delete
pr: 1001
issue: 984
closed_at: 2026-12-25
closed_reason: merged into develop (PR #1001)
bump: minor
release_version: 1.53.0
---

# ITEM-336: Undo a deleted legacy Tata Ibadah row

## Summary

Spec 310's Converge gap: deleting a legacy TataIbadahItem row (old rows on a
service) is the one successful stage save undo cannot take back, because the
web layer exposes old-item edit/save/delete only — there is no create
endpoint to replay a recreation against, and recreating the row as a
ServiceEntry would silently change its model.

## Notes

- Found in Converge pass 1 for spec 310 (2026-12-24); presented to the owner
  with the slice. Edits to legacy rows already undo/redo (spec 310, US1).
- Fix shape for whoever specs this: a small old-item create verb mirroring
  `old_item_save`'s guards (or an explicit decision that legacy-row deletes
  stay outside history permanently, recorded in reading/R96).

## Acceptance sketch

- Delete a legacy row on the reading stage, press Undo: the row is back at
  its seam as a TataIbadahItem; Redo deletes the recreated row.

## Links

- Spec: [310](../../specs/310-reading-stage-undo-redo/spec.md) (Converge gap G1)
- Related items: ITEM-335 (spec 310)
