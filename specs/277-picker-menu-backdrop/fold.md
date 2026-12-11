# Fold: Picker menus inside the entry modal get the modal's backdrop

**Capability**: `docs/spec/reading.md`
**Folded at**: 2026-12-11

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `modified` | `reading/R59` | A picker menu's `::backdrop` SHALL be the modal's scrim at half strength — the `--backdrop` token at 50% (`color-mix(in srgb, var(--backdrop) 50%, transparent)`) and the `modal-backdrop-in` 190ms animation — and SHALL NOT animate under `prefers-reduced-motion: reduce`; the menu's geometry, options and dismissal are unchanged. Attribution gains `277-picker-menu-backdrop` rev. 2; a half-strength scrim scenario is added. R59's search/filter/keyboard/scrollport/dismissal rules are otherwise untouched. |

Not folded — none. Converge found no slice-specific gap; the full module is deferred to the push
step and the known ITEM-174 red is pre-existing and outside R59.

## Rev 2 — 2026-12-11 half strength

The full-strength version committed at `d1d07caa` is superseded by this revision. The rule is
`color-mix(in srgb, var(--backdrop) 50%, transparent)` (same RGB, half alpha): dark
`rgba(0, 0, 0, 0.339216)` against the dialog's `0.68`; light `rgba(20, 20, 18, 0.260784)` against
`0.52` (8-bit quantized). The R59 text and the scrim scenario are updated in place; no R<n>
added, removed, renumbered or reused. The d1d07caa luminance (`2638.93` dark / `33115.9` light)
is the "before"; rev. 2 half is `3443.08` / `39667.3` (no backdrop `7812.6` / `59765.6`). The
full-strength evidence stays visible in the spec/plan history; the current target is half.

Header: `last folded` already 2026-12-11 (unchanged); `277-picker-menu-backdrop` prepended to the
slices list. Counts: R59 modified in place — no R<n> added, removed, renumbered or reused.

## Drift guard

- **Files changed in this capability**: `docs/spec/reading.md` (R59 block + header only).
- **Declared no behaviour change**: no — this slice deliberately changes the visual layer
  (FR-001–FR-003); functional behaviour (geometry, options, keyboard, dismissal) is unchanged.
- Every behaviour-changing file in the slice (`components.css`, `test_entry_pickers.py`) is
  accounted for by the R59 delta; nothing in the capability changed without a delta.