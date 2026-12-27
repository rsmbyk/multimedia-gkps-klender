---
id: ITEM-144
status: done
title: 'Five date-picker E2E tests fail when the nearest Sunday falls in the next month'
type: fix
priority: P1
effort: S
created: 2026-10-26
updated: 2026-12-25
spec:
branch: fix/144-date-picker-month-boundary
pr: 997
issue: 902
closed_at: 2026-12-25
closed_reason: merged into develop (PR #997)
bump: none
release_version: 1.53.0
---

# ITEM-144: Five date-picker E2E tests fail when the nearest Sunday falls in the next month

## Summary

`EditorE2ETests._fill` reaches a date by clicking the calendar's next/prev control the number of months
between **today** and the target, assuming the calendar opens on today's month. The Tata Ibadah form's
picker opens on the date it defaults to — the nearest Sunday — so when that Sunday is in the following
month the extra click lands a month too far and `[data-date="<value>"]` is not rendered.

## Notes

- **2026-12-19 — spec 307 evidence:** date-picker cases were re-aimed at spec 167 R34 (clear
  control absent for a normal service, forced clear refused) and settled before geometry reads;
  `tests.e2e.test_editor` ran 48/48 OK. Proposed for owner closure at slice review; status left
  as-is per BRD-11.

- Reproduced today (Monday 2026-10-26, nearest Sunday 2026-11-01) on both this branch and `develop`
  `4de3b3b1`, same command, database and browser: identical five errors. It is a test-side flaw, not a
  product regression, and it only surfaces on the days when the default Sunday crosses a month boundary.
- Failing tests, all in `tests/e2e/test_editor.py::EditorE2ETests`:
  `test_add_empty_active_tatib`, `test_sidebar_save_restores_focus_to_the_matching_kind_row`,
  `test_tatib_date_picker_selects_clears_and_supports_keyboard`,
  `test_tatib_date_picker_submits_iso_date`, `test_tatib_date_picker_survives_validation_rerender`.
- `_fill` steps from `date.today()`, while `static/web/date-picker.js` opens on
  `addDays(today, (7 - today.getDay()) % 7)` whenever the field has no value.
- **Fixed (2026-12-25):** `_fill` now steps from the month the calendar actually shows (the first
  `[data-date]` cell), and the two tests that used `[data-date-today]` first call `_show_month` to
  bring the view to today's month. The five tests pin the clock to Monday 2026-10-26 (nearest
  Sunday 2026-11-01, in the next month), so the run no longer depends on the calendar day.
  Verified: the five tests pass and `tests.e2e.test_editor` ran 48/48 OK.

## Acceptance sketch

- The helper steps from the month the calendar actually opened on, or sets the field directly instead of
  walking the grid. → Met: `_fill` reads the shown month from the first `[data-date]` cell.
- The five tests pass on a Monday whose nearest Sunday is in the next month, pinned either way so the run
  does not depend on the calendar day. → Met: pinned to Monday 2026-10-26; 5/5 pass, 48/48 `test_editor` OK.

## Links

- Spec: —
- Related items: ITEM-018, ITEM-022, ITEM-024 (the Tata Ibadah date picker)
