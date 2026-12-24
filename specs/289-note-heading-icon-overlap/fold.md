# Fold: Note heading icon overlap (spec 289)

**Date**: 2026-12-13 · **Converged**: pass 1 (`converge.md`), no accepted gaps.

## Capabilities touched

| Capability | Operation | Before | After |
| --- | --- | --- | --- |
| `reading` | modified R84 (full replacement block: untitled-style stage rendering + reserved icon column) | R84 (spec 287 heading shape) | R84 (spec 289 shape) |

Header: `last folded` stays 2026-12-13 and the `slices` list prepends
`289-note-heading-icon-overlap`. No requirement added, removed or renamed.
Verification methods never enter the capability file (C-SDD-TDD: Fold
ignores method) — including the owner-directed skip of the browser lane
(D003).

## Not folded

- Nothing. Converge found no accepted gaps, so there is no
  `not folded — accepted gap` list.
- `VERSION` / `CHANGELOG.md`: the declared `patch` bump is applied in the
  pre-merge delivery commit (C-SDD-VER), not at Fold; the slice branch
  carries no number change.
