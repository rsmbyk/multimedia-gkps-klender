# Analysis: Rail tooltip delay

**Spec**: `specs/268-rail-tooltip-delay/spec.md`
**Plan**: `specs/268-rail-tooltip-delay/plan.md`
**Tasks**: `specs/268-rail-tooltip-delay/tasks.md`

**Date**: 2026-12-06
**Artifact SHAs (sha256, first 16)**: spec `860b2a49654bcd1f` · plan `8632a23125b1b4db` · tasks `65162cf416ca646c`
**Metrics**: 5 FR · 3 SC · 2 user stories with 4 acceptance scenarios · 5 edge cases · 15 tasks · 8 test / 6 inspection / 0 manual rows.

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A1 | LOW | risk | `plan.md` | A 75 ms closed / 150 ms open pair leaves a 75 ms observation margin; a busy CI browser could read the closed state late. | reported — implement with Playwright's polling assertion at 150 ms and a single early read at 75 ms; no spec change. Cost of leaving it: a possible flaky timing test, not a behaviour defect. |
| A2 | LOW | risk | `preview/index.html` | The static preview carries a copy of the tooltip script; a later edit to `reading.js` could leave the two out of step. | reported — the preview is gate-1 evidence, not a shipped artefact; Converge compares code to the spec, not to the preview. Cost of leaving it: future readers must treat the preview as point-in-time. |
| A3 | INFO | process | `checklists/requirements.md` | All checklist boxes are unticked by design at gate 2; SDD-15 makes them reviewer-owned. | reported — nothing to fix; an unticked item would be a change request, not a skip. |

## Coverage

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| FR-001 | ✅ | ✅ | T003 write failing test, T004 change constant |
| FR-002 | ✅ | ✅ | T006 write failing test, T007 confirm shared constant |
| FR-003 | ✅ | ✅ | T005 inspection of dismissal calls |
| FR-004 | ✅ | ✅ | T009 inspection of focus and touch branches |
| FR-005 | ✅ | ✅ | T005 inspection of unchanged CSS |
| SC-001 | ✅ | ✅ | T003 |
| SC-002 | ✅ | ✅ | T006 |
| SC-003 | ✅ | ✅ | T010 unchanged baseline scenario |
| US1/AC1 | ✅ | ✅ | T003 |
| US1/AC2 | ✅ | ✅ | T003 |
| US2/AC1 | ✅ | ✅ | T006 |
| US2/AC2 | ✅ | ✅ | T008 inspection |
| Edge — touch/focus/dismiss/reduced motion | ✅ | ✅ | T009 |
| Edge — no server or template surface | ✅ | ✅ | T011 |

**Coverage**: 14/14 rows · 100% · **CRITICAL**: 0 · **HIGH/MED/LOW**: 0/0/2

## Applied mechanically

- Corrected the quickstart's baseline test name to `test_sim_codes_titles_labels_and_fallback_follow_selected_edition`, read from `tests/e2e/test_reading.py`.
- No duplicate IDs, stale paths or terminology drift found.

## Escalated

None. A1 and A2 are reported with their cost; neither changes the accepted spec or needs an owner decision to open gate 2.

## History

- **2026-12-06** — First run: zero CRITICAL, 100% coverage, two LOW risks reported and left for implementation care.
