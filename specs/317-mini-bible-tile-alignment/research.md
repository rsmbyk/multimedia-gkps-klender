# Research: align the mini Bible book and chapter tiles

**Spec**: `specs/317-mini-bible-tile-alignment/spec.md`
**Unknowns remaining**: 0

## D001 — the 3px goes on the mini book list, not off the chapter list

- **Decision**: `[data-nav="mini"] .panel__body` gains `padding-top: 3px`
  (its padding shorthand becomes `3px 0 8px`, matching `.ch__body`).
  `.ch__body` is not touched.
- **Rationale**: measured with the real stylesheet in Chromium — first
  book tile top 80px, first chapter tile top 83px, both headers 80px,
  so the offset is exactly the chapter reserve. That reserve is a
  folded requirement (`reading/R52`, spec 223): the first second-level
  row's 1px focus outline at a 1px offset needs 2px outside its box,
  and the shipped value is 3px. Removing it reopens spec 223. Adding
  the mirror reserve to the mini book list aligns the columns and also
  gives the first mini book tile the same outline room.
- **Alternatives considered**: (a) delete `.ch__body`'s top padding —
  rejected, reopens spec 223 / breaks `reading/R52` scenarios.
  (b) shrink only the chapter header by 3px — moves the collapse
  control off the shared 80px centre line and still leaves the reserve
  question; rejected as a wider visual change. (c) align in JS by
  translating one list — a runtime behaviour for a stylesheet fact;
  rejected.
- **Provenance**: research (owner screenshot + measured geometry at
  gate 1; direction stated by the owner when approving "proceed").

## D002 — alignment is judged at rest; the testament seam is out of scope

- **Decision**: the requirement pins row tops when both scrollports are
  at the top with no scroll chevrons shown. The book column's seam step
  (62px pitch once: 8px margin + 2px border + 8px padding in place of
  the 16px gap) and independent scrolling stay as they are.
- **Rationale**: measured seam pitch 62px vs 60px elsewhere, so below
  the seam the columns sit 1px apart after this fix instead of −1px
  before — sub-perceptual either way, and the seam's divider is a
  deliberate testament marker. Each list's 26px top chevron appears
  only after that list scrolls (`reading.js` `updateInds` /
  `updateChInds`), so scrolled alignment is the reader's scroll
  positions by design, in both columns symmetrically.
- **Alternatives considered**: resizing the seam to a true 16px
  (margin 6 + border 2 + padding 8) for perfect register below it —
  rejected for this slice: it moves a visible divider the owner did
  not report, and 1px residual offset is below the fault reported.
  Recorded in the spec's Edge Cases for gate 1.
- **Provenance**: research; scope confirmed at gate 1 (owner accepted
  the spec with the seam declared out of scope).

## D003 — verification is a Playwright geometry E2E module

- **Decision**: a new `tests/e2e/test_bible_mini_tile_alignment.py` in
  the shape of spec 237's mark-centring module: real Bible fixtures, a
  real chapter page, the panel collapsed through its own control, and
  `getBoundingClientRect` readouts asserted in pixels.
- **Rationale**: the repo's TDD scope declares user-visible acceptance
  as Playwright E2E through Django's live server; the behaviour is
  rendered geometry, so a CSS-text assertion would test the file, not
  the behaviour (TDD-02/TDD-05). Spec 237 established this exact
  pattern for sidebar pixel contracts.
- **Alternatives considered**: (a) static CSS contract test — rejected,
  asserts spelling, breaks on any equivalent rewrite. (b) `inspection`
  only — rejected as the sole evidence for the headline requirement;
  the preview already carries the numbers, and a regression here is
  silent without a test.
- **Provenance**: research.

## Open

(empty — Phase 0 finished, zero unknowns)
