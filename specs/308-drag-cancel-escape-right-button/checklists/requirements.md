# Reading Checklist: Escape or right-click cancels a reorder drag

**Spec**: `specs/308-drag-cancel-escape-right-button/spec.md` · **Created**: 2026-12-23 · **Depth**: Lite · **Ticked by the owner at gate 2, 2026-12-23**

- [X] CHK001 Is the cancel trigger defined for both engines — Escape key and right-button press — with the grabbed state as the precondition? [Completeness, Spec §US1, §US2]
- [X] CHK002 Does every acceptance scenario name the observable aftermath — order, numbers, ghost, posted write? [Clarity, Spec §User Scenarios]
- [X] CHK003 Is "cancelled" distinguished from "dropped" and from "abandoned by the browser" for both lists? [Consistency, Spec §US1–§US3]
- [X] CHK004 Is the no-drag case specified, so Escape keeps its existing owners (R14, R20, dialogs)? [Completeness, Spec §Edge Cases]
- [X] CHK005 Are the keyboard arrow moves explicitly out of the cancel's reach, with the reason given? [Clarity, Spec §Assumptions]
- [X] CHK006 Is the context-menu suppression scoped to the grab, and stated as such? [Consistency, Spec §FR-002, §FR-004]
- [X] CHK007 Is the release after a cancel specified (no drop, no quicklink, no editor)? [Completeness, Spec §US1/AC2]
- [X] CHK008 Are the unchanged measures — 44px verse collapse, ghost at row size, 3px dead zone — carried with numbers rather than adjectives? [Clarity, Spec §UI/UX]
- [X] CHK009 Is the phone-width behaviour stated (no Escape/right button; hold unchanged; abandoned drag restores)? [Coverage, Spec §UI/UX]
- [X] CHK010 Does each FR trace to exactly one capability modification (R40 or R60)? [Traceability, Spec §Requirements]
- [X] CHK011 Is the "nothing posted, nothing to undo server-side" premise stated where a reader can check it? [Completeness, Spec §Assumptions]
- [X] CHK012 Are hymn verses and the single-verse grip named as having nothing to cancel? [Coverage, Spec §US2/AC4]
