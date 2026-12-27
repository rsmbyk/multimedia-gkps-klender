# Analysis: Add a media file from a link

**Spec**: `specs/284-media-link-download/spec.md`
**Plan**: `specs/284-media-link-download/plan.md`
**Tasks**: `specs/284-media-link-download/tasks.md`
**Run**: 2026-12-13 · gate 2 candidate

## Artifacts read (SHA-256, first 16)

| Artifact | SHA-256 (prefix) |
| --- | --- |
| `spec.md` | `b6db88cfd01a2d20` |
| `plan.md` | `c1b0b402fd99379a` |
| `tasks.md` | `4f321ea217ac622a` |
| `research.md` | `6968fde36708ad3f` |
| `data-model.md` | `34a345712a4fb975` |
| `contracts/http.md` | `e836c15435a5da48` |
| `quickstart.md` | `301a4923987a3633` |
| `checklists/requirements.md` | `0e95f7f1477c1a89` |
| `backlog/items/ITEM-346-media-link-download.md` | `c85458b21849ddd9` |

**Metrics**: 12 FR · 4 SC · 12 tasks (T001–T010) · coverage 100% · CRITICAL 0

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A1 | HIGH | coverage | `plan.md` traceability / `quickstart.md` | FR-008's live leg is `manual` against external services (YouTube extraction hosts), so the automated lane cannot prove a real merged download end to end; the split counts FR-008 under both `test` (composition) and `manual` (live leg). | Reported, not silently fixed: the owner decides at Gate 2 whether to accept the manual leg being discharged at Converge by a live run (extraction + merged download + import on the companion, as design probing already did once) or to require a recorded live check before merge. Cost of leaving it as-is: a YouTube-side change could break the live path between CI-green and the projector computer, surfacing only as named failed transfers. |
| A2 | LOW | consistency | `contracts/http.md` | The parse response's `fits` field is defined for known sizes; for YouTube it is always `true` because `choose_format` refuses over-cap choices at parse. The contract states this only implicitly. | Mechanical note for implementation: keep the implication (choice failure is a parse error, never a `fits:false` preview) and cover it in the T007 tests. No spec change needed. |

## Coverage

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| FR-001 | ✅ | ✅ | T006 UI, T009 e2e |
| FR-002 | ✅ | ✅ | T003 parse, T002 tests |
| FR-003 | ✅ | ✅ | T007 choice, T008 wiring |
| FR-004 | ✅ | ✅ | T005 worker |
| FR-005 | ✅ | ✅ | T006 rendering, T009 e2e |
| FR-006 | ✅ | ✅ | T005/T008 cap cases |
| FR-007 | ✅ | ✅ | T005 import and signature cases |
| FR-008 | ✅ | ✅ | T007/T008; live leg manual (A1) |
| FR-009 | ✅ | ✅ | T002/T003 guard, T009 refusals |
| FR-010 | ✅ | ✅ | T002/T003 filename cases |
| FR-011 | ✅ | ✅ | T006 refresh, T009 e2e |
| FR-012 | ✅ | ✅ | inspection at Converge |
| SC-001 | ✅ | ✅ | T009 |
| SC-002 | ✅ | ✅ | T007/T008 (+ manual leg, A1) |
| SC-003 | ✅ | ✅ | T002, T005, T009 |
| SC-004 | ✅ | ✅ | inspection at Converge |

**Coverage**: 100% · **CRITICAL**: 0 · **HIGH**: 1 · **LOW**: 1

Verification split (from the plan's traceability table): **11 test · 2 inspection · 1 manual**.

## Applied mechanically

- None required: no duplicate IDs, no orphaned references, no stale paths found between spec, plan, and tasks.

## Escalated

- A1 (the manual live-YouTube leg) is presented at Gate 2 for the owner's decision; it is not fixed silently here.
