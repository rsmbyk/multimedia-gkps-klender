# Fold: Escape or right-click cancels a reorder drag

**Slice**: `308-drag-cancel-escape-right-button`
**Date**: 2026-12-23
**Outcome**: Converged (pass 1, `converge.md`), no accepted gaps.

## Capabilities touched

- `reading` (`docs/spec/reading.md`)

## Operations

| Capability | Operation | Requirement | Summary |
| --- | --- | --- | --- |
| `reading` | modified | `R40` | Escape, a right-button press, or an abandoned (`pointercancel`) verse drag restores the grab-time order and full lines and posts nothing; one scenario added. The `pointercancel` clause changes shipped behaviour deliberately (was: drop-with-write) — FR-005, accepted at gate 1. |
| `reading` | modified | `R60` | The cancelled-gesture rule now names its triggers: Escape or a right-button press during the grab cancels, consuming key and press, and the later release neither drops nor follows the link; the existing scenario's wording gains "or the right mouse button". |

## Counts

- Before: requirements as numbered in `reading.md` (R1… per its own sequence).
- After: the same count. No requirement added, removed, or renumbered;
  `R40` and `R60` modified in place, `R<n>` preserved. Header `last folded`
  moved to 2026-12-23 and the slice ID prepended.

## Not folded

- None — every converged behaviour is in the `R40`/`R60` delta above.
