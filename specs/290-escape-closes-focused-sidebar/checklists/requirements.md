# Reading Checklist: Escape closes the focused sidebar (spec 290)

**Spec**: `specs/290-escape-closes-focused-sidebar/spec.md` · **Created**: 2026-12-14 · **Depth**: Lite

- [ ] CHK001 Is the current behaviour measured, with the exact focus target and the resulting `data-nav`/`data-ch`/focus for each case? [Completeness, Spec §What happens now]
- [ ] CHK002 Is "the sidebar that holds keyboard focus" defined as `document.activeElement` inside `#panel`/`#chapters`, including filter, chevron, list and rows? [Clarity, Spec §Key Entities]
- [ ] CHK003 Is the 1272px boundary explicit, with R14's whole-stack rule left intact below it? [Coverage, Spec §FR-006, §Scenario: the stack closes]
- [ ] CHK004 Are the focus-after-close targets named (the section rail tile) and consistent with the existing chevron behaviour? [Consistency, Spec §FR-001/002]
- [ ] CHK005 Is the filter case split correctly — text clears and closes nothing, empty closes the list that holds it? [Coverage, Spec §FR-004, SC-005]
- [ ] CHK006 Is the dialog guard and the no-focus (body/rail) case stated as observable outcomes, not intentions? [Coverage, Spec §FR-003/005, Edge Cases]