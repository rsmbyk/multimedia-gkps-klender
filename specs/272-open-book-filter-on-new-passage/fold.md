# Fold: 272 open the book filter on a new passage

**Spec**: `specs/272-open-book-filter-on-new-passage/spec.md` — Accepted at gate 1 (2026-12-11).
**Folded at**: 2026-12-11.
**Fold target**: `docs/spec/reading.md` — capability `reading`, anchor `R59 — Book is a search field; chapter and verse popovers filter inside the menu` (existing ID, not renumbered).
**Rule**: SDD-23 fold; the record states what differs from the original, not a restatement.

## Delta

- **Header**: `last folded` 2026-12-06 → 2026-12-11; `272-open-book-filter-on-new-passage` prepended to `slices` (before `268-rail-tooltip-delay`).
- **R59 paragraph**: the new/edit initial state is added after "…as the song entry's Song field." — "On a new scripture form (`data-entry-mode="new"`), its book menu opens with the Book search input focused and an empty query; on edit it stays hidden and the Book input is not focused, with the stored book in the field. Opening changes no value and runs no chapter/verse cascade." The rest of R59 is unchanged.
- **R59 scenarios**: two added after `Dismissal keeps the saved value`, before R60:
  - `A new passage opens the book filter` — WHEN a new scripture entry form is loaded THEN the book menu is visible, the Book search input is focused with an empty query, and the hidden book/chapter/verse selects are empty.
  - `Edit leaves the book filter closed` — WHEN an existing passage's Edit form is loaded THEN the book menu is hidden, the Book search input is not focused, and the stored book remains.
- **R59 parenthetical**: `(spec 238; modified 2026-11-26 by 244-picker-menu-scrollbar-edge)` → `…; modified 2026-12-10 by 272-open-book-filter-on-new-passage`.
- **Anchor/ID**: R59 unchanged; no new R, no renumber, no duplicate requirement.

## Why

The slice changes an existing capability's initial state: the book picker (spec 238/R59) now opens on a new scripture form and stays closed on edit. The new/edit requirement is derived from the code/tests, not a new product entity; the fold is a `modified R59`, not a new R60. The spec's SC-001 was corrected (focus + empty query; the E2E fixture has one book, the live probe is the 66/grouped evidence), and that corrected text is what is folded.

## Evidence

- `test_new_passage_opens_with_the_book_filter_open` passes with the code (menu visible, Book focused, query empty, hidden values empty, Matius visible); with `static/web/entries.js` stashed it fails with the menu hidden.
- `test_edit_passage_leaves_the_book_filter_closed` passes with and without the code (menu hidden, input not focused, stored Mateus/hidden values).
- `test_outside_click_closes_only_the_book_menu` and `test_narrow_viewport_caps_the_open_book_menu` pass with the code and fail with the code stashed (outside/320).
- `preview/probe.py` new: `menuVisible true inputFocused true options 66`, hidden values empty; edit: `menuVisible false inputFocused false`, `Bilangan`/70/1/1; chosen: `Kejadian`/67/1/1 after a choice.
- The code diff is `static/web/entries.js` (focus/show/guards) + the four tests; no CSS/token/animation/server change.

## Consequences

- `reading/R59` now carries the new/edit initial states; spec 238/272 and the plan's traceability point to the same requirement (no contradictory duplicate).
- The spec is Accepted at gate 1 (2026-12-11); the fold is the spec pack's own record, not a merge.
- The card is `speccing`; the board row is under Speccing; the checklist is answered; the preview README is live-only and the static snapshot files are removed.
- No VERSION/changelog/card close/commit/push yet — the owner gates the commit/PR; the merge-time artifacts (VERSION bump, changelog, card Done) stay for that step.

## Check

- `grep -n 'last folded\|272-open-book-filter-on-new-passage\|A new passage opens the book filter\|Edit leaves the book filter closed' docs/spec/reading.md` → header line, R59 parenthetical, and the two scenario headings.
- `grep -c 'R59' docs/spec/reading.md` → one R59 block; no renumbered duplicate.
- `git diff --stat` → reading.md +17/−3 (header/slices/paragraph/scenarios/parenthetical), the code/tests/pack as listed.