# Requirements Checklist: Faster Playwright E2E suite

**Spec**: `specs/306-e2e-suite-speed/spec.md` · **Created**: 2026-12-17 · **Depth**: Lite

- [ ] CHK001 Are all three user scenarios (US1 parallel runner/keepdb, US2 warm browser per worker, US3 state waits) traced to `FR-001`–`FR-008` and `SC-001`–`SC-007`? [Completeness, Spec §User Scenarios, §Requirements]
- [ ] CHK002 Does FR-004 keep Django's async-safety guard enabled and explicitly ban `DJANGO_ALLOW_ASYNC_UNSAFE`, with the main-greenlet scope stated? [Consistency, Spec §FR-004, §Assumptions]
- [ ] CHK003 Is the default worker cap and local SQLite fallback recorded as assumptions/decisions so defaults are not implicit? [Clarity, Spec §Assumptions, §FR-001]
- [ ] CHK004 Does FR-005 state which fixed waits stay (intentional timing) so a blanket removal cannot silently change test meaning? [Coverage, Spec §FR-005, §US3]
- [ ] CHK005 Are pre-existing red E2E tests and the deferred item 5 explicitly out of scope, with focused verification stated? [Scope, Spec §Assumptions, §Success Criteria]
- [ ] CHK006 Is `UI/UX: n/a` consistent with FR-008 (no product-visible change, only tests/dev tooling/docs)? [Coverage, Spec §UI/UX, §FR-008]
- [ ] CHK007 Is each success criterion measurable by a named test, diff count, or command? [Measurability, Spec §Success Criteria]
- [ ] CHK008 Are the verification methods in the plan's traceability table assigned as `test`, `inspection`, or `manual` with no unassigned row? [Measurability, Plan §Traceability]
