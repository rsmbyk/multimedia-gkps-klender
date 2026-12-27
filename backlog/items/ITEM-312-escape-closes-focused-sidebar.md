---
id: ITEM-312
status: done
title: 'Escape closes only the sidebar that has keyboard focus'
type: fix
priority: P2
effort: S
created: 2026-12-14
updated: 2026-12-14
spec: specs/290-escape-closes-focused-sidebar
branch: feat/290-escape-closes-focused-sidebar
pr: 740
issue: 962
closed_at: 2026-12-14
closed_reason: merged into develop via #740
bump: patch
release_version: 1.52.0
---

# ITEM-312: Escape closes only the sidebar that has keyboard focus

## Summary

On a reading page, Escape currently closes every open sidebar level at once. The operator can
tab into one sidebar while the other is also open, so Escape discards the one they are not in.
The request: Escape should close only the sidebar that currently holds keyboard focus — the one
navigated with Tab.

## Notes

- Above 1272px the sidebars are columns (`#panel`, `#chapters`) plus the rail section strip; below
  1272px they are drawers over the page (spec 138 / reading R14, which says Escape closes the whole
  stack there). The new rule needs a width boundary or the phone drawer loses its one-layer behaviour.
- Measured on the live build at 1440×900, `/tatib/100/`: with both lists open, ESC while focus is in
  the first list or the contents list closes both (`nav=closed, ch=closed`) and focuses the section
  rail tile. ESC with focus in the stage was not cleanly measurable once the rail tooltip swallowed
  the key; the target is to make the focused-sidebar rule explicit.
- Spec 276 made each list one Tab stop, so "the sidebar you are in" is now a real, observable state.

## Acceptance sketch

- Both lists open, ring on a contents row, ESC → contents closed, first list still open, focus on
  the first list's rail tile.
- Both lists open, ring on a first-list row, ESC → first list closed (and the contents list with it,
  if the owner agrees it belongs to that sidebar), focus on the rail tile.
- Ring in the stage, ESC → nothing closes.
- At 1024px, ESC with the drawer stack open → whole stack closes (unchanged).

## Links

- Spec: `specs/290-escape-closes-focused-sidebar/`
- Related: spec 138 (R14, whole stack below 1272px), spec 276 (keyboard stops), `static/web/reading.js`