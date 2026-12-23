# Fold: Passage picker one-menu test waits by evaluate

**Slice**: `309-passage-picker-wait`
**Date**: 2026-12-23
**Outcome**: Converged (pass 1, `converge.md`), no accepted gaps.

## Capabilities touched

- None.

## Operations

| Capability | Operation | Requirement | Summary |
| --- | --- | --- | --- |
| — | — | — | **Declared no behaviour change**: test-only wait-strategy change in `tests/e2e/test_passage_search_pickers.py`. No capability file is modified and no requirement is added, removed, or renumbered. |

## Drift guard

- **Files changed**: `tests/e2e/test_passage_search_pickers.py` (the `assert_one` helper + `import time`), this spec pack, card ITEM-334 + board row.
- **Declared no behaviour change**: yes — no product code touched (converge.md evidence).

## Not folded

- None — there is no behaviour delta to fold.
