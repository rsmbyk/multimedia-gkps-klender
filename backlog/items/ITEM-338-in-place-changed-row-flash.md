---
id: ITEM-338
status: backlog
title: 'Only changed rows flash after an in-place update'
type: fix
priority: P2
effort: S
created: 2026-12-24
updated: 2026-12-25
spec:
branch:
pr:
issue: 994
closed_at:
closed_reason:
bump:
release_version:
---

# ITEM-338: Only changed rows flash after an in-place update

## Summary

After an in-place update (the quiet refresh, spec 293), only the rows whose
content changed carry the flash cue (`row-flash` / `tatib__flash`); the
unchanged rows keep their DOM nodes and do not flash. Recorded from issue #994.

## Notes

- The card was missing from the repo when issue #994 was triaged (2026-12-25):
  the issue body points at `backlog/items/ITEM-338-in-place-changed-row-flash.md`,
  which existed on no branch. This file reconstructs it from the issue title.
- Context: spec 293 FR-004 gives an edited row/entry the existing flash cue
  (`tatibRowFlash` 2.6s for sidebar rows, `tatibFlash` 1.3s for stage entries),
  while SC-002 keeps unchanged rows from being repainted. The title matches that
  designed behaviour, so the card needs the reporter's expectation — what
  should flash beyond the changed rows, or which changed rows do not flash.
- Where the cue is applied: `static/web/reading.js` `diffQuietGroup()`
  (`if (old.html !== record.html) record.el.classList.add(flashClass)`), called
  from `applyQuietChanges()`.

## Acceptance sketch

- State the expected flash behaviour after an in-place update (which rows
  flash, which do not) and make the page match it.

## Links

- Spec: [293](../../specs/293-in-place-list-updates/spec.md) (the in-place list
  updates — flash cue FR-004, unchanged rows SC-002)
- Related items: ITEM-335 (spec 310), ITEM-247 (song sort retained)
