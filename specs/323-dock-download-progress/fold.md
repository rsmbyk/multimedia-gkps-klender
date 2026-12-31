# Fold: dock download state, in-place list updates and the stale-screen sweep

**Spec**: `specs/323-dock-download-progress/spec.md`
**Folded**: 2026-12-31

## Capabilities touched

- `docs/spec/dock.md` — modified `R21`, added `R23`; header `last folded` 2026-12-13 → 2026-12-31,
  slices prepended `323-dock-download-progress`.

## Operations

| Capability | Operation | Requirement | What changed |
| --- | --- | --- | --- |
| dock | modified | R21 | in-place reconcile by entry key with the shared flash; a browsing re-read applies; a text entry's re-laid-out screens land on the screen holding the lines that were on air |
| dock | added | R23 | the download-state mark on every media entry, auto-download of all media entries with the companion's retry, the overlay and media source through the shared decision, the reading shell's update broadcast, the corrected-screen write-back |

## Counts

| Capability | Before | Added | Modified | Removed | After |
| --- | --- | --- | --- | --- | --- |
| dock | 22 | 1 | 1 | 0 | 23 |

## Not folded — accepted gaps

none
