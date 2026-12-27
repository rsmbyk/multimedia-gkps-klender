---
id: ITEM-338
status: done
title: 'Only changed rows flash after an in-place update'
type: fix
priority: P2
effort: S
created: 2026-12-24
updated: 2026-12-25
spec: 311-in-place-changed-row-flash
branch: fix/311-in-place-changed-row-flash
pr: 1000
issue: 994
closed_at: 2026-12-25
closed_reason: merged into develop (PR #1000)
bump: patch
release_version: 1.53.0
---

# ITEM-338: Only changed rows flash after an in-place update

## Summary

An in-place save on the reading shell flashes every sidebar row and stage entry, including rows nobody changed. The quiet-refresh diff compares each row's complete live HTML with the fresh server HTML, so client-only focus and keyboard-navigation state, leftover cue classes, and server order bookkeeping make unchanged rows look edited.

## Notes

- Owner report, 2026-12-24: a save should flash only the changed or edited rows, but all rows flash.
- The request was read as picking this card into Speccing (BRD-04); Ready still requires gate 1.
- Observed on the current code: after editing a song in its songbook, every song row receives `row-flash`; after editing a service entry, every stage entry receives `tatib__flash`. Unchanged song rows differ only in their `data-o` order index when the edited song moves in last-modified order; unchanged sidebar and stage rows also carry client-set `tabindex`, `data-nav-group`, focus-restoration classes and earlier flash classes.
- Scope: reading shell lists covered by `reading/R85` (sidebar songbooks, songs including tables of contents, services, and stage entries). The Media Library has no flash cue and is unchanged.
- No server, API, template or storage change is expected; the fix is in the quiet-refresh change classification.
- Gate 1 accepted 2026-12-24 after preview review, including the added-row flash. Card stays in Speccing until the owner promotes it to Ready (BRD-04).

## Acceptance sketch

- Edit a song and save: only the edited song row shows the flash cue; the other rows stay unflashed and keep their DOM nodes.
- Edit a service entry and save: only the edited stage entry shows the flash cue; its neighbours stay unflashed.
- Add or delete an entry: the new row enters or deleted row leaves as today; unchanged entries and rows whose only change is their order position or number do not flash.
- A row that already carried a flash cue, quiet-focus state or keyboard tab stop from earlier activity does not flash again unless its own content changed in the current save.

## Links

- Spec: [311](../../specs/311-in-place-changed-row-flash/spec.md)
- Related items: ITEM-314 (spec 293, in-place list updates); ITEM-276 (spec 258, freshness motion); ITEM-301 (spec 276, keyboard navigation)
