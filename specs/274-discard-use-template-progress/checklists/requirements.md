# Use template progress checklist: discard from the leave confirmation

**Spec**: `specs/274-discard-use-template-progress/spec.md` · **Created**: 2026-12-11 · **Depth**: Standard

- [ ] CHK001 Is the meaning of Discard (whole saved record vs this session only) stated in one place, so the button cannot be read as a second Leave? [Clarity, Spec §FR-003/Assumptions]
- [ ] CHK002 Does every entry route to the confirmation (Cancel, backdrop, Escape) show the same three answers, with no route that discards or keeps silently on a dirty modal? [Completeness, Spec §US1/Edge Cases]
- [ ] CHK003 Are Stay and Leave specified as unchanged — behaviour and seven-day copy — so the existing spec 253/255 acceptance keeps its meaning? [Consistency, Spec §US2/FR-004]
- [ ] CHK004 Is the clean-modal case covered (closes silently, no Discard shown)? [Coverage, Spec §US2/FR-006]
- [ ] CHK005 Is per-template isolation specified (another template's record untouched)? [Coverage, Spec §US1/FR-005]
- [ ] CHK006 Is the Enter behaviour stated for the confirmation with the new button present, focus on Discard included? [Ambiguity, Spec §Edge Cases]
- [ ] CHK007 Are the danger face and the left-of-cancel placement given as numbers (token, box, gap, order), not adjectives? [Clarity, Spec §UI/UX]
- [ ] CHK008 Does the spec state what does not change (save/restore/expiry, the mark's other causes, the template itself) so the slice cannot widen? [Consistency, Spec §intro/FR-005]
- [ ] CHK009 Is the storage-failure case covered with the same best-effort rule as saving? [Coverage, Spec §Edge Cases]
- [ ] CHK010 Does each success criterion name its check, including the byte-identical template check? [Measurability, Spec §SC-001–SC-004]
- [ ] CHK011 Are the three clarification markers the only open questions, each tied to the requirement it blocks? [Completeness, Spec §Open questions]
- [ ] CHK012 Is the slice number's provenance recorded (274, because 272/273 were claimed in flight)? [Completeness, Spec §Assumptions]
