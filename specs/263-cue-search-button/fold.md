# Fold: Go To search button in the projector corner cue

**Capability**: `docs/spec/projector.md`
**Folded at**: 2026-11-30

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `added` | `R19` | A full block with four scenarios: the corner cue's magnifier opens the existing Go To panel by pointer; the dismiss overlay closes it; `aria-expanded` mirrors pointer and keyboard paths; the control obeys empty, playback, layer and hidden states and shifts the following cue children by 26px. |

The header's `last folded` moved to 2026-11-30 and `263-cue-search-button` was prepended to
`slices`. The `### R` block count moved from 18 to 19; `R19` was absent before Fold and appears once
after it, so this Fold is idempotent against a second run.

## Drift guard

- **Files changed in this capability**: `multimedia/web/templates/reading/projector_controls.html`,
  `static/styles/design/projector.css`, `static/web/projector.js`,
  `tests/e2e/test_cue_search_button.py`.
- **Declared no behaviour change**: no — the slice adds the R19 pointer affordance. R1–R18 are
  untouched: the Go To panel, lookup, loading lock, detour, display state and audio lock all keep
  their recorded behaviour. Every changed source file is accounted for by R19.

**Before/after counts**: 18 R blocks → 19 R blocks · 0 modifications · 0 removals · 0 renames ·
0 accepted gaps excluded from Fold.
