# Fold: projector entry position memory

**Capability**: `docs/spec/projector.md`
**Folded at**: 2026-12-31

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `added` | `projector/R24` | While the projector page stays open it remembers, per service and per stable entry identity, the last content position shown in each PDF/deck entry (page), multi-screen text entry (`split_total > 1`, screen), song entry (non-blank verse/split) and multi-verse passage entry (verse); written on each step and bait jump, restored on every in-window leave-and-return path, dropped or clamped to first when content changes or the remembered position disappears as R17 requires, never written for rest screens, resets to first only when advancing normally from an entry's trailing rest into the next entry, and resets on window close/reload (the memory is page-only; no storage, cookie or server state); first visits, Go To's own position, fit/pan/translation and unpositioned entries stay unchanged (spec 322, FR-001–FR-012) |
| — | `projector/R1`–`R23` | Preserved verbatim (guards) |

## Drift guard

- **Files changed in this capability**: `static/web/projector.js` (page-only positions map, entry landing resolver, PDF/deck page restore, trailing-rest completion, R17 reconciliation, boot clamp), `tests/e2e/test_projector_entry_position.py` (new 37-test E2E module), `docs/spec/projector.md` (`R24`, header slice list and `last folded`)
- **Declared no behaviour change**: no — the delta above is the whole behaviour change; every changed production file is covered by it
- **Counts**: `projector` requirements 23 → 24
- **Collision recheck**: `docs/spec/projector.md` on the slice base ends at `R23`; no other slice claims `R24` (checked in the worktree before the Fold commit).
