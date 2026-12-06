# Fold: Rail tooltip delay

**Capability**: `docs/spec/reading.md`
**Folded at**: 2026-12-06

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `added` | `R76` | New requirement: rail and mini book-tip labels open 150 ms after non-touch pointer entry; focus stays immediate, touch raises none, dismissal and paint unchanged. |

## Drift guard

- **Files changed in this capability**: `static/web/reading.js` (one constant), `tests/e2e/test_reading.py` (two timing assertions), `docs/spec/reading.md` (R76 added).
- **Declared no behaviour change**: no — the hover delay is user-visible and is folded as R76.

## Counts

- Requirements before: 75 · after: 76.
- Capability header `last folded`: 2026-12-06; slice `268-rail-tooltip-delay` prepended.
