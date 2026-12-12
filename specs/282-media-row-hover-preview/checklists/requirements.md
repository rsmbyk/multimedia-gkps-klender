# Media Library Checklist: file-row actions and click-to-preview

**Spec**: `specs/282-media-row-hover-preview/spec.md` · **Created**: 2026-12-12 · **Depth**: Lite

- [ ] CHK001 Is the broken layout's root cause — four grid columns against three children and an unstyled actions group — named with file and line evidence? [Completeness, Spec §Introduction]
- [ ] CHK002 Is "buttons appear only when hovered" measurable as computed opacity and hit-testing, not as a visual adjective? [Clarity, Spec §US2, §SC-002]
- [ ] CHK003 Are before/after numbers given for both themes and at 1440px and 390px? [Completeness, Spec §UI/UX]
- [ ] CHK004 Are the keyboard-focus reveal and the touch (no-hover) reveal both specified, following the `.entry__acts` precedent? [Coverage, Spec §US2, §FR-002, §FR-003]
- [ ] CHK005 Is the unused row's hover case covered so its left border survives the fill? [Coverage, Spec §US2 AC5]
- [ ] CHK006 Is the protected remove button's hidden-and-disabled state protected under hover? [Consistency, Spec §US2 AC6, §FR-007]
- [ ] CHK007 Is the click target bounded so buttons and service-use links never open the preview? [Coverage, Spec §US3 AC4, §FR-006]
- [ ] CHK008 Are all five families' preview payloads and unavailable states covered by reusing the entry dialog? [Coverage, Spec §US3, §FR-005]
- [ ] CHK009 Are the two `[NEEDS CLARIFICATION]` markers the only open questions, each with its deciding options named? [Ambiguity, Spec §Edge Cases]
- [ ] CHK010 Is the patch bump recorded as an expectation rather than a gate-1 decision? [Ambiguity, Spec §Assumptions]
- [ ] CHK011 Is every functional requirement traced to at least one scenario? [Coverage, Spec §Requirements]
