# Reading Checklist: mobile reading layout revamp

**Spec**: `specs/296-mobile-reading-layout/spec.md` · **Created**: 2026-12-14 · **Depth**: Deep

- [ ] CHK001 Are all owner-walked surfaces covered (toolbar identity, Alkitab books/chapters, Kidung lists+verses, Tata Ibadah services/stage, Media Library, editors/modals, Preview gaps, Generate-by-inheritance, pickers) with no surface silently dropped? [Completeness, Spec §Scope]
- [ ] CHK002 Is every requirement testable without naming an implementation (gesture, surface, outcome, width)? [Clarity, Spec §Requirements]
- [ ] CHK003 Are the six `[NEEDS CLARIFICATION]` markers the only open owner decisions, each with a stated assumption? [Completeness, Spec §Clarifications]
- [ ] CHK004 Are ambiguous adjectives (fits, kinda broken, good pickers) quantified into viewport sizes, target sizes, and reachability? [Ambiguity, Spec §UI/UX]
- [ ] CHK005 Does every FR cite the capability it modifies (`reading/R14`, `R17`, `R19`, `R40`, `R41`, `R66`, `R10`) or name the new behaviour for Fold? [Traceability, Spec §Requirements]
- [ ] CHK006 Are guardrails (R13 wrap, R15 landing centre, R36 Generate, R44 desktop mini, above-720px behaviour) stated as requirements, not hopes? [Coverage, FR-018]
- [ ] CHK007 Are all states reachable in the preview (rest, pressed, sheet open, gap revealed, selected, disabled/no-data, keyboard-open, reduced motion)? [Coverage, Spec §UI/UX]
- [ ] CHK008 Are edge cases covered: crossing 720px mid-state, hold-cancel-into-scroll, locked/pending rows, protected media files, 150-chapter and 176-verse extremes, landscape/short viewports? [Coverage, Spec §Edge Cases]
- [ ] CHK009 Is the verification split honest about emulation limits (keyboard, dvh, sticky hover need hardware) rather than claiming E2E proves them? [Consistency, SC-006]
- [ ] CHK010 Does the spec forbid behaviour changes (endpoints, saves, cascades) explicitly so gesture work cannot smuggle semantics? [Consistency, FR-018]
- [ ] CHK011 Is the slice's size addressed — one pack folding coherently into `reading`, with the split-by-story option recorded before gate 1 if the owner judges it too large? [Completeness, SDD-26]
- [ ] CHK012 Are research claims (Material sheets/menus/date variants, HIG list sizing) cited so Plan's `research.md` can adopt them without re-deriving? [Provenance, Spec §Research]
