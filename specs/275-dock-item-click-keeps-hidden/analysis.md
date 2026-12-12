# Analysis: Dock item click keeps hidden words

**Spec**: `specs/275-dock-item-click-keeps-hidden/spec.md`
**Plan**: `specs/275-dock-item-click-keeps-hidden/plan.md`
**Tasks**: `specs/275-dock-item-click-keeps-hidden/tasks.md`

**Date**: 2026-12-11
**Artifact SHAs (sha256, first 16)**: spec `5d8f96ba62391c93` · plan `c71462855079ec2e` · tasks `5ea70c65a779f803`
**Metrics**: 5 FR · 3 SC · 2 user stories with 6 acceptance scenarios · 4 edge cases · 16 tasks · 12 test / 2 inspection / 0 manual rows.

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A1 | LOW | risk | `tests/e2e/test_dock_item_click_keeps_hidden.py` | The projector and second-tab assertions depend on BroadcastChannel delivery, which is asynchronous; a fixed sleep could read the pre-click state. | reported — implement with a polling assertion on the stored `on` / `data-showing` until it settles, no spec change. Cost of leaving it: a flaky test, not a behaviour defect. |
| A2 | LOW | risk | `display.js` channel handler | A received `show` writes without naming `goto`, so the receiving tab keeps its held go to — pre-existing for every `show` move, unchanged by this slice (an item-click move during a go to is unreachable: the service rows are replaced, dock R3). | reported — accepted as out of scope; FR-005 keeps every non-item-click path as today. Cost of leaving it: the pre-existing receiver behaviour stands until a slice owns it. |
| A3 | INFO | process | `checklists/requirements.md` | All checklist boxes are unticked by design at gate 2; SDD-15 makes them reviewer-owned. | reported — nothing to fix; an unticked item would be a change request, not a skip. |

## Coverage

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| FR-001 | ✅ | ✅ | T003–T005 |
| FR-002 | ✅ | ✅ | T007 |
| FR-003 | ✅ | ✅ | T009, T010 |
| FR-004 | ✅ | ✅ | T003, T004, T006 |
| FR-005 | ✅ | ✅ | T010, T011 |
| SC-001 | ✅ | ✅ | T003 |
| SC-002 | ✅ | ✅ | T003, T009 |
| SC-003 | ✅ | ✅ | T011 |
| US1/AC1 | ✅ | ✅ | T003 |
| US1/AC2 | ✅ | ✅ | T003 |
| US1/AC3 | ✅ | ✅ | T007 |
| US1/AC4 | ✅ | ✅ | T008 |
| US2/AC1 | ✅ | ✅ | T009 |
| US2/AC2 | ✅ | ✅ | T010 |
| Edge — transport/keys/bait chips unchanged | ✅ | ✅ | T010, T011 |
| Edge — go to rows unchanged | ✅ | ✅ | T002 baseline suites (T011) |

**Coverage**: 16/16 rows · 100% · **CRITICAL**: 0 · **HIGH/MED/LOW**: 0/0/2

## Applied mechanically

- `spec.md` §UI/UX Motion now carries the numbers (200 ms centring, 230 ms toggle, instant
  under reduced motion) instead of "current durations", so CHK009 can be answered.
- Card `ITEM-300` now records `bump: patch`, the level Plan declares (C-BOARD-VER).
- No duplicate IDs, stale paths or terminology drift found; the named sibling suites and the
  `blankBtn`/`projectScreen` symbols were read from the current code.

## Escalated

None. A1 and A2 are reported with their cost; neither changes the accepted spec or needs an
owner decision to open gate 2.

## History

- **2026-12-11** — Run 1: 0 CRITICAL, 100% coverage (16/16), 2 LOW + 1 INFO reported; 2 mechanical fixes applied above; gate 2 may open.
