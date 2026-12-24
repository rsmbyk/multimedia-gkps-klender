# Fold: custom error pages

**Date**: 2026-12-14 · **Slice**: `specs/294-custom-error-pages` · **Converge**: pass 1, Converged (one partial-by-declaration, FR-002 — see converge.md; it gates verification scope, not behaviour, so nothing is withheld from the fold)

## Capabilities touched

| Capability file | Operation | Detail |
| --- | --- | --- |
| `docs/spec/routing.md` | `added` R4 | The full R4 block with scenarios; header `last folded` → 2026-12-14, slice `294-custom-error-pages` prepended to `slices` |

Requirements before: 3 (R1–R3) → after: 4 (R1–R4). No requirement
modified, removed or renamed; R1/R2/R3 text untouched.

## Not folded — accepted gaps

- FR-002's client-level verification (Converge `partial`, Analysis A2,
  accepted at Gate 2): the behaviour folded is the handler's; how it
  was verified is a slice fact and stays in `converge.md`.

## Slice bookkeeping folded alongside

- `CHANGELOG.md`: one `## [Unreleased]` Added line (VER-07). `VERSION`
  unchanged here — `bump: minor` declared at Plan is applied in the
  pre-merge delivery commit (C-SDD-VER).
- Card `ITEM-316`: `bump: minor` recorded at Plan; status `in-progress`
  (the `In review`/`Done` moves ride the delivery commits, per
  C-SDD-BOARD). Ready promotion remains the owner's (BRD-04) — the card
  travelled Speccing → In progress with the owner's Gate 1 acceptance.
- Docs: `docs/ARCHITECTURE.md` error-surface paragraph,
  `docs/GLOSSARY.md` "Error page" term (T012).

## Idempotence

Re-running this fold changes nothing: R4 stands written once in
`docs/spec/routing.md`; a second run would find the block present and
the header already naming this slice at today's date.
