# Requirements Checklist: One consistent target highlight cue

**Spec**: `specs/320-consistent-target-cue/spec.md` · **Created**: 2026-12-29 · **Depth**: Lite

- [X] CHK001 Does the spec name every surface that shares the one cue (contents row, entry header Bible, entry header song, search-result target, and the in-place save/enter flash) and name the sidebar selection tint as separate? [Completeness, Spec §US1–US5, §Assumptions]
- [X] CHK002 Is the shared cue defined with concrete timings/tokens, the at-most-one-active rule and an explicit end state (no persistent tint, no leftover class)? [Clarity, Spec §FR-001–§FR-002, §FR-012, §UI/UX]
- [X] CHK003 Does the Bible passage scenario require scrolling the target range into view and clearing the highlight after the flash, including the in-place path? [Coverage, Spec §US2, §FR-004]
- [X] CHK004 Does the song scenario state that all verses named by the entry are the target, the first named verse is scrolled into view, and legacy/empty/no-target cases are covered? [Completeness, Spec §US3, §FR-005, §FR-006, §FR-007]
- [X] CHK005 Are search-result targets covered for both full-load and in-place arrival, with the item result choosing the stage entry only and centring the contents row without a flash? [Consistency, Spec §US4, §FR-006]
- [X] CHK006 Are reduced-motion, missing-target, repeated-arrival, retarget-during-flash, single-verse, range and non-blocking edge cases addressed? [Coverage, Spec §Edge Cases, §FR-007, §FR-010, §FR-012]
- [X] CHK007 Does the spec leave sidebar selected state, contents quicklink never-selected rule and search layout unchanged while stating which `reading/R85` rules change and which stay? [Scope, Spec §FR-008, §FR-011, §US5]
- [X] CHK008 Are the UI/UX numbers pinned to shipped tokens and the chosen soft 1.8 s flash (tint, curve, 8%/40% holds, scroll margins)? [Ambiguity, Spec §UI/UX]
- [X] CHK009 Does every success criterion name an observable measurement (class state, computed animation/background, scroll position, existing focused E2E cases) without claiming an unrun full suite? [Measurability, Spec §Success Criteria]
- [X] CHK010 Is navigation behavior kept unchanged and the only URL change (song target) called out for Plan? [Clarity, Spec §FR-009, §Key Entities]
- [X] CHK011 Are all decisions answered in Clarifications, with no open markers and no silent assumptions? [Consistency, Spec §Clarifications, §Assumptions]
