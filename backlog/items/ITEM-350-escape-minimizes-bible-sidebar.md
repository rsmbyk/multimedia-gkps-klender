---
id: ITEM-350
status: done
title: 'Escape minimizes the Bible book sidebar'
type: fix
priority: P2
effort: S
created: 2026-12-28
updated: 2026-12-29
spec: 319-escape-minimizes-bible-sidebar
branch: fix/319-escape-minimizes-bible-sidebar
pr: #1022
issue: 1021
closed_at: 2026-12-29
closed_reason: merged into develop via #1022
bump: patch
release_version:
---

# ITEM-350: Escape minimizes the Bible book sidebar

## Summary

The Bible book sidebar has three states (`open` → `mini` → `closed`) and a visible collapse
control that maps `open` → `mini`, but the document-level Escape handler sends the first list
straight to `closed`. Pressing Escape on the book list should minimize it (`data-nav=mini`)
and leave the chapter list open, instead of closing the sidebar. Kidung/Tata Ibadah first
lists, the contents list, and the ≤1272px drawer stack stay as they are.

## Notes

- The mini state is the existing spec 090 / `reading/R98` state; there is no visual change.
- The intended change is one branch in the document Escape handler in `static/web/reading.js`;
  no CSS, template or endpoint changes.
- From `mini`, Escape closes (`data-nav=closed`), owner-confirmed 2026-12-29.
- An earlier draft of this same change (spec 318 / ITEM-349, on an old branch) was set aside
  for not following the process. It is not merged and its artifacts are not carried into this
  redo.
- The owner asked for the behavior, not a new mini control; the existing collapse chevron
  remains the visual control.
- Gate 2 accepted 2026-12-29 (checklist ticked); implementation started.

## Acceptance sketch

- At 1440 × 900 on a Bible chapter page, a focused book row with the list `open`: one Escape
  → `data-nav=mini`, `data-ch=open`, focus = Alkitab rail tile.
- The empty book filter focused: one Escape → `data-nav=mini`, `data-ch=open`.
- The book filter with text: one Escape clears it, nothing minimizes or closes.
- From `mini`: one Escape → `closed`, `data-ch=open`.
- Kidung/Tata Ibadah first list: one Escape → `closed`, contents stays open.
- Contents list focused: one Escape → contents `closed`, first list stays `open`.
- Stage/body/rail focused: nothing closes.
- ≤1272px drawer stack: one Escape closes the whole stack.

## Links

- Spec: specs/319-escape-minimizes-bible-sidebar/spec.md
- Related items: ITEM-348 (spec 317, mini tile alignment — the same mini-state surface)