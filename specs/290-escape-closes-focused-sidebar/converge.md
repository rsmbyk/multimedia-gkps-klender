# Convergence: Escape closes the focused sidebar

**Spec**: `specs/290-escape-closes-focused-sidebar/spec.md` (SHA `f1bd250f75c0b69003b2a8a3dce80806b246880e14b41e1febe01c0c4ea1a3af`)
**Date**: 2026-12-14
**Pass**: 1
**Verdict**: Converged — no gaps; no pass 2 needed.

## Traceability

| Row | Evidence | Result |
| --- | --- | --- |
| AC1 / FR-001 / SC-001 — contents focused → contents closes, first stays, focus rail | `static/web/reading.js:2303-2337` chapters branch (`closeChapters(false)` + `panelOwner().focus()`); `tests/e2e/test_drawer_shell.py` `test_escape_closes_only_the_focused_sidebar` passes | pass |
| AC2 / FR-002 / SC-002 — first list focused → first closes, contents stays, focus rail | same handler panel branch (`closePanel()` + `panelOwner().focus()`); `test_escape_closes_the_first_list_and_leaves_contents_open` passes | pass |
| AC3 / FR-003 / SC-003 — stage/body/rail → nothing closes | no branch calls when focus is outside both lists; `test_escape_does_nothing_when_focus_is_in_the_stage` passes; rail/body in the preview inspection | pass |
| AC4 / FR-004 — filter text clears and closes nothing; empty filter closes its list | `static/web/reading.js:951-958` and `:1003-1011`: text branch clears + stops; empty branch delegates to the document handler; `test_escape_with_a_filter_clears_it_first` passes | pass |
| AC5 / FR-005 — an open dialog owns Escape | `dialog[open]` guard is first in the handler; `test_escape_inside_the_modal_does_not_also_close_the_sidebar` passes | pass |
| AC6 / FR-006 / SC-004 — below 1272px whole stack | `mqOverlay` branch keeps `closeAllPanels()` + `closeRail()` + `panelOwner().focus()`; existing `test_escape_closes_the_stack` (1024px) passes unchanged | pass |
| AC7 / FR-007 — rail tile → nothing closes, one target per Escape | focus in `.rail` is outside both lists, so no branch runs; the preview inspection covers the rail/body states and the tooltip edge case | pass |
| Preview states (left/right/stage/body/filter/today) | `preview/index.html` specimen: 9/9 checks | pass |

## Regression scope

- `tests.e2e.test_drawer_shell` (32) + `test_editor.EditorE2ETests.test_escape_inside_the_modal_does_not_also_close_the_sidebar`: 33 passed.
- `test_reading`, `test_tatib_escape_leave_guard`, `test_modal_keyboard`, `test_picker_menu_scrollbar_edge`: 8 failures (7 FAIL + 1 ERROR) reproduce on unmodified `develop` (`scratch/develop_baseline.txt`): none involve Escape — theme/hover colour, a dropdown focus, a picker width, and one error. Pre-existing; not this slice.

## Gaps

None. No remediation and no pass 2.

## History

- **2026-12-14** pass 1: Converged. Type: assessment. Stop: no gaps; Fold allowed.