# Requirements Checklist: Centre the custom error card on the page

**Spec**: `specs/301-error-page-centering/spec.md` · **Created**: 2026-12-16 · **Depth**: Lite

- [ ] CHK001 Is "centred" quantified as a 0px card-centre-to-viewport-centre offset on both axes at named viewports (1440×900, 390×844)? [Measurability, Spec §FR-001, §SC-001, §UI/UX]
- [ ] CHK002 Is the before state recorded with the same numbers (dx −467.125px at 1440×900, dy 0px) so the fix's effect is checkable rather than asserted? [Completeness, Spec §UI/UX]
- [ ] CHK003 Is the shared-class scope (error card, maintenance notice, settings sign-in) stated with the sign-in screen's unchanged 88px bottom-padding asymmetry? [Clarity, Spec §FR-002, §SC-003, §Assumptions]
- [ ] CHK004 Are the unchanged surfaces named — card size/padding/copy and tokens, status routing, JSON branch, shell `body` flex rule? [Consistency, Spec §FR-002, §FR-003]
- [ ] CHK005 Does every acceptance scenario and success criterion trace to FR-001–FR-004, including the short-viewport edge case? [Coverage, Spec §User Scenarios, §Success Criteria]
- [ ] CHK006 Is the at-home home-link removal (FR-004) specified with its mechanism (`error_home` context, explicit-`False` template test), its reduced card height, and the CSRF-include boundary where the link remains? [Completeness, Spec §FR-004, §SC-004, §Edge Cases]
