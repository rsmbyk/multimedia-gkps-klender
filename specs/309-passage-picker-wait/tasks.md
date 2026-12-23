# Tasks: Passage picker one-menu test waits by evaluate

**Spec**: `specs/309-passage-picker-wait/spec.md`
**Plan**: `specs/309-passage-picker-wait/plan.md`
**Verification split**: 4 test · 0 inspection · 0 manual
**Bump**: `none`

## Phase 1 — Setup

- [X] T001 Worktree `../multimedia-gkps-klender-309` on `fix/309-passage-picker-wait` off `develop`; card ITEM-334 + anchor #980.

## Phase 2 — US1 (P1) 🎯 MVP

**Goal**: the one-menu helper observes menus in the lane context.
**Independent test**: T002 red in-lane before, T003/T004 green after.

- [X] T002 [US1] Reproduce red: module via `scripts/run_e2e.py --workers 1` errors at the first `assert_one` (done during diagnosis, 3×).
- [X] T003 [US1] Rewrite `assert_one` in `tests/e2e/test_passage_search_pickers.py` to poll `page.evaluate` (100 ms, 10 s deadline, fail with ids seen); `import time` at module top.
- [X] T004 [US1] Verify SC-001 twice in-lane + SC-002 alone serially.

## Phase 3 — Polish

- [X] T005 `analysis.md` + Converge pass against the traceability table.
- [X] T006 Fold: declare no behaviour change (`fold.md`); no capability delta.
- [X] T007 Commit at green (GIT-06); report; push only on the owner's word.
