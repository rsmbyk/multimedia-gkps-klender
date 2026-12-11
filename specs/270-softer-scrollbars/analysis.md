# Analysis: Softer scrollbars

**Spec**: `specs/270-softer-scrollbars/spec.md`
**Plan**: `specs/270-softer-scrollbars/plan.md`
**Tasks**: `specs/270-softer-scrollbars/tasks.md`

**Date**: 2026-12-10
**Artifact SHAs (sha256, first 16)**: spec `96c699b8ebf5baf2` · plan `1847bb334e4a11a0` · tasks `5e6a96446dea0687` · research `77aeb6cc05771c76` · data-model `d59c5603ce356023` · quickstart `d199fb66e37ac41a` · checklist `b1f090ce7eb0df15`
**Metrics**: 9 FR · 6 SC · 3 user stories with 11 acceptance scenarios · 8 edge cases · 18 tasks · 27 test / 8 inspection / 0 manual rows (35 traceability rows).

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A1 | LOW | risk | `plan.md` / `tasks.md` T005 | The morph E2E samples mid-transition at ~100ms, where the fast ease is already most of the way (probed 0.581–0.613 against rest 0.788 / active 0.580); a loaded CI browser could land a sample past the active value and flake. | reported — Implement samples earlier (~60ms) and asserts strictly-between with the probed margins; test-only risk, no spec change. Cost of leaving it: a possible flaky timing assertion, not a behaviour defect. |
| A2 | LOW | risk | `spec.md` §UI/UX | The instant thumb-hover snap was probed on two panes (panel list, dock body) plus an isolated box; the other ten panes share the identical rule shape but were not hover-probed individually. | reported — same universal/sheet rule text everywhere; Converge re-reads the declarations rather than re-probing each pane. Cost: a per-pane hover surprise would surface only in manual use. |
| A3 | LOW | risk | `components.css` (via plan D004) | The morph transition is declared universally (`:root, :root *`); a future component transition of equal specificity placed later would shadow it on that element and the thumb would snap instead of morphing. No inventoried scroller carries its own `transition` today (grepped at Plan). | reported — graceful degradation (snap, today's behaviour), not breakage. Cost: a future pane could silently lose the morph until its transition rule is extended. |
| A4 | INFO | process | `checklists/requirements.md` | All 14 checklist boxes are unticked by design at gate 2; SDD-15 makes them reviewer-owned. | reported — nothing to fix; an unticked item at gate 2 is a change request, not a skip. |

## Coverage

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| FR-001 | ✅ | ✅ | T003 pins, T004 sheet/find pins, T010 projector pins |
| FR-002 | ✅ | ✅ | T003 tone pins, T005 morph E2E |
| FR-003 | ✅ | ✅ | T004 morph-wiring pin, T005 morph E2E |
| FR-004 | ✅ | ✅ | T004 per-pane gutter pin, T007 panel occupied width |
| FR-005 | ✅ | ✅ | T007 edge occupied widths |
| FR-006 | ✅ | ✅ | T008 picker/song-modal modules, T011 Transfers |
| FR-007 | ✅ | ✅ | T012 inspection + existing hidden-bar pin (T003 module run) |
| FR-008 | ✅ | ✅ | T013 diff inspection |
| FR-009 | ✅ | ✅ | T004 find/sheet pin, T010 projector-keys pins |
| SC-001 | ✅ | ✅ | T003, T004, T010 |
| SC-002 | ✅ | ✅ | T007 |
| SC-003 | ✅ | ✅ | T005 |
| SC-004 | ✅ | ✅ | T008, T011 |
| SC-005 | ✅ | ✅ | T014 targeted set (hidden pin inside T003's module) |
| SC-006 | ✅ | ✅ | T009 drag E2E |
| US1/AC1–AC4 | ✅ | ✅ | T003–T006 |
| US2/AC1–AC4 | ✅ | ✅ | T004, T007–T009 |
| US3/AC1–AC3 | ✅ | ✅ | T007, T008, T010, T011 |
| Edge — mini/chapter hidden | ✅ | ✅ | T012 |
| Edge — dynamic panels / document / dock programmatic | ✅ | ✅ | T005 (live shell), T012/T013 inspection |
| Edge — standard-properties path | ✅ | ✅ | T003 module's existing gate pins |
| Edge — reduced motion / nested / textarea | ✅ | ✅ | T012 inspection |

**Coverage**: 35/35 rows · 100% · **CRITICAL**: 0 · **HIGH/MED/LOW**: 0/0/3 (+1 INFO)

## Applied mechanically

- Reordered the SC-006 row to numeric order in the spec's Success Criteria table (presentation only; no ID or wording change), and restored SC-005's measurement cell after the reorder briefly duplicated SC-003's text into it. Both reported here as the delta, per SDD-17.
- Grepped the normative spec text for revision-3/4 leftovers (`strip`, `centred`, `3px` lane): none remain outside the historical Clarifications/Assumptions revision records, which intentionally keep the history.

## Escalated

None. A1–A3 are reported with their cost; none changes the accepted spec or needs an owner decision to open gate 2 beyond the checklist ticking itself.

## History

- **2026-12-10** — First run: zero CRITICAL, 100% coverage, three LOW risks reported for implementation care, two mechanical presentation fixes applied and recorded above.
- **2026-12-10** — Post-gate-2 mechanical correction: CHK001's stale "3px drawing" corrected to the flat 4px drawing (terminology drift the first run's grep missed because the checklist was excluded from it); tick unchanged.
