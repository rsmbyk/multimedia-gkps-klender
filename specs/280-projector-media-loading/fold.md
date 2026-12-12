# Fold: projector media loading indicator

**Slice**: `specs/280-projector-media-loading` · **Card**: ITEM-304 · **Date**: 2026-12-12

Converged (see `converge.md`, pass 1: zero gaps) before this fold. This is a
behaviour change, not a refactor — no `no behaviour change` declaration.

## Capabilities touched

| Capability | Operations |
| --- | --- |
| `projector` (`docs/spec/projector.md`) | modified `R3`; added `R20` |

## Operations

- **modified `projector/R3`** — the pending sentence and its "fetch has not
  settled" scenario now carry the loading ring alongside the existing
  neither-picture-nor-glyph rule; everything else in R3 (glyph hiding,
  leaving-a-failed-screen) unchanged.
- **added `projector/R20`** — the cross-family pending rule: 44×44px ring in
  the Go To ring's colours at 800ms, centred in the media box for image,
  audio, video, PDF and slides (page paints included), `aria-busy` + status
  label, static under reduced motion, ending on ready/failure/leave/hide,
  never on word or rest screens or display-off. Five scenarios.
- Header: `280-projector-media-loading` prepended to the slices list;
  `last folded` moved 2026-12-11 → 2026-12-12. Fold is idempotent: re-running
  finds R20 present and R3 already carrying the ring sentence, and changes
  nothing.

## Counts

| | Before | After |
| --- | --- | --- |
| `projector` requirements | 19 | 20 |
| `projector` scenarios | 81 | 86 |

## Records

- `VERSION` 1.42.0 → **1.42.1** (declared `patch` at Plan, applied at Fold).
- `CHANGELOG.md` `[Unreleased]` → Added: one line naming the behaviour
  (spec 280, ITEM-304).
- Card ITEM-304 and board row: In progress, `bump: patch`, `spec:`/`branch:`
  recorded; `pr:`/`release_version:` stay empty until they exist.

## Verification behind this fold

Split 15 test · 5 inspection · 3 test+inspection · 0 manual (`plan.md`);
new suite 6/6 green with red proven on base; neighbours and `test_projector`
failures reproduced identically on the unmodified tree (pre-existing in this
environment, listed in `converge.md`). No accepted gaps.
