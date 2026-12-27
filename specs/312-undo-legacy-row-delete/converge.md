# Converge: Undo a deleted legacy Tata Ibadah row

**Spec**: `specs/312-undo-legacy-row-delete/spec.md`

## Phase 1: Convergence — 2026-12-25

**Checked**: every row of `plan.md`'s traceability table against the landed
code, by its declared method. Tasks T001–T008 all landed (8/8).

Evidence (all run in this worktree):

- `multimedia.web.tests.LegacyTatibItemEditorTests` — 15 tests OK (the 10 old
  old-item tests + 5 new create tests: order restore, kind, guards, login
  mitigation, CREATE activity).
- `tests.e2e.test_reading_history` — 23 tests OK (the 21 spec 310 tests,
  including the two pre-existing reds fixed in this slice per the owner's
  baseline decision, plus `test_legacy_row_delete_undo_and_redo` on a dated
  service and `test_template_legacy_row_delete_undo_and_redo` on a template).
- `manage.py check` clean; `makemigrations --check --dry-run` no changes.

Inspection row (T007): checked by inspection — the undo pill is the existing
spec 310 surface; the E2E asserts the `Undo delete row` label and the restored
row; no new visual state was added. No manual rows exist.

### Findings

| ID | Type | Finding | Evidence |
| --- | --- | --- | --- |
| — | — | none | — |

No `missing`, `partial`, `contradicts`, or `unrequested` findings.

Traceability (checked row by row by its declared method):

- **FR-001** — `entries.js` `captureDeleteForHistory` (legacy branch) +
  `history.js` delete replay → E2E `test_legacy_row_delete_undo_and_redo`
  (passes).
- **FR-002** — `views.py` `old_item_create` (order shift, kind, fields) → unit
  `test_old_item_create_restores_the_original_order`,
  `test_old_item_create_keeps_kind` (pass).
- **FR-003** — `old_item_create` + `web-old-item-save-new` → unit
  `test_old_item_create_guards`,
  `test_old_item_create_respects_the_editor_login_mitigation`,
  `test_old_item_create_logs_a_create_activity_entry` (pass).
- **SC-001** — E2E: delete → undo → row back at its seam as a
  `TataIbadahItem` with its original `order_number`; redo → deleted (pass).
- **SC-002** — the recreated row is a `TataIbadahItem`; the `service_entries`
  count is unchanged (unit + E2E assert).
- **SC-003** — the full spec 310 suite stays green (23 tests OK).
- **UI/UX inspection** — the `Undo delete row` label on the existing pill
  (E2E asserts it); no new visual state.

**Outcome**: Converged. Pass 1 of 3 — clean, no gaps, no cap question.
