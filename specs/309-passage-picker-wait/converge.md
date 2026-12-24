# Convergence: Passage picker one-menu test waits by evaluate

**Spec**: `specs/309-passage-picker-wait/spec.md`
**Passes**: 1 of 3

## Pass 1 — 2026-12-23

Checked against `plan.md`'s traceability table, each row by its declared
method (`test`):

| Requirement | Evidence |
| --- | --- |
| FR-001 / SC-001 | Module in-lane red 3× before (30 s `wait_for_function` timeout at the first `assert_one`); after the fix, `scripts/run_e2e.py --workers 1 tests.e2e.test_passage_search_pickers` green twice (19 tests, 83 s and 87 s) |
| FR-002 / SC-002 | Single test alone serially green (1 test, 7.4 s); diff touches only the test helper + `import time` — no product file |
| Diagnosis | Evaluate polling in the same lane context saw the correct single menu within 500 ms at every step; this installed Playwright has no `expect.poll` (`AttributeError` on the first attempt) |

| Gap | Type | Requirement | Evidence |
| --- | --- | --- | --- |
| — none — | | | |

**Outcome**: Converged — nothing remains. No convergence tasks appended.

## Accepted gaps

None.
