# Picker menu backdrop checklist

**Spec**: `specs/277-picker-menu-backdrop/spec.md` · **Created**: 2026-12-11 · **Depth**: Standard

- [ ] CHK001 Is "backdrop" defined as the modal's scrim (`::backdrop` + `--backdrop`) so the menu cannot be read as a panel behind the menu? [Clarity, Spec §intro/Assumptions]
- [ ] CHK002 Are every picker in scope named (Book, Chapter, From verse, To verse, Song) and the date calendar explicitly excluded? [Completeness, Spec §US1/Edge Cases]
- [ ] CHK003 Are the light and dark scrim values given as numbers, identical to `dialog.editor::backdrop`, rather than "similar"? [Clarity, Spec §UI/UX/FR-002]
- [ ] CHK004 Is the 190ms `modal-backdrop-in` animation stated, and reduced motion declared as `animation: none` with the colour kept? [Measurability, Spec §US3/FR-003]
- [ ] CHK005 Is the visual-only nature stated: geometry, options, keyboard, Escape and outside-click dismissal unchanged, and the modal stays open? [Consistency, Spec §FR-004]
- [ ] CHK006 Is the outside-click behaviour explained as the browser's existing popover dismissal, with no new pointer handling? [Clarity, Spec §FR-006]
- [ ] CHK007 Is the scope boundary stated — the date calendar and other popovers outside `.editor__picker-menu` unchanged — so the slice cannot widen? [Consistency, Spec §FR-005/Edge Cases]
- [ ] CHK008 Does each success criterion name its check, including the red-without-the-rule and green-with-it evidence? [Measurability, Spec §SC-001–SC-004]
- [ ] CHK009 Are the before/after luminance numbers tied to the same clip and the scrim's coverage, so the reader can see why the drop is less than the token alpha? [Measurability, Spec §SC-004]
- [ ] CHK010 Is the narrow-viewport and flip-above case covered without claiming a new breakpoint? [Coverage, Spec §Edge Cases]
- [ ] CHK011 Is the slice number's provenance recorded (277, because 275 and 276 were claimed by other branches)? [Completeness, Spec §Assumptions]
- [ ] CHK012 Is the card/board linkage recorded (ITEM-301, spec 277, branch `feat/277-picker-menu-backdrop`)? [Completeness, Spec §Links]

No item is ticked by the agent; the owner ticks them at gate 2.