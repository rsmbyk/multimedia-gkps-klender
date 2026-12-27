# Reading Checklist: Undo a deleted legacy Tata Ibadah row

**Spec**: `specs/312-undo-legacy-row-delete/spec.md` · **Created**: 2026-12-25 · **Depth**: Standard · **Ticked by the owner at gate 2, 2026-12-25 (bump minor; analysis findings A1–A2 accepted)**

- [X] CHK001 Is the legacy-row delete the only edit this slice adds to the history, stated once? [Completeness, Spec §Requirements]
- [X] CHK002 Does every acceptance scenario name the observable before/after state on stage and server? [Clarity, Spec §User Scenarios]
- [X] CHK003 Is "recreated as a `TataIbadahItem`, never a `ServiceEntry`" stated as a requirement, not only a note? [Consistency, Spec §FR-002, §SC-002]
- [X] CHK004 Are both legacy kinds (text, end_of_section) covered for undo? [Coverage, Spec §Edge Cases]
- [X] CHK005 Is the seam/position restoration stated (the row returns to its recorded place, not appended)? [Clarity, Spec §FR-002, §Edge Cases]
- [X] CHK006 Is the refused-recreate case covered (pointer unchanged, failure reported)? [Coverage, Spec §FR-003, §Edge Cases]
- [X] CHK007 Is the `ServiceEntry` undo/redo non-regression criterion stated? [Coverage, Spec §SC-003]
- [X] CHK008 Does each FR trace to `reading/R96` (modified) and to a story scenario? [Traceability, Spec §Requirements]
- [X] CHK009 Are the assumptions (new pk, endpoint name, R96 sentence removal, seam) each falsifiable in one line? [Completeness, Spec §Assumptions]
- [X] CHK010 Is the template-service case covered? [Coverage, Spec §Edge Cases]
- [X] CHK011 Is the UI/UX `n/a` justified (the pill is the existing spec 310 surface, no new visual state)? [Clarity, Spec §UI/UX]
- [X] CHK012 Are the three open markers resolvable without re-opening the spec's scope? [Ambiguity, Spec §Assumptions]
- [X] CHK013 Is the legacy-row create's request/response contract stated with its guards and error codes? [Clarity, contracts/README.md]
- [X] CHK014 Is the order restore measurable — rows at >= k shift up by 1 in both tables, every row returns to its original `order_number`? [Measurability, Spec §FR-002, research D002]
- [X] CHK015 Is the source of the original `order_number` named (a hidden input in the old-item edit form)? [Clarity, research D003]
- [X] CHK016 Does the plan name a test for every FR and SC row, with the existing undo/redo suite as the non-regression check? [Coverage, plan §Traceability]
