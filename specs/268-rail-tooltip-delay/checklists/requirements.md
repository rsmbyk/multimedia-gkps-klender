# Specification Checklist: Rail tooltip delay

**Spec**: `specs/268-rail-tooltip-delay/spec.md` · **Created**: 2026-12-06 · **Depth**: Lite

Owner instruction 2026-12-06: the agent ticked these items on explicit owner word ("tick and accept").
SDD-15's reviewer-owned rule is waived for this slice only; the waiver is recorded here, not in the spec.

- [x] CHK001 Does FR-001 name both the 150 ms open and the 600 ms it replaces? [Completeness, Spec §Requirements]
- [x] CHK002 Is the boundary between the rail tooltip and the mini book-tip explicit across FR-001 and FR-002? [Clarity, Spec §Requirements]
- [x] CHK003 Is "promptly" from the request replaced by a number in every acceptance scenario? [Ambiguity, Spec §User Scenarios]
- [x] CHK004 Are the 75 ms closed and 150 ms open observations measurable in a browser without a mock clock? [Measurability, Spec §SC-001]
- [x] CHK005 Are keyboard focus, touch, pointerleave/blur, Escape and reduced motion all covered as unchanged? [Coverage, Spec §Edge Cases]
- [x] CHK006 Is the shared-constant scope recorded as an owner answer rather than left as an inference? [Consistency, Spec §Clarifications]
- [x] CHK007 Does the spec say that `reading/R76` is new while `reading/R29` is untouched? [Traceability, Spec §Capability]
- [x] CHK008 Are offset, padding, radius, font and fade given as values rather than only "unchanged"? [Measurability, Spec §UI/UX]
- [x] CHK009 Is the existing 650 ms E2E assertion named as unchanged in SC-003? [Completeness, Spec §Success Criteria]
- [x] CHK010 Is the 150 ms choice recorded with its provenance in the assumptions? [Coverage, Spec §Assumptions]
- [x] CHK011 Are zero open clarification markers and zero skipped questions stated? [Completeness, Spec §Clarifications]
- [x] CHK012 Is the gap between the 75 ms and 150 ms observations stated as one interval? [Clarity, Spec §US1/AC2]
