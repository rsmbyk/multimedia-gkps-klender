# Fold: align the mini Bible book and chapter tiles

**Capability**: `docs/spec/reading.md`
**Folded at**: 2026-12-28

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `added` | `reading/R98` | New requirement: at rest, mini book and chapter tile tops coincide (both list scrollports reserve 3px above the first tile), shared 60px pitch, testament seam and scrolled states unchanged, expanded/phone surfaces unchanged |
| — | `reading/R52` | Preserved verbatim (guard): the chapter list's 3px reserve and first-row ring are untouched; the mini book list mirrors the reserve |

## Drift guard

- **Files changed in this capability**: `static/styles/design/components.css` (one declaration in `[data-nav="mini"] .panel__body`), `tests/e2e/test_bible_mini_tile_alignment.py` (new)
- **Declared no behaviour change**: no — user-visible alignment fix, declared as `reading/R98` above; every changed file is covered by the delta
- Counts: `reading` requirements 97 → 98

## Collision recheck (analysis A1)

No other local or remote branch carries spec 317, ITEM-348 or
`reading/R98` at Fold (2026-12-28); rechecked again in the closing
report before any push.
