# Requirements Checklist: Editing a settled fill-in reopens its form filled

**Spec**: `specs/280-edit-fill-in-prefill/spec.md` · **Created**: 2026-12-12 · **Depth**: Standard

Reviewer-owned; the owner ticked all items at Gate 2 on 2026-12-12. The agent does not tick.

Focus areas: completeness of the four kinds, the blank/guard states, media's companion
dependency, and the heading question left for Clarify.

- [x] CHK001 Is every FR-001 kind (text, song, passage, media) spelled out field by field, with no kind left to "and so on"? [Completeness, Spec §Requirements]
- [x] CHK002 Is FR-002's source of values (validate echo, seven-day draft) named for both the in-dialog and restored cases? [Completeness, Spec §Requirements]
- [x] CHK003 Are the never-settled (blank Set) and other-template (no prefill) states specified as requirements, not just scenarios? [Completeness, Spec §Requirements]
- [x] CHK004 Does every user story carry why-priority, an independent test and Given/When/Then scenarios? [Completeness, Spec §User Scenarios]
- [x] CHK005 Is "filled" defined measurably per kind (exact label formats, ticked IDs, trigger labels, hidden hash) rather than as an adjective? [Ambiguity, Spec §UI/UX]
- [x] CHK006 Is the media preselection's behaviour without the companion reachable and stated? [Coverage, Spec §Edge Cases]
- [x] CHK007 Are deleted-since-settling song/passage resources covered without a crash requirement? [Coverage, Spec §Edge Cases]
- [x] CHK008 Is the validation-error re-render state (values that still resolve stay filled) covered for a reopened form? [Coverage, Spec §User Scenarios]
- [x] CHK009 Is the dirty/clean snapshot state of a filled form specified (filled = clean, editing = dirty)? [Coverage, Gap]
- [x] CHK010 Do FR-001…FR-006, SC-001…SC-006 and US1…US3 use one vocabulary (settled, fill-in, Edit/Set) with no drift into entry-edit terms? [Consistency, Spec §Requirements]
- [x] CHK011 Is it unambiguous that no new endpoint, payload key or stored record is introduced (FR-006) while the form request still carries the values? [Clarity, Spec §Requirements]
- [x] CHK012 Are the two `[NEEDS CLARIFICATION]` markers the only open questions, each about a decision the owner must make (heading, media scope)? [Completeness, Spec §Clarifications]
- [x] CHK013 Is every SC measurable by the named test or inspection, with file and function? [Traceability, Spec §Success Criteria]
- [x] CHK014 Are assumptions (choice out of scope, validation form not entry edit, bump patch) recorded where the request was silent? [Completeness, Spec §Assumptions]
