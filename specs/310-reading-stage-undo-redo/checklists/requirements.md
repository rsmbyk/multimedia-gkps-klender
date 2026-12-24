# Reading Checklist: Undo and redo on the open service and song reading stage

**Spec**: `specs/310-reading-stage-undo-redo/spec.md` · **Created**: 2026-12-24 · **Depth**: Standard · **Ticked by the owner at gate 2, 2026-12-24 (bump minor; analysis findings A1–A4 accepted)**

- [X] CHK001 Is the set of history-recording saves enumerated without remainder, once Clarify closes the first marker? [Completeness, Spec §Requirements]
- [X] CHK002 Does every acceptance scenario name the observable before/after state on stage and server? [Clarity, Spec §User Scenarios]
- [X] CHK003 Is "recorded" distinguished from "attempted" for rejected, refused and failed saves? [Consistency, Spec §FR-002, §FR-008]
- [X] CHK004 Are the lifetime rules complete — navigation kinds, reload, tab close, back/forward-cache restore? [Coverage, Spec §FR-001]
- [X] CHK005 Is the cluster's hidden-at-rest rule measurable (no layout, no Tab stop) rather than "small"? [Ambiguity, Spec §FR-005, §SC-002]
- [X] CHK006 Are the freshness-badge interactions stated for show, hide-without-navigation, and reload-from-badge? [Coverage, Spec §FR-006, §US3]
- [X] CHK007 Is the new-edit-after-undo branch (redo discarded) stated once and traced? [Consistency, Spec §FR-004]
- [X] CHK008 Are the UI/UX numbers frozen — 34px line, 28px buttons, 10px radius, phone-width behaviour? [Clarity, Spec §UI/UX]
- [X] CHK009 Is the Bible-page exclusion absolute (never paints, arrival discards)? [Coverage, Spec §FR-009]
- [X] CHK010 Does each FR trace to the new `reading` capability requirement and to a story scenario? [Traceability, Spec §Requirements]
- [X] CHK011 Are the assumptions (multi-level stack, reload empties, disabled-direction rendering) each falsifiable in one line? [Completeness, Spec §Assumptions]
- [X] CHK012 Is the editor-enabled perimeter stated — who can ever hold history? [Coverage, Spec §Edge Cases]
