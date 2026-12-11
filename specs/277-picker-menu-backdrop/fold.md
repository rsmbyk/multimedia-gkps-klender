# Fold: Picker menus inside the entry modal get the modal's backdrop

**Capability**: `docs/spec/reading.md`
**Folded at**: 2026-12-11

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `modified` | `reading/R59` | A picker menu's `::backdrop` SHALL be the modal's own scrim — the `--backdrop` token and the `modal-backdrop-in` 190ms animation — and SHALL NOT animate under `prefers-reduced-motion: reduce`; the menu's geometry, options and dismissal are unchanged. Attribution gains `277-picker-menu-backdrop`; a scrim scenario is added. R59's search/filter/keyboard/scrollport/dismissal rules are otherwise untouched. |

Not folded — none. Converge found no slice-specific gap; the full module is deferred to the push
step and the known ITEM-174 red is pre-existing and outside R59.

Header: `last folded` already 2026-12-11 (unchanged); `277-picker-menu-backdrop` prepended to the
slices list. Counts: R59 modified in place — no R<n> added, removed, renumbered or reused.

## Drift guard

- **Files changed in this capability**: `docs/spec/reading.md` (R59 block + header only).
- **Declared no behaviour change**: no — this slice deliberately changes the visual layer
  (FR-001–FR-003); functional behaviour (geometry, options, keyboard, dismissal) is unchanged.
- Every behaviour-changing file in the slice (`components.css`, `test_entry_pickers.py`) is
  accounted for by the R59 delta; nothing in the capability changed without a delta.