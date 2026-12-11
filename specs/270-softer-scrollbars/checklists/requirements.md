# Specification Checklist: Softer scrollbars

**Spec**: `specs/270-softer-scrollbars/spec.md` · **Created**: 2026-12-10 · **Depth**: Lite

Owner ticked all 14 items by accepting at gate 2 on 2026-12-10 (chat decision); the agent
recorded the ticks verbatim — the reviewer-owned rule (SDD-15) is honoured by that provenance.

- [x] CHK001 Does FR-001 name the flat 4px drawing for every surface class (shell, dock, projector) rather than only the reading shell? [Completeness, Spec §Requirements]
- [x] CHK002 Is the boundary between padded scrollers (FR-004) and edge-to-edge scrollers (FR-005) explicit, with the inventoried panes named? [Clarity, Spec §Requirements]
- [x] CHK003 Is "dim slightly" replaced by a contrast band and pinned hexes in every theme? [Ambiguity, Spec §UI/UX]
- [x] CHK004 Is "about 1 s" after scrolling measurable in a browser without a mock clock? [Measurability, Spec §FR-003]
- [x] CHK005 Are mini sidebar, chapter rail, bait strip, preview tabs and edit toasts each covered as hidden with no reserved lane? [Coverage, Spec §Edge Cases]
- [x] CHK006 Are specs 152/244 seating and the no-lane-when-fitting Transfers rule preserved in words? [Consistency, Spec §FR-006]
- [x] CHK007 Does the spec say reading/R78 is new while projector/R9 and the Transfers rule are modified, not renumbered? [Traceability, Spec §Capability]
- [x] CHK008 Are lane width, each padding swap, resting/hover hexes and ratios given as values rather than adjectives? [Measurability, Spec §UI/UX]
- [x] CHK009 Are the owner decisions (hybrid over hand-rolled, 3px, brighten-while-scrolling) recorded with provenance? [Consistency, Spec §Clarifications]
- [x] CHK010 Is the Chrome overlay impossibility stated as researched fact, with the hand-rolled alternative's risk priced? [Coverage, Spec §Assumptions]
- [x] CHK011 Are keyboard, touch, drag, programmatic and document scrolling all covered under the brighten rule? [Coverage, Spec §US1]
- [x] CHK012 Is zero open clarification markers and zero skipped questions stated? [Completeness, Spec §Clarifications]
- [x] CHK013 Does SC-002 name the panes and the Δ0 observation instead of "does not shift"? [Measurability, Spec §Success Criteria]
- [x] CHK014 Is the standard-properties (no `::-webkit-scrollbar`) path's resting-tone-only behaviour stated? [Coverage, Spec §Edge Cases]
