# Analysis: Open the book filter on a new passage

**Spec**: `specs/272-open-book-filter-on-new-passage/spec.md` — Accepted at gate 1 (2026-12-11).
**Code reviewed**: `static/web/entries.js` (22 changed lines), `tests/e2e/test_entry_pickers.py` (+58), the spec pack, `docs/spec/reading.md` (R59 folded), `backlog/board.md`, `backlog/items/ITEM-299-new-passage-book-filter-open.md`.
**Method**: read-only spec-vs-code and trace-to-test; state trace (new/edit/400/re-render); the four new tests with the code present and with `static/web/entries.js` stashed; the live `probe.py` (1440×900, Chromium).

## Findings

### CRITICAL
none.

### HIGH
none.

### MEDIUM
- **A1 MED — The new E2E asserted 66 options, but the E2E fixture's book list is one book.**
  - **Evidence**: the first version of `test_new_passage_opens_with_the_book_filter_open` asserted `menu.locator('[data-book]')` has 66; it failed with 1 (the test DB's active translation/fixture has one book). `preview/probe.py` on the live app reports `options 66` grouped by Testament.
  - **Disposition**: removed the hard 66 from the E2E; kept the unfiltered-query, Matius-visible and empty-hidden-value assertions; the full-list/grouping claim is the live probe's, not the fixture's. The spec SC-001 measurement now names both (E2E for the open/focus/query; probe for 66/grouped).
  - **Applied**: `specs/272-open-book-filter-on-new-passage/spec.md` (SC-001); `tests/e2e/test_entry_pickers.py` (count removed, input-empty assertion kept); `plan.md`/quickstart (probe for 66); `analysis.md`/`converge.md` (this note).

### LOW
- **A2 LOW — The spec said "with any text selected"; the code focuses but does not select.**
  - **Evidence**: spec 272 FR-001/US1 AC1 said "with any text selected"; `focusFirst()` calls `.focus()` only; the new test asserts focused, not selected.
  - **Disposition**: corrected the spec to "the Book input has focus, with an empty query so typing starts a fresh filter" (spec accepted at gate 1, 2026-12-11); no code change (the code was correct for the requirement's intent).
  - **Applied**: `specs/272-open-book-filter-on-new-passage/spec.md` (US1 AC1, FR-001); `analysis.md`/`converge.md` (this note).

- **A3 LOW — The pre-existing book-picker filter test errors at 1200×900 on the drawer backdrop (ITEM-174).**
  - **Evidence**: `test_book_picker_filter_hides_nonmatching_books_and_restores_all` errors with `#drawerBackdrop` intercepting the hover; the new four use 1440×900 and pass. The backdrop issue is recorded on develop/out of scope (ITEM-174), not caused by this slice.
  - **Disposition**: recorded as a known environment issue; not fixed; the new tests use 1440; the plan's constraints name it. The four new tests' pass is the slice's evidence; the full class is not green on this machine for that reason.
  - **Applied**: `plan.md` (constraints), `preview/README.md` (1440/ITEM-174), `analysis.md`/`converge.md` (this note).

## What changed (mechanically)

- `specs/272-open-book-filter-on-new-passage/spec.md`: US1 AC1/FR-001 wording (focus + empty query, not select); SC-001 measurement names the E2E and the live probe for 66/grouped.
- `tests/e2e/test_entry_pickers.py`: the 66 count removed; the input-empty assertion added; the new/outside/320/edit tests as designed.
- `docs/spec/reading.md`: `last folded` → 2026-12-10; `272-open-book-filter-on-new-passage` prepended to `slices`; R59 gains the new/edit initial-state sentence, two scenarios (`A new passage opens the book filter`, `Edit leaves the book filter closed`) and the slice in the parenthetical.
- `backlog/items/ITEM-299-new-passage-book-filter-open.md`: `status: speccing`; `pr/issue/closed_at/closed_reason` set to `—`; `updated` 2026-12-11.
- `backlog/board.md`: ITEM-299 moved from Backlog to the Speccing row (2026-12-11).
- `specs/272.../checklists/requirements.md`: CHK001–CHK010 checked with the evidence/answers.
- `specs/272.../preview/README.md`: live-only preview (no static snapshot), the four E2E tests, the measured states.
- Removed: `specs/272.../preview/index.html` and `build_preview.py` (the static snapshot).

## Escalated

None: the owner's intent is explicit; the fixture count is a test-environment fact, not a spec contradiction; the backdrop is a pre-existing known issue (ITEM-174), out of scope.

## Coverage

| Requirement / scenario | Verified by |
| --- | --- |
| FR-001 (new: menu open, Book focused, empty query) | `test` `test_new_passage_opens_with_the_book_filter_open`; `inspection` probe new (menu/focus/66/empty values) |
| FR-002 (full list, unfiltered, grouped) | `inspection` probe new (66, grouped); E2E Matius + empty query (the fixture has one book); manual choose/cascade |
| FR-003 (edit: hidden, not focused, stored book) | `test` `test_edit_passage_leaves_the_book_filter_closed`; `inspection` probe edit (hidden/not focused/Bilangan/70/1/1) |
| FR-004 (Escape/outside: one dialog, values unchanged) | `test` new (Escape) + `test_outside_click_closes_only_the_book_menu`; manual outside click on the live page |
| FR-005 (no value change/no cascade on open; choose still cascades) | `test` new (values empty at open/after Escape); `inspection` probe chosen (67/1/1 after choosing); manual choose |
| FR-006 (viewport cap/flip/one open) | `test` 320 within viewport; `inspection`/manual flip above; spec 238's single-open |
| SC-001 (new open, no click) | `test` new; `inspection` probe new |
| SC-002 (edit hidden/not focused) | `test` edit; `inspection` probe edit |
| SC-003 (Escape leaves dialog/values) | `test` new's Escape assertions; `manual` outside click |
| US1/AC1–AC3 | the new-passage test, probe new, manual outside/choose |
| US2/AC1–AC2 | the edit test, probe edit |
| Edge — empty service/add row | `manual` on the live app (same new form) |
| Edge — short/narrow | `test` 320; `manual` flip above |
| Edge — scripture slot add form | `inspection` the `openSlotForm → load` path; manual if a slot fixture exists |
| Scenarios (13) | each has a test/inspection/manual row above; the full-list count is the probe's |

**Verification split**: 4 test · 3 inspection · 3 manual. The full E2E class is not claimed green here: the pre-existing filter test's backdrop error (ITEM-174) is a known environment issue, and the full suite is deferred to the push step per the owner's standing preference.

## Result

No CRITICAL/HIGH; one MED (fixture count, resolved in the pack/test); two LOW (spec wording, pre-existing backdrop). The spec is Accepted at gate 1 (2026-12-11); the code/test/fold are in the worktree, uncommitted and unpushed.