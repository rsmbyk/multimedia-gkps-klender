---
id: ITEM-292
status: done
title: 'Softer scrollbars: 3px, dim at rest, no content jump'
type: feat
priority: P2
effort: M
created: 2026-12-10
updated: 2026-12-11
spec: specs/270-softer-scrollbars/spec.md
branch: feat/270-softer-scrollbars
pr: 698
issue: 699
closed_at: 2026-12-11
closed_reason: merged into develop (PR #698)
bump: patch
release_version: 1.52.0
---

# ITEM-292: Softer scrollbars: 3px, dim at rest, no content jump

## Summary

Every scrollbar in the app is today's 5px bar, and on classic-scrollbar browsers its lane appears
only when content overflows — so the content box jumps sideways by 5px at that moment. Make the
shared bar softer: 3px everywhere, a dimmer thumb at rest that brightens on hover and while its
pane scrolls, and — on panes with padding to borrow — a lane that floats over that padding so the
content box never moves. Edge-to-edge panes keep a 3px lane-only-when-overflowing.

## Notes

- The owner picked the hybrid over a hand-rolled JS overlay scrollbar after the risk was priced
  (21+ surfaces, dynamic swaps, a missed surface would have no visible bar) and over always
  reserving a lane (every scroller narrower even when nothing overflows).
- Chromium facts measured for this slice: `overflow: overlay` was removed in Chrome 114 (CSS
  cannot force a floating bar on Windows/Linux); Blink swaps thumb colour/opacity instantly, so
  dim↔bright is a tone change, never a fade; a capture-phase `scroll` listener on `document`
  hears every pane's scroll, so one delegated listener serves dynamically swapped panels.
- The float-over-padding pattern already shipped in specs 152 (Transfers) and 244 (picker
  menus); this slice extends the same seating to the other padded scrollers and thins the
  already-floated ones from 5px to 3px.
- Deliberately hidden bars stay hidden: mini sidebar, chapter rail, bait strip, edit toasts.

## Acceptance sketch

- Everywhere the shared drawing applies, the bar is 3px, buttonless, with a transparent track.
- On a padded pane (sidebar list, editor body, chooser, dock body), a row's box is pixel-identical
  whether the content fits or overflows; on edge-to-edge panes the jump is 3px, not 5px.
- At rest the thumb is dimmer than today's resting tone in both themes; hovering the thumb or
  scrolling the pane brightens it to today's hover tone; it dims again ~1s after scrolling stops.
- Picker menus and the Transfers dialog keep their spec 244/152 edge seating and row boxes.

## Links

- Spec: [270 — Softer scrollbars](../../specs/270-softer-scrollbars/spec.md)
- Related items: ITEM-259 (picker scrollbar edge), ITEM-251 (song modal scrollbar)
