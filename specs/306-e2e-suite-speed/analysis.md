# Analysis: Faster Playwright E2E suite

**Date**: 2026-12-17
**Spec**: `specs/306-e2e-suite-speed/spec.md`
**Plan**: `specs/306-e2e-suite-speed/plan.md`
**Tasks**: `specs/306-e2e-suite-speed/tasks.md`
**Research**: `specs/306-e2e-suite-speed/research.md`
**Data model**: `specs/306-e2e-suite-speed/data-model.md`
**Contracts**: `specs/306-e2e-suite-speed/contracts/none.md`
**Quickstart**: `specs/306-e2e-suite-speed/quickstart.md`
**Checklist**: `specs/306-e2e-suite-speed/checklists/requirements.md`

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A1 | HIGH | baseline | `tests/e2e/*` | Several pre-existing E2E tests are red on unmodified `origin/develop` in this Windows/SQLite environment: `test_entries` geometry/strict-mode failures, `test_mobile_verses.test_add_verse_button_is_full_width_on_phone` (313.5625 ≥ 320), `test_app_settings` activity-log pagination glob `**page=2**` not matching under Playwright 1.47, plus board-known reds ITEM-184/215/217. Matches the deferred item 5 scope. | Accepted out of scope — recorded in `converge.md`; not caused by this slice (only import/tag/sleep edits touch those files; failures are DOM/playwright glob/baseline geometry). |
| A2 | LOW | environment | `specs/306-e2e-suite-speed/quickstart.md` | Local verification uses Python 3.11.9 not pinned 3.12, SQLite not compose Postgres; Docker unavailable on this machine. | Recorded assumption; CI remains arbiter. |

## Coverage

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| FR-001 | ✅ | ✅ | T001, T002, T008 |
| FR-002 | ✅ | ✅ | T007 |
| FR-003 | ✅ | ✅ | T003, T010, T011 |
| FR-004 | ✅ | ✅ | T003, T011 |
| FR-005 | ✅ | ✅ | T013, T014, T015 |
| FR-006 | ✅ | ✅ | T005 |
| FR-007 | ✅ | ✅ | T009 |
| FR-008 | ✅ | ✅ | T016, T017 |
| SC-001 | ✅ | ✅ | T001, T002 |
| SC-002 | ✅ | ✅ | T007 |
| SC-003 | ✅ | ✅ | T003, T011 |
| SC-004 | ✅ | ✅ | T011, T017 |
| SC-005 | ✅ | ✅ | T013, T014, T015 |
| SC-006 | ✅ | ✅ | T005, T017 |
| SC-007 | ✅ | ✅ | T009 |
| US1/AC1–AC3 | ✅ | ✅ | T001, T002, T008 |
| US2/AC1–AC3 | ✅ | ✅ | T003, T010, T011 |
| US3/AC1–AC3 | ✅ | ✅ | T013, T014, T015 |

**Coverage**: 100% (18/18) · **CRITICAL**: 0 · **HIGH/MED/LOW**: 2 (A1 baseline, A2 environment)

## Applied mechanically

- Added `e2e` tag to six previously untagged E2E classes found by `tests.test_ci_test_selection`.
- Added `tag` import to `test_companion_page.py`.
- Removed 66 fixed waits immediately followed by positive state waits.
- Updated `.gitignore` for SQLite test clone files.

## Escalated

- None. Item 5 (known-red E2E fixes) is explicitly deferred by owner instruction; no spec intent conflict.
