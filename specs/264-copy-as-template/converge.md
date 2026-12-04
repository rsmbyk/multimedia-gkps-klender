# Converge: Copy as template works again

## Pass 1 — 2026-12-04

**What was checked**: `reading/R37` copy flow vs. implementation and tests. Focused on the reported defect (accept step fails / sequence inert) and the version-guard contract.

| Requirement | Method | Evidence | Result |
|---|---|---|---|
| FR-001 | test | `CopyTemplateTransactionTests.test_copy_works_without_an_outer_transaction` (201, copy created, name/entries kept) + existing `test_a_copy_converts_nothing`, `test_a_template_copy_keeps_its_slots`, `test_a_copy_takes_the_posted_name` | pass |
| FR-002 | test | same TransactionTestCase (real non-atomic request path); pre-fix this raised `TransactionManagementError` because `select_for_update()` ran before `transaction.atomic()` | pass |
| FR-003 | test + inspection | nameless/posted-name tests pass; conflict branch (`version_guard.locked` -> `conflict_response`) unchanged, inside atomic/try | pass |
| FR-004 | test | full `multimedia/web/test_tatib_templates.py` module: 51 tests OK | pass |
| SC-001 | test | TransactionTestCase returns 201 | pass |
| SC-002 | test | 51/51 OK | pass |
| SC-003 | inspection | conflict handling unchanged; no direct stale-version copy test added (recorded in analysis F-002) | pass (by inspection) |

**Findings**: none (no missing/partial/contradicts/unrequested against R37). One process deviation recorded in analysis (F-001).

**Outcome**: Converged (code matches accepted R37; defect fixed). Manual spot check in a running app remains advisable but not a spec gap.

## Delivery

First delivered as a normal slice (PR #682, squash `73f130ae` on `develop`); corrected on the owner's word to the hotfix path: `hotfix/1.37.23` cut from `main` → merge commit `9269deb4` on `main` (#683) → signed tag `v1.37.23` → back-merge `46d4f6a2` on `develop` (#684). Conflict resolutions: keep develop's 1.37.22/21 changelog sections, insert main's 1.37.23 section, keep develop's board rows with ITEM-286 as `main via #683`, take main's closed card with `release_version: 1.37.23`.
