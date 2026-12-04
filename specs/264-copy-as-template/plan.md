# Plan: Copy as template works again

**Spec**: `specs/264-copy-as-template/spec.md`
**Branch**: `fix/264-copy-as-template`
**Date**: 2026-12-04
**bump**: patch (a fix; declared late — see analysis F-003)

## Technical Context

- **Language/stack**: Python 3.12, Django 4.0, Django REST-ish JSON view, vanilla JS frontend (unchanged).
- **Area**: `multimedia/web/reading/views.py::tatib_copy_as_template` and its JS caller (`static/web/editors.js`, unchanged) / confirm template (`_copy_confirm.html`, unchanged).
- **Storage**: PostgreSQL in prod; tests run on sqlite dev mode. `select_for_update()` requires an active transaction on real requests.
- **Testing**: Django `TestCase`/`TransactionTestCase` (`manage.py test`); coverage via `coverage` when needed.
- **Constraints**: restore `reading/R37` exactly; no behaviour change. No push without owner word.

## Constitution Check

No `CONSTITUTION.md` in this repo. N/A (recorded). The slice is a defect fix that restores an accepted spec (R37); it introduces no new pattern or dependency.

## Phase 0 — Research

See `research.md`. Single unknown/decision: why it fails in real requests but not in tests.

## Phase 1 — Design

- `data-model.md`: no data-model change (copies an existing TataIbadah + its entries; same fields).
- `contracts/`: none (no new external interface; endpoint shape unchanged) — see `contracts/README.md`.
- `quickstart.md`: how to run the targeted tests.

## Traceability

| Requirement | Component | Verified by |
|---|---|---|
| FR-001 | `multimedia/web/reading/views.py::tatib_copy_as_template` (lock+copy inside `transaction.atomic()`) | `test` → `multimedia/web/test_tatib_templates.py::CopyTemplateTransactionTests.test_copy_works_without_an_outer_transaction` and existing `test_a_copy_converts_nothing` / `test_a_template_copy_keeps_its_slots` / `test_a_copy_takes_the_posted_name` |
| FR-002 | same (structural: `select_for_update` inside atomic) | `test` → `CopyTemplateTransactionTests.test_copy_works_without_an_outer_transaction` (fails with `TransactionManagementError` pre-fix in non-atomic request) |
| FR-003 | same (lock happens after name validation; conflict path preserved) | `test` → existing `test_a_copy_with_no_name_is_named_after_its_source` / `test_a_copy_takes_the_posted_name`; conflict path covered by existing version-guard contract (inspection of unchanged conflict branch) |
| FR-004 | unchanged endpoint guards/name rules/response shape | `test` → existing copy tests in `multimedia/web/test_tatib_templates.py` (50 existing + regression) |
| SC-001 | endpoint returns 201 in normal request | `test` → `CopyTemplateTransactionTests.test_copy_works_without_an_outer_transaction` |
| SC-002 | no regression | `test` → `multimedia/web/test_tatib_templates.py` full module (51 tests) |
| SC-003 | stale version still conflicts | `inspection` → conflict branch unchanged (`version_guard.locked` + `conflict_response`), same pattern as other guarded endpoints; manual spot optional |

## Exit gate

- Requirement coverage: FR-001..FR-004 and SC-001..SC-003 all mapped (1 test / 2 inspection / 0 manual). OK.
- Entity coverage: no entity change. N/A.
- Interface coverage: no interface change (`contracts/none`). OK.
- Decision provenance: single decision recorded in `research.md`. OK.
- Constitution conformance: no constitution. N/A.
- Zero unknowns: root cause confirmed by code + failing-mode reasoning + passing regression. OK.
- Verification declared: every row has a method. OK.
- `quickstart.md` runnable: yes (commands shown).
