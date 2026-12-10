# Media entry editing checklist: replace the file on a media entry

**Spec**: `specs/271-replace-media-entry-file/spec.md` · **Created**: 2026-12-10 · **Depth**: Standard

- [ ] CHK001 Does FR-001 make the replacement picker discoverable from the existing Edit action, without requiring the owner to learn a new entry point? [Completeness, Spec §US1/FR-001]
- [ ] CHK002 Are both replacement sources (Media Library and upload) described with the same selection, registration and save path as create, so the owner cannot reach a half-supported one? [Completeness, Spec §FR-002/FR-003]
- [ ] CHK003 Is the old-file outcome stated as a non-destructive default and separated from any future deletion, so "keep" is not silently read as "delete"? [Clarity, Spec §US3/FR-004]
- [ ] CHK004 Does every scenario cover the missing-current-file case, not only the happy path? [Coverage, Spec §US2/Edge Cases]
- [ ] CHK005 Are the five families and a family change covered, rather than assuming an image stays an image? [Coverage, Spec §Edge Cases/FR-005]
- [ ] CHK006 Is the failure path (library unavailable, un-inspectable file, stale version) specified with the observable state of the entry and dialog? [Coverage, Spec §FR-007/FR-008]
- [ ] CHK007 Are the UI/UX numbers measured from the preview rather than inferred from the create form? [Ambiguity, Spec §UI/UX]
- [ ] CHK008 Does the spec state what does not change (position, title, kind, projector rest, library cleanup) so a later implementer cannot widen the change? [Consistency, Spec §intro/FR-005]
- [ ] CHK009 Is the superseded spec 103 rule named and marked, rather than left conflicting with the new behavior? [Consistency, Spec §Clarifications]
- [ ] CHK010 Is the verification split (test/inspection/manual) assignable per success criterion, with at least one real check per SC? [Measurability, Spec §Success Criteria]
- [ ] CHK011 Does the spec avoid promising cloud/other-computer files as replacement sources, which the local companion cannot provide? [Clarity, Spec §Assumptions]
- [ ] CHK012 Is the version bump and card ID declared once, with the rule that a later slice cannot reuse the number? [Completeness, Spec §Assumptions]
