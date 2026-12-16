# Requirements Checklist: dependency versions on supported releases

**Spec**: `specs/305-dependency-versions/spec.md` · **Created**: 2026-12-16 · **Depth**: Lite

- [ ] CHK001 Are all three user scenarios (US1 Django 5.2 operation, US2 advisories cleared, US3 grouped Dependabot PRs) traced to `FR-001`–`FR-005` and `SC-001`–`SC-005`? [Completeness, Spec §User Scenarios, §Requirements]
- [ ] CHK002 Is each target version justified by the advisory's fixed version or the latest patch on that line, so no pin is chosen without a reason? [Clarity, Spec §FR-002]
- [ ] CHK003 Is the `pypdf` 6.21.4-over-7.x and Django 5.2-over-6.1 decision recorded as an assumption with its trade-off, not left implicit? [Consistency, Spec §Assumptions, §Edge cases]
- [ ] CHK004 Does the spec state that `requirements-dev.txt` inherits the bump through `-r requirements.txt`, so no second pin set is missed? [Completeness, Spec §Assumptions]
- [ ] CHK005 Are `SC-001`–`SC-005` measurable by named commands or a named Dependabot query, so each can be checked without interpretation? [Measurability, Spec §Success Criteria]
- [ ] CHK006 Is `UI/UX: n/a` consistent with every requirement, i.e. does no `FR-###` ask for a visible change? [Coverage, Spec §UI/UX, §FR-004]
- [ ] CHK007 Does the spec leave room for the supporting pins (`django-filter`, `django-guardian`, `drf-dynamic-fields`) without prescribing them before the suite runs? [Clarity, Spec §FR-003, §Notes]
- [ ] CHK008 Are the verification methods in `SC-001`–`SC-005` assigned as `test`, `inspection` or `manual` in the plan's traceability table, with no row left unassigned? [Measurability, Spec §Success Criteria]