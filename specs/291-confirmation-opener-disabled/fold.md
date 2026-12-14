# Fold: Confirmation buttons stay enabled while their dialog is open (spec 291)

**Date**: 2026-12-14 · **Converged**: pass 1 (`converge.md`), no accepted gaps.

## Capabilities touched

| Capability | Operation | Before | After |
| --- | --- | --- | --- |
| `reading` | added `R86` (full block with four scenarios) | no confirmation-button lock requirement | `R86` states the opener and accept invariants, the five applicable surfaces, the reopen gate, and the three exclusions |

Header: `last folded` moves from 2026-12-13 to 2026-12-14; the `slices` list
prepends `291-confirmation-opener-disabled`. No existing requirement was
removed or renumbered; `R36`, `R41`, `R47` and `media-library/R9` remain
unchanged contexts, and verification methods never enter the capability file.

## Not folded

- Nothing. Converge found no accepted gaps, so there is no
  `not folded — accepted gap` list.
- `VERSION` / `CHANGELOG.md`: the declared `patch` bump is applied in the
  pre-merge delivery commit (C-SDD-VER), not at Fold; the slice branch carries
  no number change.
- Board: the card moves to `In progress` at Fold because no PR exists yet. The
  `In review` move waits for the push that opens the PR (C-SDD-BOARD).
