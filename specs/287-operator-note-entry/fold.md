# Fold: Operator note entry (spec 287)

**Date**: 2026-12-13 · **Converged**: pass 1 (`converge.md`), no accepted gaps.

## Capabilities touched

| Capability | Operation | Before | After |
| --- | --- | --- | --- |
| `reading` | added R84 (full block with scenarios) | R1–R83 | R1–R84 |
| `dock` | added R22 (full block with scenarios) | R1–R21 | R1–R22 |
| `projector` | added R21 (full block with scenarios) | R1–R20 | R1–R21 |
| `overlay` | added R10 (full block with scenarios) | R1–R9 | R1–R10 |

Headers: reading's `last folded` stays 2026-12-13 (today, as spec 282 left it);
dock, projector and overlay move to 2026-12-13; every `slices` list prepends
`287-operator-note-entry`. No requirement removed, renamed or modified. The
glossary gained its **Note entry** term in the same slice (T019). Verification
methods from `plan.md` never enter the capability files (C-SDD-TDD: Fold
ignores method) — including SC-003, which Converge verified by test where the
plan declared manual.

## Not folded

- Nothing. Converge found no accepted gaps, so there is no
  `not folded — accepted gap` list.
- `VERSION` / `CHANGELOG.md`: the declared `minor` bump is applied in the
  pre-merge delivery commit (C-SDD-VER), not at Fold; the slice branch carries
  no number change.
