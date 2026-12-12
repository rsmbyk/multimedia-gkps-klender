# Requirements Checklist: projector media loading indicator

**Spec**: `specs/280-projector-media-loading/spec.md` · **Created**: 2026-12-12 · **Depth**: Standard

Reviewer-owned; the owner ticked all items at gate 2 on 2026-12-12. The agent does not tick.

- [x] CHK001 Are both user stories and their acceptance scenarios present, with the rest/display-off exclusions stated as a story of their own? [Completeness, Spec §User Scenarios]
- [x] CHK002 Is the pending rule stated for all five families (image, audio, video, PDF, slides), including the PDF page-turn repaint? [Coverage, Spec §FR-001/FR-002]
- [x] CHK003 Does every settlement path end the ring — ready, failure, leaving the screen, display-off — with superseded loads barred from clearing the arriving screen's ring? [Coverage, Spec §FR-003]
- [x] CHK004 Is the R3 modification explicit (neither picture nor glyph, plus the ring) rather than a silent contradiction? [Consistency, Spec §Introduction]
- [x] CHK005 Are the ring's size, border, colours, spin duration, centre seat and reduced-motion behaviour quantified in §UI/UX? [Ambiguity, Spec §UI/UX]
- [x] CHK006 Is the video play button's loading behaviour stated (hidden, box preserved) with its 58px size? [Clarity, Spec §FR-002]
- [x] CHK007 Are `aria-busy` and the `Loading media` status label stated as requirements, not implementation colour? [Coverage, Spec §FR-005]
- [x] CHK008 Is every SC measurable as written — held-route e2e observations with pixel tolerances? [Completeness, Spec §Success Criteria]
- [x] CHK009 Is the scope limited to the declared files, with no route, server view, model field, payload key or colour literal? [Completeness, Spec §Scope]
- [x] CHK010 Is every unresolved decision either a `[NEEDS CLARIFICATION]` marker or a recorded skipped assumption? [Clarity, Spec §Assumptions/Clarifications]
- [x] CHK011 Does the preview carry all six panels (four loading kinds, missing, ready) with the reduced-motion specimen reachable by hand? [Coverage, Preview]
