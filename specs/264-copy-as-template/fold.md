# Fold: Copy as template works again

**Date**: 2026-12-04
**Slice**: `264-copy-as-template`
**Status**: Converged (no behaviour change)

## Capability touched

- `reading` (R37 — copy as template)

## Delta

No behaviour change. The slice restores the accepted R37 copy-as-template flow that regressed when spec 254 added a version-guard lock outside `transaction.atomic()` (`TransactionManagementError` on real requests). No requirement added, modified, removed, or renamed.

## Spec update

- `docs/spec/reading.md`: prepended `264-copy-as-template` to slices and set `last folded` to 2026-12-04. No R37 text change (behaviour unchanged).

## Counts

- before: R37 unchanged
- after: R37 unchanged
