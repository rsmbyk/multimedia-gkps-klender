# Fold: idle-poll redraw guard (spec 283)

**Date**: 2026-12-13 · **Converged**: pass 1 (`converge.md`), no accepted gaps.

## Capabilities touched

| Capability | Operation | Before | After |
| --- | --- | --- | --- |
| `media-library` | added R10 (full block with scenarios) | R1–R9 | R1–R10 |

Header: `last folded` stays 2026-12-13 (282 folded the same day); `slices` prepends
`283-library-poll-blink`. No requirement removed, renamed or renumbered. `reading/R81` is
unchanged by this slice (the file list's keyboard model is 282's; this slice only stops
its nodes being rebuilt under the focus).

## Not folded

- Nothing. Converge found no accepted gaps.
- `VERSION` / `CHANGELOG.md`: the declared `patch` bump is applied in the pre-merge
  delivery commit (C-SDD-VER), not at Fold.
