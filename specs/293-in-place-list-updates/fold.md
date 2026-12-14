# Fold: In-place list updates after add/edit/delete (spec 293)

**Date**: 2026-12-14 · **Converged**: pass 1 (`converge.md`), one accepted gap (A1).

## Capabilities touched

| Capability | Operation | Before | After |
| --- | --- | --- | --- |
| `reading` | modified R61 (same-page save refresh exception), added R85 | R1–R84 (84 requirements) | R1–R85 (85 requirements) |
| `media-library` | modified R10 (refresh reconciles by `data-sha`) | R1–R12 (12 requirements) | R1–R12 (12 requirements) |

Headers: `last folded` moves to 2026-12-14 in both files and each `slices`
list prepends `293-in-place-list-updates`. No requirement removed or
renamed. Verification methods never enter the capability files
(C-SDD-TDD: Fold ignores method).

## Operations

- `reading/R61`: complete replacement of the pending-state paragraphs'
  tail — a same-page save refresh shows no lock, bar, `aria-busy`,
  placeholder or opening announcement and reconciles in place; a
  destination-opening create keeps R61/R62 pending state. One scenario
  added (`a same-page save`); the four existing scenarios stand.
- `reading/R85` (new): in-place landing of a save's change — entered rows
  enter (180ms), edited rows flash (`row-flash` 2.6s / `tatib__flash`
  1.3s), leaving sidebar rows fade 150ms then are removed (R64 group
  retirement and neighbour focus unchanged), unchanged rows keep their
  nodes, moved neighbours slide with a 200ms transform-only FLIP, and
  reduced motion makes every change instant. Scenarios: a song is edited,
  an entry is added, a sidebar row is deleted, reduced motion.
- `media-library/R10`: the poll guard stands unchanged; a refresh now
  reconciles by `data-sha` (unchanged rows keep nodes, changed rows rebuild
  in place, new rows enter except on first paint, removed rows exit 150ms
  then go, neighbours FLIP 200ms, reduced motion instant). One scenario
  added (a removal); the Share/Remove/Save-setting scenario reworded to
  the reconcile behaviour.

## Not folded

- A1 (`converge.md`, accepted at Gate 2): a deleted stage entry's own
  150ms fade on the refresh path — `not folded — accepted gap`. R85 folds
  only the accepted scope: the entry leaves at the reconcile and its
  neighbours slide; sidebar rows and library files keep the full
  fade-then-remove.
- `VERSION` / `CHANGELOG.md`: the declared `patch` bump is applied in the
  pre-merge delivery commit (C-SDD-VER), not at Fold; the slice branch
  carries no number change.

## Drift guard

- **Files changed in this capability**: `reading.js`, `editors.js`,
  `media-library.js`, `components.css` — each carries its delta above
  (R61 exception + R85; R10 reconcile). No changed file lacks a delta.
- **Declared no behaviour change**: no — this slice changes behaviour on
  the reading shell and the Media Library, folded above.
