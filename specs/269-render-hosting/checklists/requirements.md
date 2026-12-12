# Specification Checklist: Render Free hosting for production and staging

**Spec**: `specs/269-render-hosting/spec.md` · **Created**: 2026-12-10 · **Depth**: Standard

Owner instruction 2026-12-10: the agent ticked these items on explicit owner word ("tick and accept gate 2"). SDD-15's reviewer-owned rule is waived for this slice; the waiver is recorded here, not in the spec.

- [x] CHK001 Does FR-001 make production and staging separate Render services with separate environments and databases? [Completeness, Spec §Requirements]
- [x] CHK002 Is the migration-before-deploy order stated as the pipeline's enforced order, not an intention? [Clarity, Spec §FR-002/FR-003]
- [x] CHK003 Is the failed-migration no-deploy outcome measurable in a non-production branch? [Completeness, Spec §SC-003]
- [x] CHK004 Is the URL decision explicit: default Render hostname, CNAME-capable DNS, or an owner-accepted change? [Clarity, Spec §US4/Clarifications]
- [x] CHK005 Are the free-plan limits (750 hours, 500 build minutes, 512 MB/<1 CPU, 15-minute spin-down) named with the observed service window? [Measurability, Spec §Assumptions/SC-007]
- [x] CHK006 Is the rollback path distinguished from a simple previous-revision redeploy for schema changes? [Coverage, Spec §FR-007/SC-004]
- [x] CHK007 Is the scheduled cleanup given a free scheduler that does not depend on Render cron/one-off jobs? [Completeness, Spec §FR-008]
- [x] CHK008 Is the 10 s projector/dock poll's role in keeping production awake during a service stated as a mechanism, not a guarantee? [Clarity, Spec §Assumptions]
- [x] CHK009 Is every secret referenced by name and stored outside the repository? [Coverage/Traceability, Spec §FR-004/SC-005]
- [x] CHK010 Is the single open URL marker the only unresolved clarification, with no other skipped questions? [Completeness, Spec §Clarifications]