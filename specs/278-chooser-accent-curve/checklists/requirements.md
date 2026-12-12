# The Generate chooser accent curve checklist

**Spec**: `specs/278-chooser-accent-curve/spec.md` · **Created**: 2026-12-12 · **Depth**: Standard

- [ ] CHK001 Is the marker defined as the row's own left border on a full-size transparent
      layer, not a 3px box clipped by the row? [Clarity, Spec §FR-001/Research]
- [ ] CHK002 Are chosen, pending-selected and unchosen rows all named, with the marker
      chosen-only? [Completeness, Spec §US1/AC2–AC3/FR-002]
- [ ] CHK003 Are the values numeric — 3px, 10px, full-size within 0.5px, opacity 1/0 — in
      both themes? [Measurability, Spec §UI/UX/SC-001–SC-002]
- [ ] CHK004 Is the notification's 3px/10px construction cited by file and line, and is the
      profile comparison within 1px? [Clarity, Spec §intro/SC-003/Research]
- [ ] CHK005 Is the visual-only nature stated — geometry, content, states, 1px divider and
      the chooser behaviour unchanged, no route/server/colour literal? [Consistency,
      Spec §FR-003/Exit Gate]
- [ ] CHK006 Does each success criterion name its check, including the base-vs-slice
      red-for-red evidence for the new test? [Measurability, Spec §SC-004/Plan]
- [ ] CHK007 Is the scope boundary stated — no other chooser row, dialog or surface changes —
      so the slice cannot widen? [Consistency, Spec §Edge Cases/FR-003]
- [ ] CHK008 Is the reduced-motion behaviour stated as the final state with no extra motion? [Measurability, Spec §Edge Cases]
- [ ] CHK009 Is the preview's static limitation and the live `/tatib/332/` route limitation
      recorded, with the e2e as the real-page evidence? [Completeness, Spec §Assumptions/Preview README]
- [ ] CHK010 Is the card/board linkage recorded (ITEM-302, spec 278, branch
      `feat/278-chooser-accent-curve`) and the bump declared (patch 1.41.2)? [Completeness, Spec §Links/Plan]
- [ ] CHK011 Is the slice number's provenance recorded (278, because 277 is the newest on
      origin/develop)? [Completeness, Spec §Assumptions]
- [ ] CHK012 Does the analysis carry fresh sha256 hashes of every artifact it read, with no
      stale hash after a correction? [Completeness, Analysis]

No item is ticked by the agent; the owner ticks them at gate 2.
