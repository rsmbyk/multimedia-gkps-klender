# Data Model: align the mini Bible book and chapter tiles

**Spec**: `specs/317-mini-bible-tile-alignment/spec.md`

## Entities

n/a — no persisted entity, model, migration or API changes. The slice
changes one stylesheet padding value.

## Invariants

- At rest, mini book tile *n* top = chapter tile *n* top for every row
  above the testament seam, and both columns keep 60px pitch (FR-001).
- `.ch__body` top padding stays 3px in every mode that uses the
  scrollport (`reading/R52`, FR-003).

## Not modelled

- Scroll positions, chevron visibility and the testament seam's 62px
  step: existing behaviours, deliberately unchanged (spec §Edge Cases).
