# Media upload checklist: upload a media entry file without the companion

**Spec**: `specs/273-upload-media-without-companion/spec.md` · **Created**: 2026-12-11 · **Depth**: Standard

- [ ] CHK001 Is the companion-free path described as a fallback that leaves the companion-present flow byte-identical, so an implementer cannot quietly reroute every upload to the cloud? [Consistency, Spec §intro/FR-006]
- [ ] CHK002 Does every user story state where the bytes are between the browser and the projector computer, or carry an explicit [NEEDS CLARIFICATION] marker instead of a silent assumption? [Completeness, Spec §US1/FR-002/FR-003]
- [ ] CHK003 Is "an entry whose bytes exist nowhere" defined as the failure this slice must prevent, with the observable refusal (dialog open, file retained, no entry) named? [Clarity, Spec §FR-003/FR-008]
- [ ] CHK004 Are the five families, the 200 MB limit and malformed-file refusal covered on the companion-free path, not only on today's companion path? [Coverage, Spec §FR-004/FR-005/Edge Cases]
- [ ] CHK005 Is the family-determination authority without the companion named, rather than leaving extension, MIME and signature checks ambiguous? [Ambiguity, Spec §FR-004]
- [ ] CHK006 Does the spec cover the companion dying mid-flow (after choose, before save) and the bytes-changed-between-inspect-and-save case? [Coverage, Spec §Edge Cases]
- [ ] CHK007 Is the seven-day expiry consequence stated for a file no companion fetches in time, so "uploaded" cannot be misread as "kept forever"? [Clarity, Spec §US1/Assumptions]
- [ ] CHK008 Are the unconfigured-destination and destination-failure outcomes specified with the exact observable state of dialog and entry? [Coverage, Spec §FR-008/Edge Cases]
- [ ] CHK009 Does the spec state what does not change (entry identity, projector/dock reading, library tab inventory, cleanup) so the change cannot widen silently? [Consistency, Spec §intro/FR-006/FR-007]
- [ ] CHK010 Are the UI/UX numbers measured from the preview (spec 271's geometry for the unchanged boxes, new states measured at preview build) rather than asserted? [Ambiguity, Spec §UI/UX]
- [ ] CHK011 Is the verification split (test/inspection/manual) assignable per success criterion, with SC-001/SC-002 demonstrable end to end with the companion down? [Measurability, Spec §Success Criteria]
- [ ] CHK012 Is the version bump, card ID and new capability requirement (`media-library/R8`) declared once, with numbers never reused? [Completeness, Spec §Assumptions]
