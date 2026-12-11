# Fold: Discard Use template progress from the leave confirmation

**Capability**: `docs/spec/reading.md`
**Folded at**: 2026-12-11

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `modified` | `reading/R67` | The leave confirmation now also offers **Discard** (filled danger button immediately left of cancel/Stay), states that Discard clears the saved progress, and Discard clears the whole record and closes; **Leave** keeps the record. Attribution now `(specs 255, 274)`; a Discard scenario added. R65 (clean close, resume) unchanged and not re-folded. |

Not folded — accepted gap: Converge G1 (Escape route not showing the confirmation) is a
pre-existing failure tracked as ITEM-294; it is not this slice's behaviour change, so R67's
Escape route wording is neither added nor altered here.

Header: `last folded` already 2026-12-11 (unchanged); `274-discard-use-template-progress`
prepended to the slices list. Counts: R67 modified in place — requirement count unchanged
(no R<n> added, removed, renumbered or reused).

## Drift guard

- **Files changed in this capability**: `docs/spec/reading.md` (R67 block + header only).
- **Declared no behaviour change**: no — this slice deliberately changes behaviour (FR-003),
  declared in the delta above.
- Every behaviour-changing file in the slice (`_generate_modal.html`, `generate.js`) is
  accounted for by the R67 delta; nothing in the capability changed without a delta.
