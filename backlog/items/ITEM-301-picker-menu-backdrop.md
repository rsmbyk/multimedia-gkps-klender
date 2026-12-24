---
id: ITEM-301
status: done
title: "Picker menus inside the entry modal get the modal's backdrop"
type: fix
priority: P2
effort: S
created: 2026-12-11
updated: 2026-12-11
spec: 277
branch: feat/277-picker-menu-backdrop
pr: #711
issue: #710
closed_at: 2026-12-11
closed_reason: merged into develop (PR #711)
bump: patch
release_version: 1.52.0
---

# ITEM-301: Picker menus inside the entry modal get the modal's backdrop

## Summary

The book filter and the chapter / verse pickers in the entry modal are popovers with a
transparent `::backdrop`, so they read as panels floating inside the modal instead of a layer
above the sheet it opened from. This gives every `.editor__picker-menu` half the modal's scrim —
the same `--backdrop` token at 50% (`color-mix(in srgb, var(--backdrop) 50%, transparent)`) and
the same 190ms `modal-backdrop-in` animation as `dialog.editor::backdrop` — so the menu reads as
a layer above the modal, visibly lighter than the modal itself. The exit uses the
matching `modal-out` panel / `modal-backdrop-out` scrim animation (190ms) while the popover is
still open, then hides, so the close reads as the same morph as the entrance.

## Notes

- Half scrim is CSS-only; the exit adds the `closeMenu`/`closeMenus` state and the trigger
  origin in `entries.js` (the dismissal behaviour is unchanged: Escape/outside close only the
  menu and leave the modal open; the trigger switch swaps immediately).
- Scope: the passage entry modal's picker menus (book, chapter, from-verse, to-verse, song).
  The date calendar and other popovers are out of scope unless asked.
- Verified: the menu's computed `::backdrop` is half the dialog's in light
  (`rgba(20, 20, 18, .26)` vs `.52`) and dark (`rgba(0, 0, 0, .34)` vs `.68`) — same RGB, half
  alpha, 8-bit quantized; reduced motion disables the animation; outside clicks and Escape still
  close only the menu and leave the modal open; the menu's box and options are unchanged. Exit:
  E2E samples the exit before the keypress (the old code hid on the keydown); green with
  `modal-out`/`modal-backdrop-out`, red with the instant hide. Live 8766 probe: Escape, outside
  click and chapter switch pass; reduced motion closes immediately with `animation: none`.
- Rev. 2 (2026-12-11): the owner asked for half; the full-strength `d1d07caa` is superseded by
  `color-mix(..., 50%, transparent)` and the renamed half E2E.
- Rev. 3 (2026-12-11): the exit morph; spec 277 rev. 3; the exit E2E and live probe.
- Known unrelated red: ITEM-174 at 1200×900 (drawer backdrop) — not caused by this change.

## Acceptance sketch

- Add Passage → open Book → the area behind the modal is dimmed by half the modal's scrim, not
  transparent and not full.
- Open Chapter / From verse / To verse / Song → the same.
- Escape or an outside click closes only the menu; the modal stays.
- The exit morphs: the panel and scrim animate out together while the popover stays open, then
  hide; reduced motion closes immediately.
- Reduced motion → no backdrop fade.

## Links

- Spec: 277
- Related: ITEM-089 (modal backdrop contrast), ITEM-174 (drawer backdrop, known red)