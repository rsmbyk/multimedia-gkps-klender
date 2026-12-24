# Reading/Dock/Projector/Overlay Checklist: operator note entry (spec 287)

**Spec**: `specs/287-operator-note-entry/spec.md` · **Created**: 2026-12-13 · **Depth**: Standard

- [ ] CHK001 Is the new kind bounded to text-only storage, with every other entry field unused? [Completeness, Spec §FR-001, §Key Entities]
- [ ] CHK002 Is blank-text refusal stated for both the form and the server, with the created/changed entry consequence? [Clarity, Spec §US1 AC3, §FR-002]
- [ ] CHK003 Is editor parity (kind mark, reorder, delete compaction, contents visibility) enumerated entry by entry? [Coverage, Spec §US1, §FR-003]
- [ ] CHK004 Is template carry stated as relative position among settled entries, not absolute order number? [Clarity, Spec §US1 AC4, §FR-004]
- [ ] CHK005 Are the three surface outcomes for the live step (dock live, projector blank stage + cue, overlay nothing) each independently testable? [Coverage, Spec §US2, §SC-002]
- [ ] CHK006 Is the note's one blank screen pinned in the shared payload, including its entry range and label source? [Consistency, Spec §FR-005, §Key Entities]
- [ ] CHK007 Is the cue treatment identical to untitled text in both live prefix and next segment, including accessible names? [Consistency, Spec §FR-006, §US3]
- [ ] CHK008 Are the fitted-`…` still, hover scroll and reduced-motion still each covered for a long note? [Coverage, Spec §Edge Cases, §FR-006, §SC-003]
- [ ] CHK009 Are first-entry, last-entry and consecutive-note steps covered? [Coverage, Spec §US2 AC3–AC4, §Edge Cases]
- [ ] CHK010 Is dock header behaviour (toggle-only header, item jump, eye-flag keeping, Next band truncation) reconciled with dock R14–R16? [Consistency, Spec §FR-008, §US3]
- [ ] CHK011 Is live-place behaviour after deleting or editing the live note tied to projector R17 / dock R21? [Consistency, Spec §Edge Cases]
- [ ] CHK012 Are the three `[NEEDS CLARIFICATION]` markers the only open questions, each naming the deciding options? [Ambiguity, Spec §FR-002, §FR-009, §FR-010]
- [ ] CHK013 Is congregation visibility bounded to the corner-cue chrome windows, with no stage or overlay paint? [Ambiguity, Spec §Assumptions, §FR-006, §FR-007]
- [ ] CHK014 Is non-regression of text, break, media-rest and slot behaviour required explicitly? [Coverage, Spec §FR-011, §SC-004]
- [ ] CHK015 Is every functional requirement traced to at least one scenario or success criterion? [Coverage, Spec §Requirements]
