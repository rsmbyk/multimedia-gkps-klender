# Convergence: Escape minimizes the Bible book sidebar

**Spec**: `specs/319-escape-minimizes-bible-sidebar/spec.md` (SHA `459bfed37fb82f06371d20b88f1dcb1384052d5d28f7dd011cd3cc63574f4c22`)
**Date**: 2026-12-29
**Pass**: 1
**Verdict**: Converged — no gaps; no pass 2 needed.

## Traceability

| Row | Evidence | Result |
| --- | --- | --- |
| AC1 / FR-001 / SC-001 — Alkitab open + book row → mini/open/rail | `static/web/reading.js:2751-2770` panel branch (`miniPanel()` when `activeSection === 'alkitab' && nav === 'open'`); `test_escape_minimizes_the_bible_book_sidebar` passes | pass |
| AC2 / FR-002 / SC-003 — Alkitab mini + mini row → closed/open/rail | same branch (`closePanel()` from `mini`); `test_escape_closes_a_minimized_bible_sidebar` passes | pass |
| AC3 / FR-001 edge — book-index page → mini/open | same branch, page-state-independent; `test_escape_minimizes_the_bible_book_index` passes | pass |
| AC4 / FR-004 / SC-002 — empty filter → mini/open; text clears and closes nothing | filter keydown handlers + document branch; `test_escape_with_an_empty_bible_filter_minimizes` and `test_escape_with_a_filter_clears_it_first` pass | pass |
| AC5 / FR-003 / SC-004 — Kidung/Tata Ibadah open → closed/open | same branch (else `closePanel()`); `test_escape_closes_the_first_list_and_leaves_contents_open` passes | pass |
| AC6 / FR-005 — contents row → only contents closes | `sidebar === 'chapters'` branch, unchanged; `test_escape_closes_only_the_focused_sidebar` passes | pass |
| AC7 / FR-006 / SC-005 — stage/body/rail → nothing | `focusedSidebar()` returns null; `test_escape_does_nothing_when_focus_is_in_the_stage` passes; the preview inspection covers the rail/body states | pass |
| AC8 / FR-007 — open dialog owns Escape | `dialog[open]` guard first; `test_escape_inside_the_modal_does_not_also_close_the_sidebar` passes; the preview inspection covers the dialog | pass |
| AC9 / FR-008 / SC-006 — ≤1272px whole stack | `mqOverlay` branch, unchanged; `test_escape_closes_the_stack` passes; the preview inspection covers the narrow stack | pass |
| Search-rail consequence — first Escape `mini`, second `closed`, rail current after the second | updated `test_search_icon_exclusive_to_closed_sidebars` (`tests/e2e/test_reading.py`) passes | pass |
| Preview states / no visual change | `preview/probe.py` 9/9; no CSS/template/endpoint changes; the mini state is the existing one | pass |

## Regression scope

- `tests.e2e.test_drawer_shell` + `tests.e2e.test_reading.ReadingE2ETests.test_search_icon_exclusive_to_closed_sidebars`: 44 passed.
- Preview probe: 9/9. `manage.py check` clean; `makemigrations --check --dry-run` reports no changes.
- The full suite is deferred to the push step per the owner's preference; the known pre-existing
  red tests on unmodified `develop` are collected on the board and are not this slice.

## Gaps

None. No remediation and no pass 2.

## Counts

The traceability table has 11 rows: 10 test rows (the AC4 row carries two tests, empty and
text) + 1 inspection row. The 11 test cases are the four new cases, the six confirmed
regressions, and the search-rail update. The pre-implementation analysis recorded 12/11/1;
the actual table is 11/10/1 rows, 11 test cases. The converge uses the table; the
analysis's 12 was a miscount.

## History

- **2026-12-29** pass 1: Converged. Type: assessment. Stop: no gaps; Fold allowed. Count
  correction: 11 rows (10 test + 1 inspection), 11 test cases.