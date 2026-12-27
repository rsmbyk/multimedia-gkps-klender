---
id: ITEM-299
status: done
title: 'The new passage modal opens with the Bible book filter open'
type: feat
priority: P2
effort: S
created: 2026-12-10
updated: 2026-12-11
spec: specs/272-open-book-filter-on-new-passage/spec.md
branch: feat/272-open-book-filter-on-new-passage
pr: 702
issue: 701
closed_at: 2026-12-11
closed_reason: merged into develop (PR #702)
bump: minor
release_version: 1.52.0
---

# ITEM-299: The new passage modal opens with the Bible book filter open

## Summary

Opening Add Passage now leaves the Bible book filter dropdown open with the Book field focused,
so the operator can pick or type a book without a second click. Editing a passage keeps the menu
closed and the stored book in the field.

## Notes

- The book picker is the search combobox spec 238 gave the passage form; this only changes its
  initial state for a new entry.
- No server, data-model or design-token change; the menu is the existing viewport-capped popover.

## Acceptance sketch

- A new Add Passage modal shows the book list open and the Book field focused on open, with no
  click required.
- Typing in the open list filters it; choosing a book still fills the hidden values and the
  chapter/verse cascade.
- Opening an existing passage's Edit leaves the book menu hidden and the Book field unfocused.

## Links

- Spec: [272 — Open the book filter on a new passage](../../specs/272-open-book-filter-on-new-passage/spec.md)
- Related items: ITEM-253 (passage search pickers), ITEM-238/spec 238