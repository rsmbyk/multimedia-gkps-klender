# Analysis: Undo a deleted legacy Tata Ibadah row

**Spec**: `specs/311-undo-legacy-row-delete/spec.md`
**Plan**: `specs/311-undo-legacy-row-delete/plan.md`
**Tasks**: `specs/311-undo-legacy-row-delete/tasks.md`

Metrics — artifacts read (sha256, first 16): spec `16b1982873ec34eb` · plan
`0fb0cab942bd5992` · research `ba80a52e0e3c6eec` · data-model
`1d365f5c1e75575b` · contracts `8626dbf6cbc095fb` · quickstart
`59a78d11c52f1828` · tasks `049b7bc30de7478b` · checklist `87c3c757cab32d75` ·
preview `6cf345676079a243`. Requirements: FR 3 · SC 3 · acceptance scenarios 4
(US1×4) · traceability rows 7 · tasks 7.

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A1 | LOW | risk | `research.md` D002 | The order restore assumes the pre-delete numbering was contiguous 1..N+1: the delete's `_compact_service_order` renumbers 1..N, and the create shifts rows at >= k up by 1. If the numbering had gaps before the delete, the restore would produce 1..N+1 rather than the prior gapped numbers. | **Accept for gate 2.** The create/reorder/delete paths keep the numbering contiguous by construction (insert-at-seam bumps, `_compact_service_order` on create); the gap case is not reachable through the UI. |
| A2 | LOW | risk | `research.md` D003, `tasks.md` T005 | The legacy-row delete capture is best-effort: a failed edit-form fetch leaves the delete unrecorded, same as the spec 310 `ServiceEntry` path. | **Accept.** The delete still succeeds; the gap is identical to spec 310's recorded best-effort capture. |

No CRITICAL findings. No mechanical deltas were needed: the FR/SC/task ids and
paths already agree across spec, plan and tasks.

## Coverage

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| FR-001 | ✅ | ✅ | T004/T005 capture + E2E |
| FR-002 | ✅ | ✅ | T002/T003 order/kind unit, T004/T005 E2E |
| FR-003 | ✅ | ✅ | T002/T003 guards + activity |
| SC-001 | ✅ | ✅ | T004/T005 |
| SC-002 | ✅ | ✅ | T002/T003 unit asserts `TataIbadahItem` |
| SC-003 | ✅ | ✅ | T006 existing suite |
| US1/AC1–AC4 | ✅ | ✅ | T004/T005 |
| UI/UX inspection row | ✅ | ✅ | T007 |

**Coverage**: 100% · **CRITICAL**: 0 · **HIGH/MED/LOW**: 0/0/2

## Applied mechanically

None.

Terminology scanned across spec/plan/tasks/research/data-model/contracts:
`legacy row`, `TataIbadahItem`, `order_number`, `seam`, `delete row` used
consistently; canonical terms (Service order/Tata Ibadah, Legacy row) per
`docs/GLOSSARY.md`; no duplicate FR/SC/US ids; every path cited exists in the
worktree (verified by reading `views.py`, `urls.py`, `entries.js`,
`history.js`, `_old_item_form.html`, `_editor_modal.html`).

## Escalated

- A1/A2 are LOW risks for the owner to accept at gate 2; no intent-changing
  question arose.

## History

- 2026-12-25 — Run 1: coverage 100%, 0 CRITICAL, 0 HIGH, 2 LOW (A1, A2);
  no mechanical delta. Gate 2 may open.
