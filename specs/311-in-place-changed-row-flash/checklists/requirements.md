# Requirements Checklist: Only changed rows flash after an in-place update

**Spec**: `specs/311-in-place-changed-row-flash/spec.md` · **Created**: 2026-12-24 · **Depth**: Lite

- [x] CHK001 Is FR-001 testable against a named element and class (sidebar row receives `row-flash` only when its own content changed)? [Completeness, Spec §Requirements]
- [x] CHK002 Does FR-003 name every source of non-content difference observed in the bug (focus/tab stops, navigation markers, earlier cue classes, inline animation styles, order index) rather than a vague "runtime state"? [Clarity, Spec §Requirements]
- [x] CHK003 Are the two surfaces named consistently, including contents-list rows that are sidebar rows and stage entries with their own flash cue? [Consistency, Spec §Key Entities]
- [x] CHK004 Are add and delete scenarios explicit that unchanged entries and renumbered contents rows must not flash? [Coverage, Spec §User Scenarios]
- [x] CHK005 Is the "earlier flash must not re-flash an unchanged row" case stated for a second save? [Coverage, Spec §Edge Cases]
- [x] CHK006 Is scope bounded to reading-shell lists, with the Media Library explicitly unchanged? [Scope, Spec §Assumptions]
- [x] CHK007 Are flash durations, enter/exit/slide timings and reduced-motion rules pinned to the existing tokens and rules? [Ambiguity, Spec §UI/UX]
- [x] CHK008 Does every success criterion name the measurement (class probe, node identity, existing focused E2E cases) without claiming an unrun full suite? [Measurability, Spec §Success Criteria]
- [x] CHK009 Is the added-row flash stated for both a new stage entry (its surface cue `tatib__flash`) and its new contents row (`row-flash`), with unchanged and renumbered neighbours required to stay unflashed? [Completeness, Spec §FR-004, §US2/AC3]
- [x] CHK010 Is the enter-then-flash sequence quantified with the existing 180ms enter and flash durations, and is reduced motion specified as skipping enter while keeping the flash colour? [Clarity, Spec §Edge Cases, §UI/UX]
- [x] CHK011 Is SC-003 measurable for the new entry, its contents row, unchanged entries and renumbered contents rows? [Measurability, Spec §Success Criteria]
- [x] CHK012 Does the spec keep existing in-place behaviour unchanged, including the `freshness-row-enter` class that existing spec 293 tests assert? [Consistency, Spec §SC-005, §Assumptions]
