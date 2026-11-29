---
id: ITEM-280
status: done
title: 'Generated entries carry the slot title'
type: fix
priority: P2
effort: S
created: 2026-11-29
updated: 2026-11-29
spec: specs/260-slot-entry-titles/spec.md
branch: feat/260-slot-entry-titles
pr: 663
issue: 662
closed_at: 2026-11-29
closed_reason: merged into develop (PR #663)
bump: patch
release_version: 1.37.17
---

# ITEM-280: Generated entries carry the slot title

## Summary

A service generated from a template names its new entries after whatever was typed in the Set
modal — or after a chosen option — instead of the fill-in or choice that stood for that line in the
order. Use the slot's title for the generated entry, and start the text/media Set modal with that
title already filled in and locked.

## Notes

- Capability: `reading/R36` (modified).
- The lock is on the fill-in **Set** path only; ordinary Add/Edit and a choice's Add option keep
  their editable Title fields.
- The template itself is never written by validation or generation.

## Acceptance sketch

- A generated text/media entry from a fill-in carries the fill-in's title, not the form's title.
- A generated entry from a choice carries the choice's title, not the picked option's title.
- Text/media Set modals start with the slot title in a non-editable Title field, also after a
  validation error.
- Ordinary and Add option modals stay editable.

## Links

- Spec: [260](../../specs/260-slot-entry-titles/spec.md)
- Related items: [ITEM-270](ITEM-270-use-template-progress.md), [ITEM-276](ITEM-276-use-template-progress-persist.md)
