# Analysis: dock download state, in-place list updates and the stale-screen sweep

**Spec**: `specs/323-dock-download-progress/spec.md`
**Plan**: `specs/323-dock-download-progress/plan.md`
**Tasks**: `specs/323-dock-download-progress/tasks.md`
**Date**: 2026-12-31 · **Run**: 1 (pre-gate-2)

Artifacts read (SHA-256, first 12 hex): `spec.md` 916d1ee23386 · `plan.md` fe3737e788d5 ·
`tasks.md` 17b48706d2ea · `research.md` 5b8c225e7151 · `data-model.md`, `contracts/README.md`,
`quickstart.md`, `checklists/requirements.md` (28 unticked items) as written this run.

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A1 | LOW | clarity (mechanical) | `research.md` D002, `tasks.md` T004 | The mark's `aria-label` is not exposed on a plain `<span>` with `aria-hidden` glyph only; D002 did not name the mark's role. | Applied mechanically: D002 and T004 now say the mark is `role="img"` with `aria-label` + `title`, its svg `aria-hidden`. |
| A2 | INFO | alignment | `tasks.md` T001–T002 | The two setup tasks carry no traceability row (they serve every FR). | Accepted — SDD-16 permits Setup tasks; the split counts only the traceability rows. |
| A3 | INFO | scope detail | `spec.md` FR-001, `plan.md` FR-001 note | A media entry's mark derives from the SHA of the entry's first media screen (assumption); the entry object in the island carries no SHA — the screens do (`image_sha256`, `video_sha256`, …). | Noted for Implement (T004 `markState` scans `entry.start..entry.end`); no spec change — the assumption already states it. |
| A4 | INFO | consistency | `spec.md` UI/UX "downloading uses the accent ring treatment"; `plan.md` D004 | The spec's UI/UX phrase is loose; the approved preview's ring is a conic-gradient `--progress` ring in `currentColor` (the header's own ink), no accent token. | Plan D004 pins the preview's ring as the design; the UI/UX line defers to it. No change to the accepted behaviour. |
| A5 | INFO | coverage | `spec.md` SC-005 | SC-005 is the guard run of existing modules; it has no new test function of its own. | Accepted — T041 names the modules; the traceability row lists them. |

## Coverage

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| FR-001 | ✅ | ✅ T003–T004 | mark on every media entry's header row (US1) |
| FR-002 | ✅ | ✅ T003–T010 | state from existing data; unknown ≠ not available |
| FR-003 | ✅ | ✅ T013–T014 | determinate/indeterminate progress in place |
| FR-004 | ✅ | ✅ T015–T020 | completion, retrying, failed, cancelled |
| FR-005 | ✅ | ✅ T011–T012 | auto-download every media entry; companion retries |
| FR-006 | ✅ | ✅ T014, T019–T020 | existing cadences; picker carries no mark |
| FR-007 | ✅ | ✅ T021–T026, T031–T032 | in-place reconcile, flash, enter/leave, browsing re-read, screen rows |
| FR-008 | ✅ | ✅ T023–T026, T041 | existing dock rules hold |
| FR-009 | ✅ | ✅ T021–T022 | entry key + data-screen, no new id |
| FR-010 | ✅ | ✅ T031–T032, T035–T036 | screen arrangement change reaches every surface |
| FR-011 | ✅ | ✅ T027–T028 | browsing dock applies re-read; no display write |
| FR-012 | ✅ | ✅ T033–T036 | any screen-count change sweeps all surfaces |
| FR-013 | ✅ | ✅ T035–T036 | overlay and media source paint through the decision |
| FR-014 | ✅ | ✅ T029–T030, T033 | decide lands a re-laid-out text entry on the lines' screen |
| FR-015 | ✅ | ✅ T037–T038 | reading-shell save broadcasts `update` at once |
| FR-016 | ✅ | ✅ T039–T040 | corrected screen written back to the state |
| SC-001 | ✅ | ✅ T003–T010 | mark states at rest and unknown |
| SC-002 | ✅ | ✅ T013–T014 | progress advances in place |
| SC-003 | ✅ | ✅ T011–T012 | all media entries auto-download with none live |
| SC-004 | ✅ | ✅ T021–T022 | one row updates in place and flashes |
| SC-005 | ✅ | ✅ T041 | neighbouring dock suites stay green |
| SC-006 | ✅ | ✅ T031–T032 | merge removes old row; split adds; cue count |
| SC-007 | ✅ | ✅ T027–T028 | browsing dock re-read in place |
| SC-008 | ✅ | ✅ T029–T030, T033, T035–T036 | decision landing; overlay/media source via decision |
| SC-009 | ✅ | ✅ T037–T040 | update broadcast and write-back |
| US1 (5 AC) | ✅ | ✅ T003–T010 | media entry tells whether its file is available |
| US2 (6 AC) | ✅ | ✅ T011–T020 | auto-download and progress in the row |
| US3 (7 AC) | ✅ | ✅ T021–T026 | changed service updates in place |
| US4 (11 AC) | ✅ | ✅ T027–T040 | screen arrangement change reaches every surface |
| Edge Cases (12) | ✅ | ✅ T009, T019, T025, T027, T033, T035 | each edge names its test row in `plan.md` |

**Coverage**: 100% · **CRITICAL**: 0 · **HIGH**: 0 · **MED**: 0 · **LOW**: 1 (applied) · **INFO**: 4

## Applied mechanically

- A1: `research.md` D002 and `tasks.md` T004 — the mark's `role="img"` with `aria-label` + `title`
  stated where the accessible name is designed.

## Escalated

- none — no intent-changing finding this run.

## History

- 2026-12-31 — run 1 (pre-gate-2): spec 916d1ee23386, plan fe3737e788d5, tasks 17b48706d2ea, research 5b8c225e7151 — coverage 100%, CRITICAL 0, HIGH 0, MED 0, LOW 1 (applied), INFO 4.
