# Feature Specification: Copy as template works again

**Slice**: `specs/264-copy-as-template`
**Branch**: `fix/264-copy-as-template` (fix), `hotfix/1.37.23` (delivery)
**Delivered**: `main` via [#683](https://github.com/rsmbyk/multimedia-gkps-klender/pull/683) as `9269deb4`; tag `v1.37.23`; back-merged to `develop` via [#684](https://github.com/rsmbyk/multimedia-gkps-klender/pull/684)
**Created**: 2026-12-04
**Status**: Accepted (Gate 2, 2026-12-04)
**Input**: "i want you to do a hotfix that the copy as template button (and its sequence) is not working" / "hotfix still go through the SDD process" (owner, 2026-12-04)

## User Scenarios & Testing

### US1 — Copy as template completes (P1)

**Why this priority**: copying a Tata Ibadah as a template is the accepted R37 flow; when its accept step fails, the operator cannot create a template copy at all and the confirmation reads as dead.

**Independent Test**: open a Tata Ibadah's Edit modal, press Copy as template, accept the confirmation with a name, and confirm the app lands on the new template with its entries intact.

**Acceptance scenarios**

1. **Given** a dated Tata Ibadah, **When** the operator accepts the copy confirmation with a valid name, **Then** the copy is created as an undated template carrying that name and the source's entries in order, and the app lands on it under Templates (`?mode=template`).
2. **Given** a template, **When** it is copied the same way, **Then** the copy is created as a template with its slots/options preserved, and the source is unchanged.
3. **Given** the copy confirmation posts no `expected_version`, **When** the endpoint is called in a normal request (no wrapping transaction), **Then** it still succeeds — the version guard does not raise a transaction error.
4. **Given** a stale or conflicting `expected_version`, **When** the copy is posted, **Then** the endpoint refuses with the existing conflict response (no copy created).

## Requirements

| ID | Requirement | Source |
|---|---|---|
| FR-001 | Accepting the Copy as template confirmation SHALL create the copy and land on it, as `reading/R37` already specifies (name, undated template, entries/order preserved, source unchanged, redirect to `?mode=template`). | `reading/R37` |
| FR-002 | The copy endpoint SHALL perform its version-guarded read and its writes inside one transaction, so a normal request (no outer transaction) does not fail. | `reading/R37`, defect |
| FR-003 | A copy request that carries no `expected_version` SHALL remain accepted (the name-default/nameless-copy contract of R37 stays intact); a stale `expected_version` SHALL still be refused with the existing conflict response. | `reading/R37`, `versioning` guard contract |
| FR-004 | No other copy behaviour SHALL change: the name rules, the refusal for an empty/over-64-character name, the 403/405 guards, and the redirect payload stay as specified. | `reading/R37` |

## Success Criteria

| ID | Criterion |
|---|---|
| SC-001 | The copy endpoint returns 201 and creates the named template copy when called as a normal request with no outer transaction. |
| SC-002 | The existing copy/template unit tests remain green. |
| SC-003 | A stale `expected_version` still yields the conflict response and creates no copy. |

## Assumptions

- The defect is the misplaced `select_for_update()` lock introduced by spec 254 (`2aeadbbd`): it runs before `transaction.atomic()` in `tatib_copy_as_template`, so Django raises `TransactionManagementError` on real (non-TestCase-wrapped) requests. The fix is to move the lock inside the atomic block.
- The JS sequence (open confirm, name field, accept POST, redirect) is correct as built by spec 215; the visible "nothing happens" was the 500 being reported only to the sr-only status. No JS change is required for correctness.
- "No outer transaction" is the real request shape (`ATOMIC_REQUESTS` is off). `TestCase` masked the defect by wrapping tests in a transaction, so the regression is covered by a `TransactionTestCase`.
- This is a hotfix on a released/accepted behaviour (`reading/R37`); no product behaviour or spec text changes, only the broken implementation is restored.

## Out of scope

- Making copy-failure feedback visible (the sr-only announce). Worth doing, but not the reported defect and not required to restore R37.
- Any change to the copy confirmation UI or name rules.
