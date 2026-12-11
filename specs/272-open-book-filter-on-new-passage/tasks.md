# Tasks: Open the book filter on a new passage

**Spec**: `specs/272-open-book-filter-on-new-passage/spec.md` — Accepted at gate 1 (2026-12-11).
**Branch**: `feat/272-open-book-filter-on-new-passage` · **Bump**: minor · **Status**: pack complete; gate 1 accepted 2026-12-11; owner gate for commit/PR.

| ID | Task | Status | Evidence |
| --- | --- | --- | --- |
| T001 | Research D001–D010 (client-side mode key, focus, empty query, initial-load gate, edit guard, live preview, 1440, observable assertions, R59 modified) | Done | `research.md`; Unknowns remaining 0 |
| T002 | `data-model.md` — no product entity; entry form/menu/option as client state; invariants | Done | `data-model.md` |
| T003 | `contracts/README.md` — none, with the reason | Done | `contracts/README.md` |
| T004 | `quickstart.md` — setup/run/verify; no not-yet-runnable step | Done | `quickstart.md`; the commands match the probe/run |
| T005 | `focusFirst` — focus the Book search input for a new form (hidden select is not focusable) | Done | `static/web/entries.js`; new test/probe new |
| T006 | `wireScripture` — reset the filter to empty, show the menu on a new form, after the initial load only | Done | `static/web/entries.js`; new test; probe new (66) |
| T007 | Edit guards — no open/focus/cascade on `data-entry-mode="edit"` | Done | `static/web/entries.js`; edit test; probe edit |
| T008 | E2E new/open test — menu visible, Book focused, query empty, hidden values empty, Matius visible | Done | `test_new_passage_opens_with_the_book_filter_open` passes with the code, fails stashed |
| T009 | E2E outside-click test — closes only the menu, one dialog, values unchanged | Done | `test_outside_click_closes_only_the_book_menu` passes with the code, fails stashed |
| T010 | E2E 320 viewport test — menu inside the viewport | Done | `test_narrow_viewport_caps_the_open_book_menu` passes with the code, fails stashed |
| T011 | E2E edit test — menu hidden, input not focused, stored book/values | Done | `test_edit_passage_leaves_the_book_filter_closed` passes either way |
| T012 | Red/green: stash `static/web/entries.js`, run the four, restore | Done | with the code 4 passed; stashed new/outside/320 failed, edit passed |
| T013 | Live preview + `probe.py` states; remove the static snapshot | Done | `preview/README.md` live-only; probe new/edit/chosen; `index.html`/`build_preview.py` removed |
| T014 | Fold R59 + header/slices; card `speccing`/front matter; board Speccing row; checklist CHK001–CHK010 | Done | `fold.md`; reading.md header/R59; card/board/checklist |
| T015 | Commit/PR — VERSION/changelog/card close (merge-time artifacts) | Not started — owner gate | no commit/push made; the pack is ready for the owner's commit/PR |

## Remaining / owner gate

- T015: no commit, push, PR, VERSION bump or changelog line has been made. The owner gates the commit/PR; the merge-time artifacts (VERSION bump, changelog line, card `In review`/`Done`, board move) happen there, not in this pack.
- The full E2E class is not claimed green: the pre-existing filter test's 1200×900 backdrop error (ITEM-174) is a known environment issue; the four new tests pass at 1440. The full suite is deferred to the push step per the owner's standing preference.