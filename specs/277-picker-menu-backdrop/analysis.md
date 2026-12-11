# Analysis: Picker menus inside the entry modal get the modal's backdrop

**Spec**: `specs/277-picker-menu-backdrop/spec.md`
**Plan**: `specs/277-picker-menu-backdrop/plan.md`
**Tasks**: `specs/277-picker-menu-backdrop/tasks.md`
**Date**: 2026-12-11
**Artifacts read** (SHA-1 of the worktree files at analysis time): spec `0d7c8571`, plan
`eec37885`, research `7f16baac`, data-model `65ac0e14`, quickstart `24acdf7b`, tasks
`e1cf6db5`, checklist `cc6889b6`, contracts/none `7675ec65`, preview/README `9d157bbd`.
**Metrics**: 6 FR · 4 SC · 9 story scenarios · 11 traceability rows · 12 tasks · 0 clarification
markers (grep-verified at Gate 1) · checklist 12 items, all unticked (reviewer-owned, SDD-15).

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A1 | LOW | evidence | `plan.md` traceability / SC-004 | The visual check is numeric — computed half (alpha half, RGB same) and before/after luminance — not a human screenshot inspection; the vision tool is unavailable in this environment. | reported — owner accepts numeric evidence at Gate 2/rev. 2 or asks for a visual check of the preview |
| A2 | LOW | coverage | `plan.md` traceability / SC-001 | The E2E covers Book and Chapter; Song, From verse and To verse are covered by the live probe (same `.editor__picker-menu` class), not by a test. | reported — owner may ask for a picker-per-menu test at Gate 2; the rule is class-scoped, so the gap is test coverage, not behaviour |
| A3 | LOW | versioning | `plan.md` Technical Context | `bump: patch` vs `minor` is a judgment call for a user-visible visual change (VER-10); the plan records patch (existing surface, no behaviour change, spec 255/274 precedent). | reported — shown at Gate 2 per C-SDD-VER; owner confirms or changes it there |

No CRITICAL findings. No HIGH findings.

## Coverage

Coverage reads Plan's traceability table (SDD-17), not a re-derivation from tasks.

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| FR-001 | ✅ | ✅ | T010/T011 (half; T003/T004 full-strength superseded) |
| FR-002 | ✅ | ✅ | T010/T011 (computed half; probe; T003/T005 superseded) |
| FR-003 | ✅ | ✅ | T010/T011 (animation/reduced-motion; T003/T005 superseded) |
| FR-004 | ✅ | ✅ | T003/T006 (dismissal/modal-stay; outside-click probe) |
| FR-005 | ✅ | ✅ | T004/T005 (scope/date-calendar boundary; diff inspection) |
| FR-006 | ✅ | ✅ | T006 (existing outside-click test; probe toggles) |
| SC-001 | ✅ | ✅ | T010/T011 (Book/Chapter half test; Song/From/To probe; T003/T005 superseded) |
| SC-002 | ✅ | ✅ | T006 (existing tests; outside-click probe) |
| SC-003 | ✅ | ✅ | T011 (reduced-motion probe; T005 superseded) |
| SC-004 | ✅ | ✅ | T011/T012 (half luminance/before-after; owner visual check; T005 full-strength superseded) |
| US1/AC1–AC4 | ✅ | ✅ | T010–T011 |
| US2/AC1–AC3 | ✅ | ✅ | T006 |
| US3/AC1–AC2 | ✅ | ✅ | T011 |

**Coverage**: 100% (6/6 FR, 4/4 SC, 9/9 scenarios) · **CRITICAL**: 0 · **HIGH**: 0 ·
**LOW**: 3.

## Applied mechanically

- None. IDs are unique and sequential, every referenced path exists in the tree
  (`components.css`, `test_entry_pickers.py`, `reading.md` R59, both spec artifacts, the preview
  README), and no duplicate or orphaned requirement was found on the first read.

## Escalated

- A1, A2 and A3 are reported above for Gate 2; none is an intent fix applied silently. A1 and A2
  change verification coverage if the owner wants more; that is a Gate 2 decision (C-SDD-TDD),
  recorded here rather than made in Analyze.

## History

- 2026-12-11 — Run 1: 0 CRITICAL, 100% coverage; A1–A3 LOW reported for Gate 2.
- 2026-12-11 — Run 2 (rev. 2, half strength): 0 CRITICAL, 100% coverage; A1–A3 LOW; the
  full-strength d1d07caa is superseded; 12 tasks (T010–T012 rev. 2); the new E2E is red with the
  full rule and green with the half rule.