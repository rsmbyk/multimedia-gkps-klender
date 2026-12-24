# Fold: Media Library file-row actions and click-to-preview (spec 282)

**Date**: 2026-12-13 · **Converged**: pass 1 (`converge.md`), no accepted gaps.

## Capabilities touched

| Capability | Operation | Before | After |
| --- | --- | --- | --- |
| `media-library` | added R9 (full block with scenarios) | R1–R8 (R8 out of order by landing) | R1–R9 |
| `reading` | modified R81 (Media Library file-list exception, paragraph + song-page scenario line) | R81 stated each file row's buttons as one stop | R81 excepts the file list per spec 282; all other clusters unchanged |

Headers: both files move `last folded` to 2026-12-13 and prepend
`282-media-row-hover-preview` to `slices`. No requirement removed or renamed; R81's
`R<n>` is preserved.

## Not folded

- Nothing. Converge found no accepted gaps, so there is no `not folded — accepted gap` list.
- `VERSION` / `CHANGELOG.md`: the declared `minor` bump is applied in the pre-merge
  delivery commit (C-SDD-VER), not at Fold; the slice branch carries no number change.
