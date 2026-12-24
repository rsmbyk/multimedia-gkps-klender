---
id: ITEM-301
status: done
title: 'Keyboard navigation: one Tab stop per control group, arrows inside it'
type: feat
priority: P1
effort: L
created: 2026-12-11
updated: 2026-12-11
spec: specs/276-reading-keyboard-navigation/spec.md
branch: feat/276-reading-keyboard-nav
pr: 709
issue: 708
closed_at: 2026-12-11
closed_reason: merged into develop (PR #709)
bump: minor
release_version: 1.52.0
---

# ITEM-301: Keyboard navigation in the reading surface

## Summary

Tab in the reading surface costs far more presses than the operator has controls. A survey of
`/tatib/100/` on the live build counted **1037 Tab stops**, of which **873** sit in the sidebars
before the reading stage's first control; the rail alone answers **7**, one per tile, and the entry
modals end their cycle on a dead stop at `<body>`. This slice makes the keyboard walk the same
groups the eye reads: one Tab stop per composite, arrows inside it, and no stop that paints nothing.

The behaviour is being defined with the owner one surface at a time, in this order.

## Notes

### Settled

1. **The rail** — one Tab stop; Arrow Up/Down move the ring inside it, Home/End take its ends,
   Enter/Space open the tile under the ring. The arrows only move; they never activate.
   Implemented in `static/web/rail-nav.js` + one focus-ring rule; covered by
   `tests/e2e/test_rail_keyboard.py`.

2. **The sidebars** — one Tab stop per list, Arrow Up/Down walking the rows, and the actions of
   the row the ring is on (Edit/Delete, or a reorder grip) as the next stop walked with Arrow
   Left/Right. The order within each sidebar is the owner's: filter, (toggle/sort), chevron, add,
   list, group. Implemented in `static/web/list-nav.js`; `#panelBody` 839 → 6 stops on a 278-row
   service list, `/tatib/100/` 1037 → 198 tab stops. Covered by `tests/e2e/test_sidebar_keyboard.py`.

   **Defect found in review and fixed:** opening a row (Enter on a book or chapter) navigated in
   place, and the shell's `reconcileNode` mirrored the fresh markup's attributes onto the live
   rows, dropping the `tabindex` the list had written — every row became a stop again and Tab
   walked the list row by row. Both modules now watch `tabindex` itself and re-apply the holder,
   writing only what differs so the observer cannot feed itself; the rail carries the same guard.
   Pinned by `test_the_list_keeps_one_stop_after_a_row_opens_a_page`.

3. **The service's entries list** — the same rule as the sidebars' lists, with one exception: an
   entry's reorder grip keeps Arrow Up/Down for moving the row, and the ring reaches the grip by
   Tab. Found in review: US2 had excluded this list. Covered by `tests/e2e/test_sidebar_keyboard.py`
   (the entries tests) and guarded by `tests.e2e.test_reorder`.

4. **The stage** — each cluster (`role="group"` / `data-nav-group`) is one Tab stop walked with
   Arrow Left/Right: the Bible toggle, a service's add rows and entry actions, the Media Library's
   pills and a file row's buttons. The song page's verse grip and edit alternate as separate
   stops, and the grip now reorders the verse with Arrow Up/Down (new keyboard support — only
   pointer dragging existed). `/tatib/327/` 27 → 9 stage stops and 1037 → 20 page stops;
   `/tatib/100/` 1037 → 66. Covered by `tests/e2e/test_stage_keyboard.py`.

5. **The form dialogs** — inside an open entry dialog, each choice group is one stop: the text
   form's screen-mode pair, the media form's Upload / Media Library tabs, and the song form's
   verse grid (one stop, arrows in 2-D, Space/Enter toggles a square; a re-rendered grid stays
   one stop and keeps its ring). A passage picker's Chapter / From verse / To verse trigger
   opens its menu when Tab lands on it, leaving the ring on the trigger; Tab away closes it and
   commits nothing, Escape closes it and is swallowed so the dialog's dirty-form leave prompt
   does not appear, and ArrowDown/Enter enters the list where Tab commits the highlighted option
   and closes. Tab on a highlighted song commits it and lands on the verse panel's All, not
   Cancel: the panel is revealed by the verse fetch, so the focus move waits for it.
   Tab away closes a picker and Tab right after closing (Escape) leaves the trigger instead
   of reopening it — the opener is the focusin handler, which fires when Tab lands on the
   trigger, not the trigger's own keydown. All/Clear use `aria-disabled` instead of
   `disabled`, so All stays a stop when every verse is ticked and the ring still reaches it
   before Clear; the song-picker Tab commit focuses All even when it is aria-disabled.
   `/editor/...` forms only — the reading surface
   keeps US4's scope. Covered by
   `tests/e2e/test_modal_keyboard.py`.

### To define

- The entry modals' cycle (the dead `<body>` stop after `Cancel`).
- The pickers' Tab contract in contexts outside the entry dialogs, and the TB/SIM and Normal/
  Template toggles inside their dialogs if the owner wants them as one stop too.

## Acceptance sketch

- Tab from the top of a reading page reaches each composite once, and every stop it lands on paints
  something the operator can act on.
- Inside a modal, Tab cycles within the dialog and never lands on the page behind it.
- The arrow keys move within a composite without changing what is selected or opened.
- Pointer behaviour is untouched: every control still clicks, hovers and opens as it does today.

## Links

- Spec: [276 — reading keyboard navigation](../../specs/276-reading-keyboard-navigation/spec.md)
- Related: [ITEM-174](../ITEM-174-drawer-backdrop-pointer-events.md) (the drawer backdrop that
  swallows pointer events in the browser suite)