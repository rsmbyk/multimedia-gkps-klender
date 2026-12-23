# Reading Checklist: Passage picker one-menu test waits by evaluate

**Spec**: `specs/309-passage-picker-wait/spec.md` · **Created**: 2026-12-23 · **Depth**: Lite

- [ ] CHK001 Is the failure reproduced in the lane context before the fix, with the trace recorded? [Completeness, Spec §US1]
- [ ] CHK002 Does the fix keep the atomic count-plus-id read the helper exists for? [Clarity, Spec §FR-001]
- [ ] CHK003 Is the deadline bounded and the failure message diagnostic (ids seen)? [Coverage, Spec §Edge Cases]
- [ ] CHK004 Is product code untouched? [Consistency, Spec §FR-002]
- [ ] CHK005 Is verification the lane context itself (module at 1 worker, repeated), not only the alone run that already passed? [Coverage, Spec §SC-001]
