# Fold: Dock item click keeps hidden words

**Slice**: `specs/275-dock-item-click-keeps-hidden`
**Date**: 2026-12-11
**Converge**: pass 1, converged (see `converge.md`)

## Capabilities touched

| Capability | Operation | Detail |
| --- | --- | --- |
| `dock` | modified `R14` | Item clicks now also keep the shown/hidden flag; one scenario added ("an item click keeps the words hidden") |
| `dock` | modified `R15` | The item-click following trigger (Next band included) names the flag rule |
| `display-state` | modified `R2` | An item-click move carries `on` through in one write; its `show` broadcast carries `on`, absent reads as shown; one scenario added |

## Counts

| File | Requirements before → after | Scenarios before → after |
| --- | --- | --- |
| `docs/spec/dock.md` | 21 → 21 (R1–R21, none renumbered) | 82 → 83 |
| `docs/spec/display-state.md` | 3 → 3 (R1–R3, none renumbered) | 15 → 16 |

Both headers moved `last folded` to 2026-12-11 and prepended `275-dock-item-click-keeps-hidden`
to `slices`. No requirement was removed, renamed or added; no behaviour outside the two
item-click branches changed, so nothing is `not folded — accepted gap`.
