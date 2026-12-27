---
id: ITEM-300
status: done
title: 'A dock item click keeps the words hidden'
type: fix
priority: P1
effort: S
created: 2026-12-11
updated: 2026-12-11
spec: specs/275-dock-item-click-keeps-hidden/spec.md
branch: fix/275-dock-item-click-keeps-hidden
pr: 707
issue: 706
closed_at: 2026-12-11
closed_reason: merged into develop (PR #707)
bump: patch
release_version: 1.52.0
---

# ITEM-300: A dock item click keeps the words hidden

## Summary

In the OBS dock, clicking a screen row inside an entry (or the sticky Next band, which is an item
click in dock R15) always writes the display state with the words shown. When the operator has
hidden the words with the eye button, the click flashes the clicked screen onto the projector and
overlay until the eye is pressed again. The click should move the screen and keep the shown/hidden
state exactly as the eye last left it.

## Notes

- The eye button is `blankBtn` in `obs_dock.html`; its pressed state is `!on` in the browser-local
  display state (`web/display.js`), and the projector and overlay paint from that flag.
- Today both item-click paths call `projectScreen()`, whose verbs (`screen()`/`show()`) always
  write `on: true`. `stepGoto()` and `flip()` already preserve `on`; only the service-screen move
  forces it.
- Owner scope answer: item clicks only (screen row + Next band). When nothing is on air yet, an
  item click still starts the display with words shown, as today. Transport buttons, arrow keys,
  Home/End and bait chips keep today's behaviour.

## Acceptance sketch

- Service on air with words hidden; click a screen row inside another entry: that screen is the
  live one (state `screen` moved, row marked, list centred/following as today) and `on` stays
  false — the eye stays pressed and no surface flashes the words.
- Same with words shown: `on` stays true, as today.
- Click an item with nothing on air: the service goes on air with words shown, as today.
- A second dock tab and the projector honour the preserved flag from the broadcast, not a
  hard-coded shown.

## Links

- Spec: [275 — Dock item click keeps hidden words](../../specs/275-dock-item-click-keeps-hidden/spec.md)
- Related items: ITEM-282 (polls paused; same surfaces, retracted)
