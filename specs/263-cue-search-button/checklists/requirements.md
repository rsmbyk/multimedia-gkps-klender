# Specification Checklist: Go To search button in the projector corner cue

**Spec**: `specs/263-cue-search-button/spec.md` · **Created**: 2026-11-30 · **Depth**: Standard

- [ ] CHK001 Does the button's accessible name, `aria-controls` and initial `aria-expanded` match what FR-001 names? [Completeness, Spec §Requirements]
- [ ] CHK002 Is the close behaviour of a click over the open button unambiguous against the overlay's z-index? [Clarity, Spec §FR-004]
- [ ] CHK003 Are the empty-stage, audio-lock, fetch-lock, keys-open and corner-hidden states all covered? [Coverage, Spec §US2]
- [ ] CHK004 Is "same colour and background values" quantified for rest, hover, active and open? [Ambiguity, Spec §UI/UX]
- [ ] CHK005 Are the 26px shift and the unchanged boxes stated as measured numbers rather than "looks the same"? [Measurability, Spec §SC-002]
- [ ] CHK006 Is every acceptance scenario in US1 and US2 present in the traceability table at Plan? [Traceability, Spec §User Scenarios]
- [ ] CHK007 Does the spec say which existing projector requirements are modified rather than duplicated? [Consistency, Spec §Requirements]
- [ ] CHK008 Are the assumptions about placement and the second click explicit enough to implement without asking again? [Coverage, Spec §Assumptions]
