# Feature Specification: Undo a deleted legacy Tata Ibadah row

**Slice**: `specs/312-undo-legacy-row-delete`
**Branch**: `feat/312-undo-legacy-row-delete`
**Created**: 2026-12-25
**Status**: Accepted — gate 1 accepted 2026-12-25
**Input**: ITEM-336 — "Deleting a legacy TataIbadahItem row (old rows on a service) is the one successful stage save undo cannot take back, because the web layer exposes old-item edit/save/delete only — there is no create endpoint to replay a recreation against, and recreating the row as a ServiceEntry would silently change its model."

## User Scenarios & Testing

### US1 — Undo a deleted legacy row (P1)

**Why this priority**: the service order is the surface an operator shapes live; a
mistaken delete of a legacy row is the one stage save undo cannot take back today
— R96 explicitly excludes it.

**Independent Test**: open a dated Tata Ibadah with legacy rows, delete a legacy
row, press Undo → the row is back at its seam as a `TataIbadahItem`; Redo deletes
it again.

**Acceptance scenarios**

1. **Given** a service open on the reading stage with legacy rows **When** a
   legacy row is deleted and the delete succeeds **Then** the Undo pill appears
   top-centre with "Undo delete row" enabled; pressing Undo recreates the row as a
   `TataIbadahItem` at its recorded seam and the stage shows it; Redo becomes
   enabled.
2. **Given** the legacy row delete was undone **When** Redo is pressed **Then**
   the recreated row is deleted again and the stage drops it; Undo is enabled
   again.
3. **Given** a legacy row delete in history **When** the operator makes a new save
   **Then** the redo branch is discarded.
4. **Given** a legacy row delete in history **When** the operator navigates to
   another page **Then** the history is discarded.

### Edge Cases

- **When** the deleted row was an `END_OF_SECTION` note **Then** the undo
  recreates it as that kind (no title field), its text intact.
- **When** the deleted row was a text row **Then** the undo recreates it with its
  title and text intact.
- **When** the recreate is refused (version conflict, row gone) **Then** the
  stage, server and history pointer are unchanged and the failure is reported.
- **When** a `ServiceEntry` is deleted **Then** the existing R96 undo/redo
  behaviour is unchanged.
- **When** the recreated row lands **Then** it is a `TataIbadahItem`, never a
  `ServiceEntry`; the order numbers follow the existing compaction rules.
- **When** the legacy row is deleted on a template service **Then** the same
  undo/redo behaviour holds as on a dated service.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | Deleting a legacy `TataIbadahItem` row on the open service page SHALL be recorded in the page's undo history (R96) as a delete entry, so Undo recreates the row and Redo deletes it again. | `reading/R96` (modified) |
| FR-002 | Undo of a legacy row delete SHALL recreate the row as a `TataIbadahItem` with its kind (text / end_of_section), title/text and original `order_number` intact — never as a `ServiceEntry`. | `reading/R96` (modified) |
| FR-003 | The web layer SHALL expose a legacy-row create write, guarded like `old_item_save` (editor session, parent version guard, activity log — logging a CREATE entry beside the delete's DELETE entry), that the undo replays against; a refused write SHALL leave stage, server and history pointer unchanged and report the failure. | `reading/R96` (modified) |

### Key Entities

- **Legacy row** — a `TataIbadahItem` on a service: `item_type` (text or
  end_of_section), `title`, `text`, `order_number`, `version`. The undo recreates
  it with a new pk; the history's id map remaps the old id to the new.
- **Undo history entry** — the existing R96 entry shape; this slice adds a delete
  entry whose save URL is the new legacy-row create write and whose `before` holds
  the deleted row's fields and seam.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | A legacy row delete is undone to the exact prior state (the row back at its seam as a `TataIbadahItem`, kind/title/text intact) and redone (deleted again). | E2E: delete → undo → row present at its seam; redo → row gone. |
| SC-002 | The recreated row is a `TataIbadahItem`, not a `ServiceEntry`. | E2E/DB assertion: row model and counts. |
| SC-003 | The existing undo/redo for `ServiceEntry` edits and deletes (spec 310) stays green. | Existing spec 310 E2E modules pass. |

## UI/UX

`n/a — the undo/redo pill is the existing spec 310 surface (see specs/310-reading-stage-undo-redo/spec.md §UI/UX for its numbers); this slice adds no new visual state — the pill simply appears after a legacy-row delete with the existing "Undo delete row" label.`

## Assumptions

- The recreated row gets a new pk (like the `ServiceEntry` delete undo); the
  history id map remaps it — no pk preservation required.
- The create write is a new endpoint mirroring `old_item_save`'s guards and
  logging a create activity; the plan names it.
- The R96 exclusion sentence ("Deleting a legacy TataIbadahItem row is outside
  this history ...") is removed when this slice folds.
- The recreated row keeps its original `order_number` (Clarify, 2026-12-25) —
  neighbours do not renumber; the row returns to its recorded seam.
- A legacy-row delete on a template service is recorded the same as on a dated
  service (Clarify, 2026-12-25).

## Clarifications

### Session 2026-12-25

- Q: Should the undo recreate log its own activity entry (CREATE) beside the
  delete's DELETE entry, or is the delete's entry enough? → A: Log a CREATE
  activity entry beside the delete's DELETE entry (same as the ServiceEntry undo
  path, which logs CREATE on recreate).
- Q: Does the recreated row keep the deleted row's `order_number`, or take a
  fresh number at the seam with the neighbours renumbered? → A: Keep the deleted
  row's original `order_number`.
- Q: Should a legacy-row delete on a template service be recorded the same as on
  a dated service, or is the template page outside this history? → A: Recorded
  the same on a template service (R96 covers dated and template pages).
