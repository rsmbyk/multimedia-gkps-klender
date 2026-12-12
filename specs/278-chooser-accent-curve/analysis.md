# Analysis: The Generate chooser's chosen-option accent curves with the row

**Spec**: `specs/278-chooser-accent-curve/spec.md`
**Plan**: `specs/278-chooser-accent-curve/plan.md`
**Tasks**: `specs/278-chooser-accent-curve/tasks.md`
**Date**: 2026-12-12
**Artifacts read** (SHA-256 of the worktree files at analysis time):

| Artifact | SHA-256 |
| --- | --- |
| spec.md | `226cc3f3b67f4b48e17e70f5ddca678754d3bbf3c468f123d65722db08969084` |
| plan.md | `04c4c7848d823ebcb5f274de08838e5320d5b42b86e8792e2a72dc510a07de6d` |
| tasks.md | `e4a24ff7bfd7597ce329361a7d6ae949f0e1ad6eb788b856ad88ca886a759ac2` |
| research.md | `fdcaa542031c8a53e9f67d8bcbdf5d1387880a3bb5b4ccec4e628d74cee84a91` |
| checklists/requirements.md | `3f61eaa61bda10d0e2ca4711836c45f32b71f1406547a1b1a83d9a677aa6a023` |
| preview/README.md | `db45c88f9fedbb9e47c550b11170e9ae822150d0e4075cd4de6b8a6b2861e23a` |

**Metrics**: 4 FR · 4 SC · 7 story scenarios · 11 traceability rows · 8 tasks · 0 clarification
markers (grep-verified at Gate 1) · checklist 12 items, all unticked (reviewer-owned, SDD-15).

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A1 | LOW | evidence | `spec.md` Assumptions / `preview/README.md` | The two screenshots sent with the request did not reach the vision model; the target is read from `.edit-toast` in `components.css`, and the preview is static because the live `/tatib/332/` in this database opens the service list. | reported — owner accepts the `.edit-toast` reference and the static preview at Gate 1, or names another strip/route to reopen at Specify |
| A2 | LOW | coverage | `tasks.md` T007 / `plan.md` SC-004 | The new e2e asserts computed geometry, not a pixel profile; the 1px profile match is a preview measurement, not a test. | reported — owner may ask for a pixel e2e at Gate 2; the rule is row-scoped, so the gap is test coverage, not behaviour |
| A3 | LOW | versioning | `plan.md` Technical Context / Exit Gate | `bump: patch` vs `minor` is a judgment call for a user-visible visual change (VER-10); the plan records patch per the 277 precedent. | reported — shown at Gate 2 per C-SDD-VER; owner confirms or changes it there |

No CRITICAL findings. No HIGH findings.

## Coverage

Coverage reads Plan's traceability table (SDD-17), not a re-derivation from tasks.

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| FR-001 | ✅ | ✅ | T003 (CSS), T004 (geometry assertions), T005 (run), T006 (measure) |
| FR-002 | ✅ | ✅ | T003 (opacity 0), T004 (opacity assertions), T005 |
| FR-003 | ✅ | ✅ | T003 (diff inspection), T005 (run), T007 (base comparison) |
| FR-004 | ✅ | ✅ | T004 (new test), T005 (targeted run), T007 (base copy) |
| SC-001 | ✅ | ✅ | T004; T005 |
| SC-002 | ✅ | ✅ | T004; T005 |
| SC-003 | ✅ | ✅ | T006 (preview profile) |
| SC-004 | ✅ | ✅ | T005; T007 (base copy); T008 (diff) |
| US1/AC1–AC4 | ✅ | ✅ | T003–T006 |
| US2/AC1–AC3 | ✅ | ✅ | T003; T004; T006 |

**Coverage**: 100% (4/4 FR, 4/4 SC, 7/7 scenarios) · **CRITICAL**: 0 · **HIGH**: 0 · **LOW**: 3.

## Applied mechanically

- None. IDs are unique and sequential, every referenced path exists in the tree
  (`generate.css`, `components.css`, `test_tatib_templates.py`, `reading.md` R82, spec 266
  FR-021, both spec artifacts, the preview README), and no duplicate or orphaned requirement
  was found on the first read.

## Escalated

- A1, A2 and A3 are reported above for Gate 1/2; none is an intent fix applied silently. A1
  changes the preview basis if the owner names another strip or route; A2 changes verification
  coverage if the owner wants a pixel test; A3 is the bump judgment. Each is a Gate 2 decision
  (C-SDD-VER / C-SDD-TDD), recorded here rather than made in Analyze.

## History

- 2026-12-12 — Run 1: 0 CRITICAL, 100% coverage; A1–A3 LOW reported for Gate 1/2.
