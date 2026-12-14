# Tasks: Escape closes the focused sidebar

**Spec**: `specs/290-escape-closes-focused-sidebar/spec.md`
**Plan**: `specs/290-escape-closes-focused-sidebar/plan.md`
**Order used**: one agent, one thread — T001 → T002 → T003 → T004 → T005 → T006.
`[P]` means order-independent, not concurrent.

## Setup

- [ ] T001 [P] [US1] Baseline: on the live page at 1440 × 900 with both columns open, confirm the current Escape outcomes for a contents row, a first-list row, `#read`, and a filter with/without text; run the existing 1024px `test_escape_closes_the_stack` green. Paths: `static/web/reading.js`, `tests/e2e/test_drawer_shell.py`.

## Foundational

- [ ] T002 [P] [US1] Write the four new E2E cases, red before the fix: contents focused → contents closes, first stays, focus rail; first list focused → first closes, contents stays, focus rail; stage focused → nothing closes; filter with text clears and closes nothing, empty filter closes its list. Paths: `tests/e2e/test_drawer_shell.py`.

## Implementation

- [ ] T003 [P] [US1] Implement the focus-derived Escape branch in the document `keydown` handler (above 1272px: chapters → `closeChapters(false)` + `panelOwner().focus()`; panel → `closePanel()` + `panelOwner().focus()`; otherwise return; below 1272px unchanged), and make the two filter handlers stop propagating in the empty case so the document handler closes the list that holds the filter. Paths: `static/web/reading.js`.

## Converge

- [ ] T004 [P] [US1] Run the four new cases, the existing 1024px case, and the existing modal Escape cases in `tests/e2e/test_editor.py`; fix until green. Paths: `tests/e2e/test_drawer_shell.py`, `tests/e2e/test_editor.py`.

## Polish

- [ ] T005 [P] [US1] Inspect the preview specimen's four states and the rail/body/tooltip edge cases; record any deviation as a task, not a silent fix. Paths: `specs/290-escape-closes-focused-sidebar/preview/index.html`.
- [ ] T006 [P] [US1] Fold: add `reading/R20` to `docs/spec/reading.md`, move `ITEM-312` to Done in the delivery PR, apply the `patch` bump and changelog line, and make the delivery commit with the green suite. Paths: `docs/spec/reading.md`, `backlog/board.md`, `backlog/items/ITEM-312-escape-closes-focused-sidebar.md`, `VERSION`, `CHANGELOG.md`.