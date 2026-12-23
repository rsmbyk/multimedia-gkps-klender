# Implementation Plan: Passage picker one-menu test waits by evaluate

**Spec**: `specs/309-passage-picker-wait/spec.md`
**Branch**: `fix/309-passage-picker-wait`
**Card**: [ITEM-334](../../backlog/items/ITEM-334-passage-picker-wait.md) · anchor issue #980
**Bump**: `none` (test-only)
**Preview**: n/a — test-only, nothing visible (preview/README.md)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 + Playwright (Python), Django test runner |
| Primary dependencies | none added |
| Storage | none — `--keepdb` reused as-is |
| Testing | the E2E suite itself is the change; verified in the `run_e2e.py` lane |
| Constraints | assertion meaning unchanged; helper stays atomic (one evaluate read) |
| Scale / scope | one helper in one test file |

## Constitution Check

- **Each document has one job** — pass: no behaviour delta, so no capability
  file changes; Fold declares no behaviour change.
- **The owner approves; the agent never grants itself an approval** — pass by
  directive: "fix that 1 error" is the gate word; checklist left unticked for
  the owner's tick at review.
- **Evidence beats assertion** — pass: failure reproduced 3× in-lane before
  the fix; success required twice in the same lane after it.
- **The record keeps what it retracts** — pass: diagnosis and rejected
  alternatives recorded in research.md.
- **Reversible by default** — pass: own worktree/branch off `develop`; no push
  without the owner's word.
- **No names, no secrets** — pass.
- **The smallest honest thing** — pass: one helper, no new dependency, no
  product code.

Re-checked after Phase 1: all pass.

## Phase 0 — Research

See `research.md`. **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — n/a, test-only.
- `contracts/` — `none`.
- `quickstart.md` — the two verification commands.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 | `tests/e2e/test_passage_search_pickers.py` — `assert_one` poll loop | `test` → module run in lane (SC-001) | count+id in one evaluate read |
| FR-002 | same file; no product diff | `test` → single-test serial run + module lane run (SC-002) | assertion text unchanged in meaning |
| SC-001 | `scripts/run_e2e.py --workers 1 tests.e2e.test_passage_search_pickers` ×2 | `test` | the context that reproduced red |
| SC-002 | `manage.py test …test_only_one_picker_menu_is_open_at_a_time` | `test` | alone-green both runners |

**Verification split**: 4 test · 0 inspection · 0 manual

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| — none — | | |

## Project Structure

```
specs/309-passage-picker-wait/   (this pack)
tests/e2e/test_passage_search_pickers.py   (the one helper)
backlog/                         (ITEM-334)
```
