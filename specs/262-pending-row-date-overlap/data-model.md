# Data Model: Hide pending sidebar controls

**Spec**: `specs/262-pending-row-date-overlap/spec.md`

## Entities

n/a — the slice changes one CSS declaration on an existing DOM state. No model, field, migration,
route or session state is added; the row, its controls and its marks are already rendered by the
reading templates and the lock is already carried by `li.gkps-pending-row`.

## Invariants

- A row's accessible label keeps its name, date and Today wording while the controls are hidden
  (FR-004) — the label is rendered in the template and untouched.
- The lock's disabled semantics (`disabled`, `aria-disabled`, `tabindex=-1`) and its class remain in
  step; only the painted opacity of the controls changes (FR-001, FR-003).
- The state is reversible: removing the class restores the existing rest/hover/focus rules (FR-003).

## Not modelled

- The drag grip's visibility — deliberately out of scope (D004, recorded assumption).
- The pending bar, stage placeholder and status region — owned by `reading/R61`, unchanged here.
