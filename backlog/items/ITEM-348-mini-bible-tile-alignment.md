---
id: ITEM-348
status: done
title: 'Mini Bible book and chapter tiles sit 3px out of register'
type: fix
priority: P2
effort: S
created: 2026-12-28
updated: 2026-12-28
spec: specs/317-mini-bible-tile-alignment
branch: fix/317-mini-bible-tile-alignment
pr: 1017
issue: 1016
closed_at: 2026-12-28
closed_reason: merged into develop via #1017
bump: patch
release_version:
---

# ITEM-348: Mini Bible book and chapter tiles sit 3px out of register

## Summary

With the Bible book panel mini and the chapter rail open, same-height
(44px) tiles in the two columns are offset by 3px at rest: every chapter
number sits 3px below the book abbreviation beside it. The chapter list
reserves 3px at its top for the first row's focus ring (spec 223,
`reading/R52`); the mini book list reserves nothing. Align the mini book
list by the same 3px instead of removing the chapter reserve.

## Notes

- Owner screenshot (2026-12-28): chapter rows visibly lower than book
  rows from the first pair down. Owner instruction: proceed with the
  alignment (mini book list gains the 3px; `reading/R52` reserve stays).
- Measured in Chromium against the real stylesheet: first book tile top
  80px, first chapter tile top 83px, both tiles 44×44px, both pitches
  60px, at rest with no scroll chevrons shown.
- The one-off 62px pitch at the testament seam is out of scope;
  alignment is judged at rest (both scrollports at top).

## Acceptance sketch

- At rest, mini book and chapter tile tops coincide (delta 0px, was
  3px) at desktop widths, in both themes.
- Tile size (44px; 40px token at ≤560px) and 60px pitch unchanged.
- `reading/R52` untouched: the second-level list keeps its 3px top
  reserve and the first row's focus ring still paints in full.
- Expanded book list and the ≤720px phone chapter grid unchanged.

## Links

- Spec: specs/317-mini-bible-tile-alignment/spec.md
- Related items: ITEM-252 (spec 237, sidebar mark centring — the same
  measured-geometry slice shape)
