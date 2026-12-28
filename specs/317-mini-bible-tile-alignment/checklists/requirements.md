# Requirements Checklist: align the mini Bible book and chapter tiles

**Spec**: `specs/317-mini-bible-tile-alignment/spec.md` · **Created**: 2026-12-28 · **Depth**: Lite

- [ ] CHK001 Is the alignment requirement measurable as written — a 0px top delta at rest, with the rest state (scrollports at top, chevrons hidden) defined? [Clarity, Spec §FR-001, §Success Criteria]
- [ ] CHK002 Is `reading/R52`'s reserve preserved as a guard requirement rather than silently weakened, including its song-mode scope? [Consistency, Spec §FR-003, §Assumptions]
- [ ] CHK003 Are the out-of-scope surfaces enumerated — expanded book list, other sections, ≤720px phone layouts, testament seam, scrolled states — each with its reason? [Completeness, Spec §FR-004, §Edge Cases]
- [ ] CHK004 Are tile size, pitch and the ≤560px token behaviour stated as unchanged numbers, not adjectives? [Ambiguity, Spec §UI/UX]
- [ ] CHK005 Is every acceptance scenario traceable to FR-001–FR-004 and SC-001–SC-004, with at least one scenario per user story? [Coverage, Spec §User Scenarios]
- [ ] CHK006 Are the defaults that could be wrong (fix direction, seam out of scope, rest-only judgement, bump expectation) recorded as assumptions for gate 1 rather than buried in prose? [Coverage, Spec §Assumptions]
