# Media Library Checklist: share a local file with no server identity (spec 285)

**Spec**: `specs/285-share-unregistered-media/spec.md` · **Created**: 2026-12-13 · **Depth**: Lite

- [ ] CHK001 Is the root cause named with evidence — the 15-files/11-identities join and the live 404-HTML vs 200-JSON pair? [Completeness, Spec §Introduction]
- [ ] CHK002 Is "share works for an unregistered file" measurable (identity created, 200 JSON, no alert) rather than a visual claim? [Clarity, Spec §US1, §SC-001]
- [ ] CHK003 Are before/after alert strings stated verbatim for each refusal layer? [Clarity, Spec §UI/UX]
- [ ] CHK004 Are all five view-controlled refusals (400/403/404/405/409) plus the unchanged 503 enumerated with their exact `error` sentences? [Coverage, Spec §FR-002, §FR-003, §US2]
- [ ] CHK005 Is the below-view refusal (CSRF/proxy/500 HTML) covered by the client reader, distinct from the view's JSON answers? [Coverage, Spec §FR-005, §US2 AC2]
- [ ] CHK006 Is the conflict case bounded so disagreeing metadata never starts an upload? [Coverage, Spec §US1 AC3, §FR-002]
- [ ] CHK007 Is the no-metadata caller path preserved for registered files, and its unknown-sha answer stated? [Consistency, Spec §FR-004, §Edge Cases]
- [ ] CHK008 Is the null-expiry share row's treatment decided consistently with `live_share`? [Consistency, Spec §FR-006]
- [ ] CHK009 Are the two `[NEEDS CLARIFICATION]` markers the only open questions, each with its deciding options named? [Ambiguity, Spec §Edge Cases]
- [ ] CHK010 Is the patch bump recorded as an expectation rather than a gate-1 decision? [Ambiguity, Spec §Assumptions]
- [ ] CHK011 Is every functional requirement traced to at least one scenario? [Coverage, Spec §Requirements]
