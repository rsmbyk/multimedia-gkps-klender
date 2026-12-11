# Convergence: Open the book filter on a new passage

**Spec**: `specs/272-open-book-filter-on-new-passage/spec.md` — Accepted at gate 1 (2026-12-11).
**Plan**: `plan.md` · **Tasks**: `tasks.md` · **Code**: `static/web/entries.js` · **Tests**: `tests/e2e/test_entry_pickers.py`
**Assessed**: the present code, spec, plan and tasks against each other (SDD-21: not a diff, not git history).

## Pass history

- **Pass 1** (before this converge): the analysis found A1 MED (the E2E's hard 66 vs the one-book fixture), A2 LOW (spec said "any text selected", code focuses only), A3 LOW (the pre-existing 1200×900 filter test hits the known drawer backdrop, ITEM-174). The analysis's mechanical fixes were applied: the 66 count removed and the input-empty assertion kept; SC-001 now names the probe for 66/grouped; FR-001/AC1 now say focus + empty query.
- **Pass 2** (this converge): re-read the spec, plan, tasks, code and tests; re-ran the four new tests with the code (4 passed) and with `static/web/entries.js` stashed (new/outside/320 failed, edit passed — the red/green demonstration). The spec/plan traceability rows resolve to the files/tests; the fold is applied; the checklist is answered. No new findings.

## Checks

| Row | Check | Result |
| --- | --- | --- |
| FR-001 / US1 / SC-001 | new form: menu visible, Book focused, empty query, hidden values empty, Matius visible; no menu click | pass — `test_new_passage_opens_with_the_book_filter_open`; probe new (66/grouped) |
| FR-002 | full unfiltered list, grouped by Testament, active translation | pass — probe new (66, grouped); the E2E fixture has one book, so the full list is the probe's |
| FR-003 / US2 / SC-002 | edit: menu hidden, input not focused, stored book/hidden values | pass — `test_edit_passage_leaves_the_book_filter_closed`; probe edit (Bilangan/70/1/1) |
| FR-004 / SC-003 | Escape/outside: menu hidden, one dialog, values unchanged | pass — new test (Escape) + `test_outside_click_closes_only_the_book_menu`; manual outside click |
| FR-005 | open changes no value/no cascade; choose still sets ids and loads the chapter | pass — new test (values empty at open/after Escape); probe chosen (67/1/1) after choosing; manual choose |
| FR-006 | viewport cap/flip/one open | pass — 320 test (inside viewport); flip/manual; spec 238's single-open |
| Plan exit checks | requirement/entity/interface/decision provenance/constitution/zero unknowns/verification split | pass — `plan.md` §Plan exit checks; quickstart is runnable |
| Checklist | CHK001–CHK010 | pass — all checked with evidence |
| Fold | reading.md R59 + header/slices | pass — new/edit scenarios, parenthetical, `last folded` 2026-12-10, slice prepended |
| Pre-existing backdrop (ITEM-174) | the 1200×900 filter test error | not a gap — known/out of scope; the four new tests use 1440 and pass |

## Open findings

none.

## Outcome

**Converged.** The present code matches the spec's FR-001…FR-006, SC-001…SC-003 and the plan's traceability; the four new tests are green with the code and red without it (the edit test is green either way); the fold and checklist are applied. The spec is Accepted at gate 1 (2026-12-11); the commit/PR is the owner's gate (not done here).

**Not claimed**: the full `test_entry_pickers` class is not green on this machine — the pre-existing filter test's 1200×900 backdrop error (ITEM-174) is a known environment issue, and the full suite is deferred to the push step per the owner's standing preference.