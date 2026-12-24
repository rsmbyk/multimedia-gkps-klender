# Media Library Checklist: Row buttons hide again after the preview closes

**Spec**: `specs/304-media-row-preview-focus/spec.md` · **Created**: 2026-12-16 · **Depth**: Lite

- [ ] CHK001 Is every FR testable as written — FR-001's resting state, FR-002's row focus, FR-003's reveal states, FR-004's unchanged neighbours each named with the element and value that proves it? [Completeness, Spec §Requirements]
- [ ] CHK002 Does FR-001 name the operator's exact path (pointer-opened preview, pointer leaves, no click) rather than a generic "buttons hide"? [Clarity, Spec §Requirements]
- [ ] CHK003 Are all three close routes (Escape, Close button, overlay click) covered by the scenarios, or does one route escape the focus restoration? [Coverage, Spec §Edge Cases]
- [ ] CHK004 Are the keyboard-opened and touch outcomes stated with the same precision as the pointer outcome? [Coverage, Spec §User Scenarios]
- [ ] CHK005 Is "visible" quantified everywhere it appears (opacity 1 / `pointer-events: auto` vs opacity 0 / `none`, 36×36px, 200ms)? [Ambiguity, Spec §UI/UX]
- [ ] CHK006 Is the mechanism claim (hidden opener cannot take focus) stated as a measurable fact with its probe result, not as an assumption? [Clarity, Spec §Key Entities]
- [ ] CHK007 Does SC-001's before-state (opacity 1, row focused, not hovered) distinguish the focus cause from the hover cause? [Coverage, Spec §Success Criteria]
- [ ] CHK008 Is the `/transfers` mock change scoped to the test harness and named as such, with no production behaviour riding on it? [Completeness, Spec §Assumptions]
