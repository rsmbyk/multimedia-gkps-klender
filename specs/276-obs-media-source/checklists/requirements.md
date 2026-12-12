# Media source checklist: show service media in the OBS media scenes

**Spec**: `specs/276-obs-media-source/spec.md` · **Created**: 2026-12-11 · **Depth**: Standard

- [ ] CHK001 Is the new source specified as a separate page from the caption overlay, with the overlay's R6 behaviour unchanged for text screens? [Consistency, Spec §Introduction/FR-001]
- [ ] CHK002 Does every navigation method that can move the dock pointer (row click, arrows, strips, recenter, Go To selection, back to picker) route through the playing-video guard, with no unguarded path? [Completeness, Spec §US2/FR-010]
- [ ] CHK003 Is the guard's trigger defined only as *playing* (not cued or paused), with confirm = pause-and-switch and Escape/cancel = stay stated? [Clarity, Spec §FR-010/Edge Cases]
- [ ] CHK004 Is per-entry memory complete — page, video position, fit, pan — with its reset rules on file replacement, entry deletion and page change? [Completeness, Spec §FR-003/FR-015]
- [ ] CHK005 Is "returning to an entry never auto-resumes" stated against the opposing scene-entry restart rule, so the two triggers cannot be conflated? [Consistency, Spec §FR-004/FR-008]
- [ ] CHK006 Are the deck and video contain-fit exclusions stated as deliberate divergences from the projector, not oversights? [Consistency, Spec §FR-007/FR-011/Assumptions]
- [ ] CHK007 Are fit modes, the two-row transport and the conditional pad row given as numbers in UI/UX (sizes, morph timing, deadzone, top speed) rather than adjectives? [Clarity, Spec §UI/UX]
- [ ] CHK008 Does the spec state what does not change: entry list, expanded entries, caption overlay, room projector, two-computer operation, Saturday preparation? [Consistency, Spec §Introduction/FR-017]
- [ ] CHK009 Are the missing-bytes states (transparent source, dock-visible ready/downloading/missing) specified for both Saturday-prepared and mid-service-uploaded files? [Coverage, Spec §US3/FR-005/FR-006]
- [ ] CHK010 Is the live-update path specified in both halves — entry metadata within the existing poll, bytes via dock reconcile — with entry-keyed (not SHA-keyed) standby? [Coverage, Spec §FR-019/FR-006]
- [ ] CHK011 Does each success criterion name its check, including how OBS-only signals (scene/active events, autoplay with sound) are verified? [Measurability, Spec §SC-001–SC-006]
- [ ] CHK012 Are the spike-verifiable unknowns marked as questions with the requirement each blocks, rather than written as settled facts? [Completeness, Spec §Open questions]
- [ ] CHK013 Is the preview obligation recorded as live (the slice changes what fetches), with chat mockups explicitly not counting as the preview? [Compliance, Spec §UI/UX]
- [ ] CHK014 Is the capability home of the new requirements (overlay vs reading, for the dock half) named as a Plan decision instead of assumed? [Ambiguity, Spec §Assumptions]
