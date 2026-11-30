# Analysis: Hide pending sidebar controls, keep the row content

**Spec**: `specs/262-pending-row-date-overlap/spec.md`
**Plan**: `specs/262-pending-row-date-overlap/plan.md`
**Tasks**: `specs/262-pending-row-date-overlap/tasks.md`

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A1 | MEDIUM | verification | `plan.md` | `tests.e2e.test_pending_sidebar_controls` is named in Plan but does not exist yet; browser suites are deferred to push by the standing preference. | **Open by design**: T002 creates the module, T003–T008 pair red/green, T013 runs only this module with a throwaway DB. Cost until push: the clicked path rests on the live probe. |
| A2 | LOW | board | `backlog/items/ITEM-284-…md` (worktree) | The card sits in Backlog with its `spec:` field set; only the owner promotes a card to Speccing/Ready and opens the issue mirror. | **Open by design, resolved at delivery**: T015 moves it `In review` → `Done` with the PR as `closed_reason`; the mirror is cited as `Refs`, never `Closes`. |
| A3 | MEDIUM | clarification | `spec.md` | The Clarify question on the second-level drag grip timed out with no answer. | **Resolved**: SDD-08 closes a skipped question with its recommendation recorded as the assumption in `## Assumptions`; the gate-1 presentation named it and offered to reopen. Cost: a later request to hide the grip is a new Specify pass. |
| A4 | LOW | chronology | `static/styles/design/components.css` | The CSS change was applied in the preview worktree before gate 1, because the preview must be the real code path with the change actually applied. | **Resolved**: all `UI/UX` numbers were measured from that worktree and from unmodified develop before acceptance and frozen in the spec. Cost paid: one reproduction probe and one held-fetch probe. |
| A5 | LOW | versioning | `plan.md` | `origin/develop` could take `1.37.21` before the stamp. | **Open by design, re-checked at delivery**: Plan declares `patch` without stamping `VERSION`; T014 re-reads the number immediately before the pre-merge commit. Cost of ignoring: a duplicate patch number. |
| A6 | LOW | environment | `quickstart.md` | Slice sessions share one Postgres; a test run can hit a kept database held by another session. | **Resolved**: T013 uses `DBNAME=gkps262`, giving Django `test_gkps262`; no credential is written to disk. |
| A7 | LOW | scope | `spec.md` | "All other sidebars" could be read as including the stage's entry controls, which are not a sidebar. | **Resolved**: the spec bounds it to `#panelBody` and `#chList` rows the lock touches; the generic selector covers all of them, and the stage is out of scope. Cost: none — the stage has no date marks under these controls. |

No CRITICAL findings. No constitution exists at the repo root, so there is no constitution finding.

## Coverage

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| FR-001 | ✅ | ✅ | T003 red, T004 green |
| FR-002 | ✅ | ✅ | T005 |
| FR-003 | ✅ | ✅ | T006 |
| FR-004 | ✅ | ✅ | T009 |
| SC-001 | ✅ | ✅ | T003 |
| SC-002 | ✅ | ✅ | T005 |
| SC-003 | ✅ | ✅ | T006 |
| US1/AC1 | ✅ | ✅ | T003 |
| US1/AC2 | ✅ | ✅ | T003 |
| US1/AC3 | ✅ | ✅ | T007 |
| US1/AC4 | ✅ | ✅ | T005 |
| US1/AC5 | ✅ | ✅ | T008 |
| US1/AC6 | ✅ | ✅ | T006 |
| Edge — cancellation | ✅ | ✅ | T010 |
| Edge — no controls | ✅ | ✅ | T011 |
| Edge — failed fetch | ✅ | ✅ | T010 shares the JS path; no extra task |

**Coverage**: 16/16 rows · **CRITICAL**: 0 · **HIGH/MED/LOW**: 0 / 2 / 5

## Applied mechanically

- Corrected `quickstart.md`'s targeted-test expectation from "2 tests" to "5 tests" to match Plan's
  five `test` rows (T003–T008).
- Verified all FR-001…FR-004, SC-001…SC-003 and all six US1 acceptance scenarios appear in Plan's
  traceability table; 8 rows, 5 `test` and 3 `inspection`.
- Verified task IDs T001–T016 are contiguous with no duplicate, and every `test` row has a red/green
  pair while every `inspection` row has one inspection task.
- No spec or capability ID drift: 262 / ITEM-284 throughout.

## Escalated

None. A1, A2 and A5 are owned by later stages or by the owner; A3, A4, A6 and A7 are closed with a
recorded disposition. No intent change was asked for, so nothing was changed silently.

**Artifacts read** (first 16 hex of SHA-256): `spec.md` `4dec8a2630d9f72d`, `plan.md`
`bcd95e5d661639bc`, `tasks.md` `f7017ae8a925ecea`, `research.md` `a709a13004cdd248`,
`checklists/requirements.md` `c5984bdcdba3bc6d`.

**Metrics**: 4 FR · 3 SC · 1 story · 6 scenarios · 8 traceability rows · 7 decisions ·
16 tasks · verification split 5 test · 3 inspection · 0 manual · 0 CRITICAL · 16/16 coverage.

## History

- 2026-11-29 — first Analyze after gate 1; seven findings recorded, zero CRITICAL, gate 2 ready to
  present.
