# Tasks: Copy as template works again

**Spec**: `specs/264-copy-as-template/spec.md`
**Plan**: `specs/264-copy-as-template/plan.md`

## Phase 1 — Setup

- [x] T001 Confirm defect and root cause: `tatib_copy_as_template` calls `version_guard.locked()` (select_for_update) before `transaction.atomic()` (regressed by `2aeadbbd`, spec 254). Real requests (no `ATOMIC_REQUESTS`) raise `TransactionManagementError`; TestCase masks it.

## Phase 2 — US1 (Copy as template completes)

- [x] T002 [US1] Add regression `CopyTemplateTransactionTests.test_copy_works_without_an_outer_transaction` in `multimedia/web/test_tatib_templates.py` (TransactionTestCase, no wrapping transaction) covering FR-001/FR-002/SC-001.
- [x] T003 [US1] Move `version_guard.locked()` + copy/create inside `transaction.atomic()` in `multimedia/web/reading/views.py::tatib_copy_as_template`; keep name validation before the lock and conflict handling unchanged (FR-001..FR-004).
- [x] T004 [US1] Run `DJANGO_DEVELOPMENT_MODE=True DJANGO_SECRET_KEY=test uv run --with-requirements requirements.txt python manage.py test multimedia.web.test_tatib_templates` and confirm 51 tests OK (SC-001, SC-002).

## Phase 3 — Polish / delivery

- [x] T005 Record analysis, converge, fold, and this slice's docs.
- [x] T006 Present gate-2 report to owner (spec, plan, traceability, checklist, tasks, analysis) and wait for Accept. (Accepted 2026-12-04)
- [x] T007 On Accept: confirm commit(s) carry green suite; push only on owner's word. (green; pushed on word)
- [x] T008 Deliver as a **hotfix**: `hotfix/1.37.23` cut from `main`, merge commit into `main` (#683, `9269deb4`), signed tag `v1.37.23`, back-merge `main` into `develop` (#684, `46d4f6a2`).
