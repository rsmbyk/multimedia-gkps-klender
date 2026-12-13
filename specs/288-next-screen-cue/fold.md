# Fold: next-screen congregation cue (spec 288)

**Date**: 2026-12-13 · **Converged**: pass 1 (`converge.md`), one accepted
verification gap (G1).

## Capabilities touched

| Capability | Operation | Before | After |
| --- | --- | --- | --- |
| `projector` | new R22 (the screen before a congregational line carries the congregation mark) | — | R22 (spec 288) |

Header: `last folded` 2026-12-13 and the `slices` list prepends
`288-next-screen-cue`. No requirement removed or renamed. Verification
methods never enter the capability file — including the skipped live
Go To detour e2e (G1).

## Operations

- Card retaken 309→311 at Analyze (ITEM-309 taken on `develop` by spec
  287; ITEM-310 claimed by the sibling spec 289 worktree).
- Patch retaken 1.45.1→1.45.2 at delivery: `develop` reached 1.45.1 via
  spec 289 while this branch was open; 1.45.2 is the next free patch
  (per-ref maxima checked at delivery).
- R22 numbering: this branch's base carries R1–R20; `develop` carries R21
  (spec 287). The merge keeps blocks in ascending order (R21, then R22)
  and combines both `slices` header entries.
- Anchor issue #738 created and verified before the first push; written
  into the card (`issue: 738`).

## Not folded

- G1 (`converge.md`): the live Go To detour e2e is skipped in this
  environment (delayed detour fetch hangs the Playwright driver). The
  behaviour itself is folded as written in R22 (mark yields to the ring,
  re-evaluates at load end); the gap is verification-only.
- `VERSION` / `CHANGELOG.md`: the declared `patch` bump (1.45.2) is
  applied in the pre-merge delivery commit (C-SDD-VER; spec 289
  precedent), not at Fold.
