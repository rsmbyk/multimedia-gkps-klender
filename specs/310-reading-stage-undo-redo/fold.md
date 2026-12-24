# Fold: Undo and redo on the open service and song reading stage

**Spec**: `specs/310-reading-stage-undo-redo/spec.md` · **Folded**: 2026-12-24

## Capabilities touched

- `reading` (`docs/spec/reading.md`)

## Operations

- **added** — `reading/R96` "The open service and song page can undo and redo
  its own edits" (full block with scenarios, appended at the end of the
  capability file).
- Header: `last folded` moved 2026-12-23 → 2026-12-24; `310-reading-stage-undo-redo`
  prepended to the slices list.

## Counts

- Requirements (`### R<n>` headings, unique): 95 → 96.

## Not folded — accepted gap

- **G1 (accepted by the owner at Converge, 2026-12-24)**: deleting a legacy
  `TataIbadahItem` row is outside R96's history — no create endpoint exists to
  replay a recreation against. R96 names the exclusion; the follow-up demand
  is ITEM-336. Legacy-row *edits* are inside R96 and folded with it.

## Verification note

Fold ran only at Converged (pass 1, one accepted gap). The delta above is the
complete behaviour change of the slice; nothing undeclared shipped — the
verse-save reload removal (research D3) is the mechanism R96's in-place
refresh scenarios already describe, and the screen-breaks/choice/media
replays are R96's "every successful stage save" made concrete per kind.
