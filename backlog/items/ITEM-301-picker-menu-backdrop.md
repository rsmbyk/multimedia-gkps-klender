---
id: ITEM-301
status: backlog
title: "Picker menus inside the entry modal get the modal's backdrop"
type: fix
priority: P2
effort: S
created: 2026-12-11
updated: 2026-12-11
spec: 277
branch: feat/277-picker-menu-backdrop
pr:
issue:
closed_at:
closed_reason:
bump:
release_version:
---

# ITEM-301: Picker menus inside the entry modal get the modal's backdrop

## Summary

The book filter and the chapter / verse pickers in the entry modal are popovers with a
transparent `::backdrop`, so they read as panels floating inside the modal instead of a layer
above the sheet it opened from. This gives every `.editor__picker-menu` half the modal's scrim —
the same `--backdrop` token at 50% (`color-mix(in srgb, var(--backdrop) 50%, transparent)`) and
the same 190ms `modal-backdrop-in` animation as `dialog.editor::backdrop` — so the menu reads as
a layer above the modal, visibly lighter than the modal itself.

## Notes

- CSS-only: no JS or HTML change. The menus are already popovers in the top layer.
- Scope: the passage entry modal's picker menus (book, chapter, from-verse, to-verse, song).
  The date calendar and other popovers are out of scope unless asked.
- Verified: the menu's computed `::backdrop` is half the dialog's in light
  (`rgba(20, 20, 18, .26)` vs `.52`) and dark (`rgba(0, 0, 0, .34)` vs `.68`) — same RGB, half
  alpha, 8-bit quantized; reduced motion disables the animation; outside clicks and Escape still
  close only the menu and leave the modal open; the menu's box and options are unchanged.
- Rev. 2 (2026-12-11): the owner asked for half; the full-strength `d1d07caa` is superseded by
  `color-mix(..., 50%, transparent)` and the renamed half E2E.
- Known unrelated red: ITEM-174 at 1200×900 (drawer backdrop) — not caused by this change.

## Acceptance sketch

- Add Passage → open Book → the area behind the modal is dimmed by half the modal's scrim, not
  transparent and not full.
- Open Chapter / From verse / To verse / Song → the same.
- Escape or an outside click closes only the menu; the modal stays.
- Reduced motion → no backdrop fade.

## Links

- Spec: 277
- Related: ITEM-089 (modal backdrop contrast), ITEM-174 (drawer backdrop, known red)