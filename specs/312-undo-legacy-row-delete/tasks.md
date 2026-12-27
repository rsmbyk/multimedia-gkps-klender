# Tasks: Undo a deleted legacy Tata Ibadah row

**Spec**: `specs/312-undo-legacy-row-delete/spec.md` · **Plan**: `plan.md`
(implementation order is sequential in one thread; `[P]` = order-independent)

## Setup

- [X] T001 Verify the lane before touching code: `multimedia.web.tests.LegacyTatibItemEditorTests` and `tests.e2e.test_reading_history` green on the untouched branch — record the baseline.

## Foundational

- [X] T002 Write the failing unit tests for the legacy create view (`multimedia/web/tests.py` `LegacyTatibItemEditorTests`): `test_old_item_create_restores_the_original_order` (row at k; rows at >= k shift up by 1 in both tables; recreated row is a `TataIbadahItem`, not `ServiceEntry`), `test_old_item_create_keeps_kind` (text + end_of_section), `test_old_item_create_guards` (403, 405, 409 on parent conflict, activity CREATE).
- [X] T003 Make T002 pass: `old_item_create` in `multimedia/web/reading/views.py` + `web-old-item-save-new` in `urls.py`; hidden `kind`/`order_number` inputs in `_old_item_form.html`; `data-old-item-save-new-url` in `_editor_modal.html`.

## US1 — Undo a deleted legacy row (P1)

**Goal**: a legacy `TataIbadahItem` row delete is recorded in the undo history; Undo recreates it at its seam as a `TataIbadahItem`; Redo deletes it again.
**Independent test**: delete a legacy row on the reading stage, press Undo → the row is back at its seam as a `TataIbadahItem`; Redo deletes it again.

- [X] T004 Write the failing E2E scenario (`tests/e2e/test_reading_history.py` `ReadingHistoryE2ETests::test_legacy_row_delete_undo_and_redo`): delete a legacy row, undo → row back at its seam as a `TataIbadahItem` (kind/title/text intact), redo → deleted again; template service leg (FR-001, SC-001, SC-002).
- [X] T005 Make T004 pass: `captureDeleteForHistory` no longer returns null for `oldItem` (fetch the old-item edit form, read the fields incl. `kind`/`order_number`, return the delete entry with the legacy create URL); `historySeamFor` looks up `data-old-item-pk` too.

## Polish

- [X] T006 Run the verification lanes: `multimedia.web.tests.LegacyTatibItemEditorTests`, `tests.e2e.test_reading_history` (incl. the existing spec 310 suite, SC-003), `manage.py check`, `makemigrations --check --dry-run`. All green.
- [X] T007 Execute the plan's one inspection row: the pill is the existing spec 310 surface — no new visual state; confirm the `delete row` label reads "Undo delete row" on the live page.

## Phase N+1 — Convergence

- [X] T008 [Converge pass 1] Traceability checked: FR-001/FR-002/FR-003, SC-001/SC-002/SC-003 and the UI/UX inspection row each checked by their declared method — see `converge.md`. No gaps.
