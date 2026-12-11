# Specification Checklist: Dock item click keeps hidden words

**Spec**: `specs/275-dock-item-click-keeps-hidden/spec.md` · **Created**: 2026-12-11 · **Depth**: Lite

Owner ticked every item at gate 2 on 2026-12-11 ("Tick all and approve"); recorded here on that word.

- [x] CHK001 Is the flag an item click must preserve named as the state's `on` value, not as "the display state" at large? [Clarity, Spec §Clarifications]
- [x] CHK002 Does FR-001 keep today's jump, marking, centring and following so only the flag's write changes? [Completeness, Spec §Requirements]
- [x] CHK003 Is the Next band's inclusion in "item click" traced to dock/R15 rather than asserted? [Traceability, Spec §Requirements]
- [x] CHK004 Are the shown, hidden, idle and different-service cases each given an acceptance scenario? [Coverage, Spec §User Scenarios]
- [x] CHK005 Is "starting a display from idle still shows" recorded as an owner answer, not an inference? [Consistency, Spec §Assumptions]
- [x] CHK006 Are transport buttons, keys, bait chips and the projector's own moves named as out of scope with today's behaviour kept? [Coverage, Spec §Edge Cases]
- [x] CHK007 Is the single-write/no-flash requirement (FR-004) measurable in a browser — stored `on`, eye pressed state, projector showing flag? [Measurability, Spec §SC-001]
- [x] CHK008 Does the spec name the modified capabilities (`dock/R14`, `dock/R15`, `display-state/R2`) and say no new requirement is created? [Traceability, Spec §Capability]
- [x] CHK009 Are the unchanged UI/UX values (layout, motion, responsive) stated as numbers/rules rather than only "unchanged"? [Ambiguity, Spec §UI/UX]
- [x] CHK010 Is the different-service assumption surfaced for Gate 1 instead of buried? [Completeness, Spec §Assumptions]
- [x] CHK011 Are zero open clarification markers stated? [Completeness, Spec §Clarifications]
- [x] CHK012 Do SC-001–SC-003 each name an observable that fails on today's code for the hidden case? [Measurability, Spec §Success Criteria]
