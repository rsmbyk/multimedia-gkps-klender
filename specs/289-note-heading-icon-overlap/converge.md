# Convergence: Note heading icon overlap (spec 289)

**Spec**: `specs/289-note-heading-icon-overlap/spec.md`
**Passes**: 1 of 3

## Pass 1 — 2026-12-13

**Checked**: every row of `plan.md`'s traceability table against the working
tree — `multimedia/web/reading/views.py` (note branch),
`multimedia/web/templates/reading/tatib.html` and `_generate_modal.html`,
`static/styles/design/components.css` and `generate.css`, and the test
suites — by the method each row declared. No browser lane ran, per the
owner's skip-E2E direction (D003).

**Evidence**

- `test` rows (FR-001/FR-002): the two new pins pass — the rendered stage
  item carries `tatib__item--note`, and both stylesheets reserve the column
  (64px, 60px at ≤520px, Generate fixed row 64px). Red first, in the
  candidate tree: modifier class absent from the rendered page and neither
  stylesheet carried the note rule.
- `test` row (FR-001 rendering shape): spec 287's
  `test_note_stage_and_toc_rendering`, updated for this slice's supersession,
  passes — title empty, paras carry the text, toc mark `note` with the label
  from the body lines.
- `inspection` rows (US1/AC1–AC3, SC-001): the static preview specimens
  (panels 1–2) against the implemented markup/CSS — note body text starts at
  the 64px column clear of the absolute icon at desktop width, the ≤520px
  preview state shows the 60px column, and the Generate fixed row specimen
  matches the implemented section. The owner's original screenshot is the
  before-state; the preview's after-state is the fix.
- `test` rows (FR-003/SC-003): `multimedia.web.tests` full module plus
  templates/preview suites — the only failures are the five pre-existing
  ones established on unmodified `develop` during spec 287 (2 SQLite-env
  PK-validator errors, scripture-fragment placeholder ITEM-261, shortcuts
  sheet and slot-badge ITEM-217 family). No stage-rendering regression.
- `manage.py check` clean; `makemigrations --check --dry-run` reports no
  changes (no schema change, per plan).

| Gap | Type | Requirement | Evidence |
| --- | --- | --- | --- |
| _(none)_ | — | — | every traceability row checked by its declared method |

**Outcome**: Converged — nothing remains. No `## Phase N: Convergence` tasks
appended. Ready for Fold.
