---
id: ITEM-310
status: done
title: 'Note entry heading icon overlaps its text on the reading page'
type: fix
priority: P1
effort: S
created: 2026-12-13
updated: 2026-12-13
spec: specs/289-note-heading-icon-overlap
branch: fix/289-note-heading-icon-overlap
pr: 737
issue: 736
closed_at: 2026-12-13
closed_reason: merged into develop via #737
bump: patch
release_version: 1.52.0
---

# ITEM-310: Note entry heading icon overlaps its text on the reading page

## Summary

On the Tata Ibadah reading page, a note entry's folded-page kind icon paints
over the first letters of its heading text ("aca|ra khusus" in the owner's
screenshot). The icon is absolutely positioned at left 24px and scripture/song
items reserve a 64px left column for it; the note item carries neither the
modifier class nor the padding (spec 287 added the icon include without the
item class).

## Notes

- Owner report 2026-12-13 with screenshot (`/tatib/336/`): icon and text
  overlap in the reading stage heading, first item.
- Root cause read in code: `.entry__kind-icon` is `position:absolute;
  left:24px` (`components.css`), and only `.tatib__item--scripture` /
  `.tatib__item--song` reserve `padding-left: 64px` (60px at ≤520px).
  `tatib.html` gives a note item no modifier class, and the Generate dialog's
  fixed rows (`padding-left: 24px`) have the same exposure for a note row.
- Spec number 289: 288 is claimed by the `feat/288-next-screen-cue` branch.

## Acceptance sketch

- Given a note as a stage item, when the reading page renders, then the icon
  sits wholly left of the heading text with the same 64px column scripture
  and song headings use (60px at narrow widths).
- Given a note row in the Generate dialog's fixed rows, then its heading text
  likewise starts clear of the icon.
- Given scripture, song, media and text items, then their geometry is
  unchanged.

## Links

- Spec: [289](../../specs/289-note-heading-icon-overlap/spec.md)
- Related items: ITEM-309 (the note entry itself, spec 287)
