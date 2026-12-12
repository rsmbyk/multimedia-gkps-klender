# Analysis: Day/night theme mode

**Spec**: `specs/267-daynight-theme/spec.md`
**Plan**: `specs/267-daynight-theme/plan.md`
**Tasks**: `specs/267-daynight-theme/tasks.md`

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A1 | MEDIUM | verification | `plan.md` | All 59 rows are `test`, and the 43 named functions live in three modules that do not exist yet (`tests/e2e/test_daynight_theme.py`, `multimedia/web/test_reading_position.py`) or in six not-yet-updated tests in `tests/e2e/test_reading.py`. | **Open by design**: T002/T003 create the fixtures, T020 updates the six, red/green pairs T004–T051 carry every row, T052 runs all three modules. Cost until Implement: no executable evidence for any row yet. |
| A2 | MEDIUM | TDD ordering | `tasks.md` | Four story rows share a green with an earlier story's code path, so staging their reds in their own phases would write a test after the code that satisfies it. | **Resolved mechanically**: reds grouped ahead of that green — `US3/AC4` + `US1/AC4` with `FR-004` (T014/T015), `US2/AC5` + `FR-018` (T020/T021), `US4/AC1`/`AC2`/`AC5` with `US1/AC3` (T018/T019), `US3/AC3` with `US3/AC1` (T032/T033). Recorded in the tasks header and in the Coverage table below. Cost: two story rows land in an earlier phase than their story heading. |
| A3 | LOW | chronology | `preview/`, `plan.md` | The static preview was built and approved at gate 1 before the pack was finished, so the design followed an approved artifact rather than being invented in Plan. | **Resolved**: Plan's traceability names the preview's components as its rows; `probe.py` matched at the exit gate. No cost. |
| A4 | LOW | verification | `plan.md` `SC-007` | `SC-007` names `ObsDockE2ETests::test_an_open_header_tints_at_half_the_hover_face` — a dock-module regression anchor that no red/green pair produces. | **Resolved mechanically**: T052 now names it explicitly as a run task alongside the three changed modules. Cost: one full-module run at Polish. |
| A5 | LOW | runnability | `quickstart.md` | Six commands are marked post-Tasks; the pre-Tasks set was executed at the exit gate (`manage.py check` clean, `makemigrations --check --dry-run` no changes, one theme E2E pass, `probe.py` matches). | **Open by design**: T052 runs the post-Tasks set and reports. Cost until then: the `curl` header check and the three-module run are unproven. |
| A6 | LOW | versioning | `plan.md`, `VERSION` | `origin/develop` could take this slice's `minor` number before the stamp. | **Open by design, re-checked at delivery**: T055 re-reads `origin/develop:VERSION` immediately before stamping (retake if taken). Cost of ignoring: a duplicate version number. |
| A7 | LOW | coverage spread | `plan.md` `FR-016` | `FR-016` verifies across two functions (`test_control_geometry_and_focus_ring` and `test_reduced_motion_has_no_added_transition`), which Plan's own note already states. | **Resolved**: two pairs, T044/T045 and T046/T047. No cost. |
| A8 | LOW | environment | `quickstart.md` | Slice sessions share one Postgres; a kept test database can be held by another session. | **Open by design**: T052 runs with `--noinput` and a throwaway database name as `quickstart.md` prescribes. Cost of ignoring: a flaky run. |

No CRITICAL findings. No constitution exists at the repo root, so there is no constitution finding.

## Coverage

