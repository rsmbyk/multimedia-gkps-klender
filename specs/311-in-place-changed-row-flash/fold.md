# Fold: Only changed rows flash after an in-place update (spec 311)

**Capability**: `docs/spec/reading.md`
**Folded at**: 2026-12-24

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `modified` | `R85` | A save now flashes only the rows and entries whose own displayed content changed or that appeared. Added rows keep the 180ms enter and then flash with their surface cue (`row-flash` 2.6s, `tatib__flash` 1.3s). Client-only presentation state and order/position bookkeeping (order index, contents renumbering) do not count as a change, so unchanged, reordered and renumbered rows stay unflashed and keep their nodes. Reduced motion skips enter and keeps only the flash colour. Scenarios now cover editing a song, editing an entry, adding an entry, deleting an entry, deleting a sidebar row, a row with client-only state, and reduced motion. |

Before: `R1`–`R96` (96 requirements). After: `R1`–`R96` (96
requirements, no ID added, removed or renamed). Header `slices` prepends
`311-in-place-changed-row-flash`; `last folded` stays 2026-12-24. Only
`reading` was touched; the Media Library has no flash cue and is unchanged.

## Not folded

- No accepted gaps.
- `VERSION` / `CHANGELOG.md`: the declared `patch` bump is applied in the
  pre-merge delivery commit (C-SDD-VER), not at Fold; the slice branch
  carries no number change.

## Drift guard

- **Files changed in this capability**: `static/web/reading.js`
  (`quietRowSignature`, `quietRecords`, `diffQuietGroup`),
  `static/styles/design/components.css` (enter-then-flash rules) — each
  carries its delta above (R85 modified). No changed capability file lacks a
  delta.
- **Declared no behaviour change**: no — the slice changes which rows receive
  the flash cue and makes added rows flash, folded above.
