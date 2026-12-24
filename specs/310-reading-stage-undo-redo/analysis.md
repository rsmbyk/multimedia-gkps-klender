# Analysis: Undo and redo on the open service and song reading stage

**Spec**: `specs/310-reading-stage-undo-redo/spec.md`
**Plan**: `specs/310-reading-stage-undo-redo/plan.md`
**Tasks**: `specs/310-reading-stage-undo-redo/tasks.md`

Metrics — artifacts read (sha256, first 16): spec `bd61a55ab171911a` · plan
`a0751507fc6cfeb6` · research `0ff454b4d8c63a7c` · data-model
`ec7707f66ee048c0` · contracts `337bc70cfd9ec0f0` · quickstart
`26cd500b62a3c100` · tasks `5254bc6707c683f2` (after the mechanical delta
below) · checklist `673eddf8394f8aed` · preview `53928d3ea0b67e48`.
Requirements: FR 10 · SC 4 · acceptance scenarios 11 (US1×5, US2×3, US3×3) ·
traceability rows 18 · tasks 27.

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A1 | MEDIUM | risk | `research.md` D2 | Verse-delete undo is two writes (create, then reorder-splice); a failure between them leaves an appended verse with the pointer unmoved — honest but visible. | **Accept for gate 2.** Owner decides; cost of leaving it is a manually deletable stray verse in a rare double-failure. Fixing it means a server restore verb, rejected in D2/D4's no-new-endpoint decision. |
| A2 | MEDIUM | risk | `research.md` D4 | Choice-group undo replays N creates; first failure stops mid-group with a partial choice on stage (pointer unmoved). | **Accept for gate 2.** Same trade as A1; the group is fully deletable by hand afterwards. |
| A3 | LOW | risk | `research.md` D2/R2, `tasks.md` T012 | Screen-breaks undo needs fresh signatures from the stage preview fragment; if they cannot be read there, replay always refuses cleanly (FR-008) instead of working. | **Accept.** T012 carries a stop-and-replan condition; no guard is weakened. |
| A4 | LOW | consistency | `spec.md` US3, `research.md` D8 | On the nothing-open stage `.read__head` is not rendered, so no cluster can paint — consistent with D5 (deleting the open record clears history), but the spec never says so in one line. | **Accept.** Behaviour is already forced by FR-001+FR-009; Converge folds it into the capability text if the E2E shows otherwise. |

No CRITICAL findings. Nothing was fixed silently below HIGH: the three
task-text gaps were mechanical (missing scenario clauses for requirements
already traced in `plan.md`), applied and recorded under Applied mechanically.

## Coverage

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| FR-001 | ✅ | ✅ | T004 identity clearing, T023/T024 lifetime E2E |
| FR-002 | ✅ | ✅ | T003 rejected-save unit case (delta below) |
| FR-003 | ✅ | ✅ | T005–T018 per-kind undo E2E + replay tasks |
| FR-004 | ✅ | ✅ | T003 truncation unit, T005 redo + kill-redo E2E |
| FR-005 | ✅ | ✅ | T004 markup/render, T021 label/state E2E |
| FR-006 | ✅ | ✅ | T021/T022 badge E2E + observer |
| FR-007 | ✅ | ✅ | T004 component, T021 position assertions (1440/390 in T005 setup) |
| FR-008 | ✅ | ✅ | T005 forced-409 leg (delta below), T011 refusal leg |
| FR-009 | ✅ | ✅ | T023 Bible leg |
| FR-010 | ✅ | ✅ | T025 absence assertion |
| SC-001 | ✅ | ✅ | per-kind E2E tasks T005/T007/T009/T011/T013/T017/T019 |
| SC-002 | ✅ | ✅ | T003 rest-state unit, T021 layout/Tab legs (delta below) |
| SC-003 | ✅ | ✅ | T023/T024 |
| SC-004 | ✅ | ✅ | T021/T022 |
| US1/AC1–AC5 | ✅ | ✅ | T005–T016 |
| US2/AC1–AC3 | ✅ | ✅ | T017–T020 |
| US3/AC1–AC3 | ✅ | ✅ | T021–T024 |
| UI/UX inspection row | ✅ | ✅ | T027 |

**Coverage**: 100% · **CRITICAL**: 0 · **HIGH/MED/LOW**: 0/2/2

## Applied mechanically

Delta applied to `tasks.md` before this analysis was finalised (re-run after):

- T003 gained the FR-002 rejected-save clause the plan's traceability already
  promised (`test_rejected_save_records_nothing` had no task text).
- T005 gained the FR-008 forced-409 scenario the plan row names
  (`test_failed_undo_keeps_pointer_and_state` had no task text).
- T021 gained SC-002's with-history Tab-order leg (the plan row promised a
  tab-order assertion; the task only covered the at-rest stop).

Terminology scanned across spec/plan/tasks/research/data-model: `cluster`,
`history entry`, `pointer`, `stage save` used consistently; canonical terms
(Service order/Tata Ibadah, Song, Verse) per `docs/GLOSSARY.md`; no duplicate
FR/SC/US ids; every path cited exists in the worktree (save sites verified in
research provenance). No stale ids found.

## Escalated

- A1/A2 are the owner's to accept or fix at gate 2 (intent: how much partial
  state a failed multi-write undo may leave). Recommendations and costs are in
  the Findings table; nothing else awaited a decision.

## History

- 2026-12-24 — Run 1: coverage 100%, 0 CRITICAL, 0 HIGH, 2 MEDIUM (A1, A2),
  2 LOW (A3, A4); mechanical delta of 3 task clauses applied before finalising.
  Gate 2 may open.
