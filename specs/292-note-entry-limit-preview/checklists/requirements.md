# Reading Checklist: note entry limit, note modal preview removal, untruncated reading stage (spec 292)

**Spec**: `specs/292-note-entry-limit-preview/spec.md` · **Created**: 2026-12-14 · **Depth**: Lite

- [ ] CHK001 Is the 64-character limit stated in one place as both the widget cap and the server-side cap, with the 64-accept / 65-refuse pair? [Completeness, Spec §FR-001, §US1, §SC-001]
- [ ] CHK002 Is the note-modal preview removal tied to the exact controls and the new/edit pair, not a blanket removal? [Clarity, Spec §FR-002, §US2]
- [ ] CHK003 Is the reading-stage change scoped to the note item and does it preserve Edit/Delete while removing only Preview? [Coverage, Spec §FR-003, §US3]
- [ ] CHK004 Are existing kinds' Preview controls and clamp behaviour explicitly named as unchanged? [Consistency, Spec §FR-004, §Edge Cases]
- [ ] CHK005 Is the stored-note-longer-than-64 case specified separately from the new/edited 64-character rule? [Measurability, Spec §Edge Cases, §FR-005]
- [ ] CHK006 Is "reading stage" defined as the stage item, with the contents sidebar label identified as a navigation label rather than the note body? [Clarity, Spec §Assumptions, §Edge Cases]
- [ ] CHK007 Is the preview endpoint's non-UI availability recorded as out of scope, so the removal is scoped to the modal and row? [Consistency, Spec §FR-002, §Assumptions]
- [ ] CHK008 Is every acceptance scenario traced to a requirement and a verification method? [Coverage, Spec §Requirements, §Success Criteria]
- [ ] CHK009 Is the 65-character refusal described with the field's validation message and "no entry created" rather than only "refused"? [Clarity, Spec §FR-001, §SC-001]
- [ ] CHK010 Is the live preview's route, fixture and measurement viewport named so the UI/UX numbers are reproducible? [Measurability, Spec §UI/UX, §Assumptions]