Read from Plan's traceability table (SDD-17), not re-derived from tasks.

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| US1/AC1 | ✅ | ✅ | T016/T017 |
| US1/AC2 | ✅ | ✅ | T016/T017 |
| US1/AC3 | ✅ | ✅ | T018/T019 |
| US1/AC4 | ✅ | ✅ | T014/T015 |
| US1/AC5 | ✅ | ✅ | T008/T009 |
| US1/AC6 | ✅ | ✅ | T010/T011 |
| US1/AC7 | ✅ | ✅ | T012/T013 |
| US1/IT | ✅ | ✅ | T016/T017 |
| US2/AC1 | ✅ | ✅ | T022/T023 |
| US2/AC2 | ✅ | ✅ | T022/T023 |
| US2/AC3 | ✅ | ✅ | T024/T025 |
| US2/AC4 | ✅ | ✅ | T026/T027 |
| US2/AC5 | ✅ | ✅ | T020/T021 (grouped with `FR-018`, A2) |
| US2/AC6 | ✅ | ✅ | T028/T029 |
| US3/AC1 | ✅ | ✅ | T032/T033 |
| US3/AC2 | ✅ | ✅ | T034/T035 |
| US3/AC3 | ✅ | ✅ | T032/T033 (grouped, A2) |
| US3/AC4 | ✅ | ✅ | T014/T015 (grouped with `FR-004`, A2) |
| US3/AC5 | ✅ | ✅ | T036/T037 |
| US4/AC1 | ✅ | ✅ | T018/T019 (grouped with `US1/AC3`, A2) |
| US4/AC2 | ✅ | ✅ | T018/T019 (grouped, A2) |
| US4/AC3 | ✅ | ✅ | T040/T041 |
| US4/AC4 | ✅ | ✅ | T040/T041 |
| US4/AC5 | ✅ | ✅ | T018/T019 (grouped, A2) |
| US4/AC6 | ✅ | ✅ | T040/T041 |
| FR-001 | ✅ | ✅ | T008/T009 |
| FR-002 | ✅ | ✅ | T016/T017 |
| FR-003 | ✅ | ✅ | T010/T011 |
| FR-004 | ✅ | ✅ | T014/T015 |
| FR-005 | ✅ | ✅ | T022/T023 |
| FR-006 | ✅ | ✅ | T032/T033 |
| FR-007 | ✅ | ✅ | T032/T033 |
| FR-008 | ✅ | ✅ | T032/T033 |
| FR-009 | ✅ | ✅ | T006/T007 |
| FR-010 | ✅ | ✅ | T020/T021 |
| FR-011 | ✅ | ✅ | T008/T009 |
| FR-012 | ✅ | ✅ | T008/T009 |
| FR-013 | ✅ | ✅ | T012/T013 |
| FR-014 | ✅ | ✅ | T006/T007 |
| FR-015 | ✅ | ✅ | T050/T051 |
| FR-016 | ✅ | ✅ | T044/T045, T046/T047 (A7) |
| FR-017 | ✅ | ✅ | T028/T029 |
| FR-018 | ✅ | ✅ | T020/T021 |
| FR-019 | ✅ | ✅ | T048/T049 |
| FR-020 | ✅ | ✅ | T018/T019 |
| FR-021 | ✅ | ✅ | T018/T019 |
| FR-022 | ✅ | ✅ | T004/T005 |
| SC-001 | ✅ | ✅ | T016/T017 |
| SC-002 | ✅ | ✅ | T008/T009 |
| SC-003 | ✅ | ✅ | T022/T023 |
| SC-004 | ✅ | ✅ | T034/T035 |
| SC-005 | ✅ | ✅ | T032/T033 |
| SC-006 | ✅ | ✅ | T006/T007 |
| SC-007 | ✅ | ✅ | T020/T021, T052 (A4) |
| SC-008 | ✅ | ✅ | T044/T045 |
| SC-009 | ✅ | ✅ | T048/T049 |
| SC-010 | ✅ | ✅ | T018/T019 |
| SC-011 | ✅ | ✅ | T016/T017 |
| SC-012 | ✅ | ✅ | T018/T019 |
| Edge — horizon instant | ✅ | ✅ | T016/T017 |
| Edge — polar day/night | ✅ | ✅ | T016/T017 |
| Edge — expired fix | ✅ | ✅ | T006/T007 |
| Edge — travel after cached fix | ✅ | ✅ | T018/T019 |
| Edge — offline | ✅ | ✅ | T018/T019 |
| Edge — late fix after mode change | ✅ | ✅ | T042/T043 |
| Edge — timezone / DST change | ✅ | ✅ | T006/T007, T030/T031 |
| Edge — clock jump | ✅ | ✅ | T030/T031 |
| Edge — week marker in the future | ✅ | ✅ | T038/T039 |
| Edge — another tab reset first | ✅ | ✅ | T038/T039 |
| Edge — storage full | ✅ | ✅ | T036/T037 |
| Edge — storage blocked after a click | ✅ | ✅ | T038/T039 |
| Edge — reduced motion | ✅ | ✅ | T046/T047 |
| Edge — dock reads `daynight` | ✅ | ✅ | T050/T051 |

**Coverage**: 73/73 rows (59 traceability + 14 edge) · **CRITICAL**: 0 · **HIGH/MED/LOW**: 0 / 2 / 6

## Applied mechanically

- Verified all 59 traceability rows (22 FR + 12 SC + 25 story) and all 14 edge rows appear above with a task pair; no row is planned-but-untasked or tasked-but-unplanned.
- Verified task IDs T001–T058 are contiguous with no duplicates, and that every one of the 43 test functions named in Plan appears in `tasks.md` (after naming `test_an_open_header_tints_at_half_the_hover_face` in T052).
- Recorded the four cross-story red/green groupings (A2) in the tasks header so Implement writes each red before the green that satisfies it, never after.
- Checked terminology drift: `Day/night` / `daynight` / `gkps-theme` / `gkps-theme-week` are used exactly as the spec and data model spell them; no "auto", "solar" or "follow the sun" variant appears.
- Checked `quickstart.md`'s post-Tasks marks line up with T052 and its not-yet-runnable list with T002/T003.
- Confirmed the board card `ITEM-287` exists with `status: speccing`, `bump: minor` and spec/branch set, so no card-creation gap (unlike spec 263's).

## Escalated

None. A1, A5, A6 and A8 are owned by later stages; A2, A3, A4 and A7 are closed with a recorded disposition. No intent change was asked for — no requirement was narrowed, deleted or re-meaninged, so nothing was changed silently.

**Artifacts read** (first 16 hex of SHA-256): `spec.md` `50509a695882d271`, `plan.md` `39f37fcc938aaaa9`,
`tasks.md` `32a19f8f12d5b3be`, `research.md` `23687f158d643551`, `data-model.md` `99406951ef64a1bd`,
`quickstart.md` `3cf4f30bdb8ff703`, `checklists/requirements.md` `53f0a51070c09561`.

**Metrics**: 22 FR · 12 SC · 4 stories · 25 story scenarios · 14 edges · 59 traceability rows ·
10 decisions · 58 tasks · verification split 59 test · 0 inspection · 0 manual · 0 CRITICAL ·
73/73 coverage (59 rows + 14 edges).

## History

- 2026-12-06 — first Analyze after Plan's exit gate; eight findings recorded, zero CRITICAL, gate 2
  ready to present.
