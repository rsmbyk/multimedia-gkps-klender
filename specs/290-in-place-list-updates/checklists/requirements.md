# Reading Checklist: in-place list updates

**Spec**: `specs/290-in-place-list-updates/spec.md` · **Created**: 2026-12-14 · **Depth**: Lite

- [ ] CHK001 Is the current whole-region refresh traced to its mechanism — `editor:saved` → `navigate(kind:'refresh')` writing the stage (R61), entries' `viewUpdate` wait, and the library's `replaceChildren()` render — before any fix? [Completeness, Spec §US1–US3]
- [ ] CHK002 Is "no placeholder" measurable as zero sampled `.pv-placeholder` frames between save and settle, not as a visual adjective? [Clarity, Spec §SC-001]
- [ ] CHK003 Is "unchanged rows survive" measurable as identical DOM nodes (marked probe row), on sidebar, stage and library? [Clarity, Spec §SC-002]
- [ ] CHK004 Are enter, edited, left and moved each covered for sidebar rows, stage entries and library files? [Coverage, Gap]
- [ ] CHK005 Is the destination-create boundary (specs 209/225/234 keep navigating) stated so FR-001 cannot be read as covering them? [Consistency, Spec §FR-008, §Clarifications]
- [ ] CHK006 Is R61's stage-writing placeholder rule amended only for same-page refreshes, with rail/row navigation untouched? [Consistency, Spec §FR-001]
- [ ] CHK007 Is reduced motion specified for every motion (no travel, flash colour may remain)? [Coverage, Spec §FR-007]
- [ ] CHK008 Are the motion numbers (180ms enter, 150ms exit, 200ms slide, existing flashes) tied to shipped tokens/recipes rather than invented? [Ambiguity, Spec §UI/UX]
- [ ] CHK009 Is the exit-then-remove ordering safe against a superseding click mid-animation (no stranded invisible row)? [Coverage, Spec §Edge Cases]
- [ ] CHK010 Is every functional requirement traced to at least one scenario and one success criterion? [Coverage, Spec §Requirements]
