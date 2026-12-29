# Reading Checklist: Escape minimizes the Bible book sidebar (spec 319)

**Spec**: `specs/319-escape-minimizes-bible-sidebar/spec.md` · **Created**: 2026-12-28 · **Depth**: Lite
**Owner**: tick and accept — 2026-12-29

- [x] CHK001 Is the current behaviour measured, with the exact focus target and the resulting `data-nav`/`data-ch`/focus for each case? [Completeness, Spec §What happens now]
- [x] CHK002 Is the Alkitab three-state machine (`open`/`mini`/`closed`) defined, the mini state identified as the existing spec 090/R98 state, and the from-`mini` answer recorded (owner-confirmed close; the earlier Clarify was skipped)? [Clarity, Spec §FR-001/002, §Clarifications]
- [x] CHK003 Is the 1272px boundary explicit, with R14's whole-stack rule left intact below it? [Coverage, Spec §FR-008, §Scenario: the drawer stack]
- [x] CHK004 Are the focus-after-minimize/close targets named (the section rail tile) and consistent with the existing chevron behaviour? [Consistency, Spec §FR-001/002, §UI/UX]
- [x] CHK005 Is the filter case split correctly — text clears and closes nothing, empty minimizes the Alkitab first list (or closes from `mini`)? [Coverage, Spec §FR-004, SC-002]
- [x] CHK006 Are the dialog guard, the no-focus case, the other sections and the contents list stated as observable outcomes, not intentions? [Coverage, Spec §FR-003/005/007, §Edge Cases]
- [x] CHK007 Is the preview's state set complete and every state reachable by hand, with the no-visual-change claim and the probe result recorded? [Coverage, Spec §UI/UX, preview/README.md]