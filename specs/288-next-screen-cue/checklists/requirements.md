# Requirements Checklist: next-screen congregation cue

**Spec**: `specs/288-next-screen-cue/spec.md` · **Created**: 2026-12-13 · **Depth**: Standard

Reviewer-owned; the agent generates and never ticks. The owner ticks at gate 2; an unticked item is a change request.

- [ ] CHK001 Are both user stories and their acceptance scenarios present, with P1/P2 priorities, independent tests and the non-congregational exclusions stated? [Completeness, Spec §User Scenarios]
- [ ] CHK002 Does the trigger rule cover a blank rest, a non-text next screen, a leader/ordinary-only text screen, a `J`/`K`/`Jemaat`/`Kuria`/`Bapa`/`Inang`/`Namaposo` line, a joined `P+J:` line, the next screen starting a new entry, and a refresh/move re-evaluation? [Coverage, Spec §FR-001/FR-002/Edge Cases]
- [ ] CHK003 Is the hidden rule explicit for the last screen/no next screen, and is "not applicable" `display: none` (not opacity 0) with the cue unchanged? [Completeness, Spec §FR-002/FR-004/US2 AC3]
- [ ] CHK004 Are placement, size, stroke, painted glyph, colour and the 8px gap quantified in §UI/UX and FR-003 — 34×24 box, 34×24 SVG, 1:1, 22×17 painted, `right: 74px; bottom: 20px`, bright `var(--on)`, outside the cue and outside the button? [Ambiguity, Spec §FR-003/§UI/UX]
- [ ] CHK005 Is every SC measurable as written — visible/hidden, next-screen kinds, new entry, and the four widths with box/colour/gap/no-overflow? [Completeness, Spec §Success Criteria]
- [ ] CHK006 Is the scope limited to the template, the projector CSS/JS and the preview, with no route, view, model, migration, payload key, asset or projected-content change? [Completeness, Spec §Scope/Assumptions]
- [ ] CHK007 Is every decision either a `[NEEDS CLARIFICATION]` marker or a recorded assumption/skipped question, with zero markers remaining? [Clarity, Spec §Assumptions/Clarifications]
- [ ] CHK008 Does the preview keep both states reachable by hand — congregational and plain — on the real page and the static mock, with the mark shown/hidden as specified? [Coverage, Spec §UI/UX/preview]
- [ ] CHK009 Is the mark non-interactive with `role="img"` and its accessible label, hidden from assistive technology when not applicable, and with no visible text? [Coverage, Spec §FR-004/§UI/UX]
- [ ] CHK010 Is the placement now stated consistently in the header, US1/AC1, US2 title, FR-001/FR-002 and the key entities — right-edge control, not the corner cue — with no stale "corner cue shows" wording? [Consistency, Spec §header/§US1/§US2/§FR-001/§Key Entities]