# Fold: Share a local file that has no server identity yet (spec 285)

**Date**: 2026-12-13 · **Converged**: pass 1 (`converge.md`), no accepted gaps.

## Capabilities touched

| Capability | Operation | Before | After |
| --- | --- | --- | --- |
| `media-library` | added R11 (full block with scenarios) | R1–R10 | R1–R11 |

Header: `last folded` stays 2026-12-13 (today, as spec 282 left it) and the `slices`
list prepends `285-share-unregistered-media`. No requirement removed, renamed or
modified; no other capability's text superseded (spec 112's domain rule 2 now reads with
R11 at the library surface — its scenario remains true, R11 extends the identity-bearing
case to every local file).

## Not folded

- Nothing. Converge found no accepted gaps, so there is no `not folded — accepted gap`
  list.
- `VERSION` / `CHANGELOG.md`: the declared `patch` bump is applied in the pre-merge
  delivery commit (C-SDD-VER), not at Fold; the slice branch carries no number change.
