# Feature Specification: Passage picker one-menu test waits by evaluate

**Slice**: `specs/309-passage-picker-wait`
**Branch**: `fix/309-passage-picker-wait`
**Created**: 2026-12-23
**Status**: Accepted (gate 1 + gate 2 by owner directive "fix that 1 error", 2026-12-23)
**Input**: "fix that 1 error" — the sole error in the single-worker lane of the full-suite proof run
**Demand**: `ITEM-334`
**Capability**: none — test-only change, no behaviour delta

## User Scenarios & Testing

### US1 — The one-menu test observes the menu in the runner lane (P1)

**Why this priority**: it is the last red in an otherwise green single-worker
lane, and it reds deterministically behind other tests there.
**Independent Test**: the passage pickers module under
`scripts/run_e2e.py --workers 1` passes repeatedly; the single test alone
still passes serially.

**Acceptance scenarios**

1. **Given** the module running behind other tests in the `run_e2e` lane
   **When** `test_only_one_picker_menu_is_open_at_a_time` focuses the book
   search **Then** its menu wait observes `['entry-book-menu']` promptly and
   the test passes.
2. **Given** the same test alone via `manage.py test` **When** it runs
   **Then** it still passes — the fix changes the wait, not the assertion.

### Edge Cases

- **When** the expected menu never appears **Then** the wait fails by its
  deadline with the menus actually seen in the failure message, instead of a
  bare 30 s timeout.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | The one-menu helper SHALL poll the visible-menu list by `page.evaluate` (count and id in one read) until it equals the expected one, with a bounded deadline well under the old 30 s timeout. | none (test-only) |
| FR-002 | No product code SHALL change; the assertion's meaning (exactly one visible menu, the expected id) SHALL NOT weaken. | none (test-only) |

### Key Entities

- **Menu wait** — the `assert_one` helper inside
  `test_only_one_picker_menu_is_open_at_a_time`; the only code this slice touches.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | Module green in the runner lane, repeatedly | `scripts/run_e2e.py --workers 1 tests.e2e.test_passage_search_pickers` passes twice |
| SC-002 | Single test still green alone | `manage.py test` on the one test passes |

## UI/UX

n/a — test-only change; nothing visible ships.

## Assumptions

- The new evaluate loop is confined to this one helper; the suite's other
  `wait_for_function` calls are out of scope unless they fail the same way.
- A 10 s deadline with 100 ms polling is ample: the diagnostic run observed
  the correct menu on the first poll (≤500 ms) in the failing lane context.

## Clarifications

### Session 2026-12-23

No `[NEEDS CLARIFICATION]` markers. Gates 1–2: the owner's directive to fix
the error is the gate word for this test-only slice; the requirements
checklist is generated unticked (reviewer-owned) for the owner's tick at
review.
