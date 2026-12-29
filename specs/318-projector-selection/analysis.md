# Analysis: the projector page and the reading page select only the texts the owner named

**Date**: 2026-12-29
**Spec**: `specs/318-projector-selection/spec.md`
**Plan**: `specs/318-projector-selection/plan.md`
**Tasks**: `specs/318-projector-selection/tasks.md`
**Artifacts read** (worktree `feat/318-projector-selection` at base `f3b55d46`, all uncommitted as C-SDD-GIT requires until Fold; sha256 prefix):

| Artifact | sha256 |
| --- | --- |
| `spec.md` | `342626afdc06` |
| `plan.md` | `76ab37edd24d` |
| `research.md` | `1caa74065d11` |
| `data-model.md` | `a0c8c871d82b` |
| `quickstart.md` | `3c4eba3bc38f` |
| `tasks.md` | `88e9a5a08461` |
| `contracts/README.md` | `5ce8111af55e` |
| `checklists/requirements.md` | `85bbb6556f46` |
| `preview/index.html` | `603ae82a7395` |
| `preview/reading.html` | `2d091640d14a` |
| `preview/README.md` | `b0d6ff57ac22` |

**Status**: zero CRITICAL; 100% of the plan's 72 traceability rows accounted for

## Metrics

`9 stories · 38 AC · 16 FR · 14 SC · 72 traceability rows (68 test · 2 inspection · 2 manual) · 20 tasks · 0 unknowns · 22 checklist items`

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A1 | LOW | collision | `spec.md`, `plan.md`, `tasks.md` | Unmerged parallel slices could hold spec 318, ITEM-349, `reading/R99` or `projector/R23`. | Recheck all four at delivery (closing report); renumbering after gate 1 would reopen Specify, so the check belongs before the push the owner authorises. No intent change. |
| A2 | LOW | version | `plan.md` | `bump: patch` declares the level only; the concrete number depends on what merges first (VER-04 stamps it pre-merge). | Declared as level per VER-03; no plan change. |
| A3 | INFO | evidence | `preview/*.html` | The "after" numbers come from the marked `proposed318` blocks on two static pages built from the real structure and stylesheets, not from the production CSS rules (which land at Implement). | The blocks carry the exact proposed selectors and toggle to production values; the E2E modules at Implement measure the shipped rules. Cost of leaving: the preview stays one-block distant from the stylesheets. |
| A4 | LOW | scope boundary | `spec.md` §FR-011, `research.md` D003 | `.entry__empty-actions` (empty-service add tiles), `.entry__plus` (svg-only phone "+" row) and `.sheet__title` (action sheet entry title) are deliberately outside the unselectable set; the first still selects. | As written in FR-011 and the accepted preview; adding a selector now would be an undeclared behaviour change (SDD-23). Cost of leaving: the empty-service tiles still select; fix is a new card with one selector. |
| A5 | LOW | environment | `quickstart.md` §Not yet runnable | The E2E lane cannot run in this worktree's machine: no local `.venv` and the system Python has no Playwright package; the previews were probed from Node/Chromium instead. | Recorded in quickstart; the previews run now; at Implement the browser lane must be available (CI or a Playwright install) or the test rows are unverified — check recorded in T001/T018. |
| A6 | INFO | checklist | `checklists/requirements.md` | 22 checklist items are unticked; SDD-15 makes them reviewer-owned. | Presented unticked at gate 2 for the owner's tick; an unticked item is a change request per SDD-18. |

## Coverage

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| FR-001 | ✅ | ✅ T002–T003, T019 | projector gestures + manual context menu |
| FR-002 | ✅ | ✅ T002–T003 | copy leaves the clipboard unchanged |
| FR-003 | ✅ | ✅ T003–T004 | entries search field |
| FR-004 | ✅ | ✅ T003–T004 | Go To search field |
| FR-005 | ✅ | ✅ T002–T003, T017 | five states; loading/media by inspection |
| FR-006 | ✅ | ✅ T001, T018 | projector guards (existing suites) |
| FR-007 | ✅ | ✅ T005–T006, T019 | shell chrome + manual context menu |
| FR-008 | ✅ | ✅ T007–T008 | reading header |
| FR-009 | ✅ | ✅ T009–T010 | search + Filter sheet |
| FR-010 | ✅ | ✅ T016 | Bible/song text, `.v__n`, ≤720px rule |
| FR-011 | ✅ | ✅ T011–T012, T017 | service labels + boundaries |
| FR-012 | ✅ | ✅ T013–T014 | preview modal labels |
| FR-013 | ✅ | ✅ T006, T015 | shell search fields |
| FR-014 | ✅ | ✅ T005, T009, T011 | copy carries only the selection |
| FR-015 | ✅ | ✅ T015–T016 | stage keeps selection |
| FR-016 | ✅ | ✅ T001, T016, T018 | reading guards (existing suites) |
| SC-001 | ✅ | ✅ T002–T003 | projector drags select nothing |
| SC-002 | ✅ | ✅ T002–T003 | projector `Ctrl+A` + copy |
| SC-003 | ✅ | ✅ T002–T003 | projector double-click |
| SC-004 | ✅ | ✅ T004 | projector fields unchanged |
| SC-005 | ✅ | ✅ T001, T018 | projector neighbours green |
| SC-006 | ✅ | ✅ T005–T006, T011–T012 | reading `Ctrl+A` stage alone |
| SC-007 | ✅ | ✅ T005–T006 | reading shell regions |
| SC-008 | ✅ | ✅ T007–T008 | header |
| SC-009 | ✅ | ✅ T009–T010 | search + Filter sheet |
| SC-010 | ✅ | ✅ T011–T012, T016 | content + service labels |
| SC-011 | ✅ | ✅ T013–T014 | preview modal + read-only footer |
| SC-012 | ✅ | ✅ T015 | reading search fields |
| SC-013 | ✅ | ✅ T016 | stage control + phone width |
| SC-014 | ✅ | ✅ T001, T018 | reading neighbours green |
| US1/AC1–6 | ✅ | ✅ T002–T003 | projector stage, cue, panels, sheet, empty notice |
| US2/AC1–5 | ✅ | ✅ T004 | projector fields |
| US3/AC1–4 | ✅ | ✅ T005–T006 | reading shell |
| US4/AC1–3 | ✅ | ✅ T007–T008 | reading header |
| US5/AC1–4 | ✅ | ✅ T009–T010, T015 | search, filter panel, Filter sheet, `#searchQuery` |
| US6/AC1–4 | ✅ | ✅ T011–T012, T016 | reading content, service labels, action sheet |
| US7/AC1–3 | ✅ | ✅ T013–T014 | preview modal |
| US7/AC4 | ✅ | ✅ T013–T014 | read-only footer |
| US8/AC1–5 | ✅ | ✅ T015 | reading fields |
| US9/AC1–3 | ✅ | ✅ T015–T016 | stage control + `#searchQuery` |

**Coverage**: 100% (72/72 rows) · **CRITICAL**: 0 · **HIGH/MED/LOW/INFO**: 0/0/4/2

## Applied mechanically

- Counted the plan's traceability table: 72 rows (20 FR, 14 SC, 38 US scenario rows), split 68 test · 2 inspection · 2 manual; aligned `tasks.md`'s header to the same split.
- Checked FR-001..FR-016, SC-001..SC-014 and all 38 acceptance scenarios appear in the plan; no orphan and no duplicate ID.
- Matched the test-function names cited in the plan with the ones the tasks create (`test_projector_selection.py`: `test_computed_user_select_roots_and_fields`, `test_drag_double_click_and_triple_click_select_nothing_on_the_stage`, `test_ctrl_a_selects_nothing_and_copy_leaves_the_clipboard_unchanged`, `test_cue_entries_goto_and_shortcuts_words_do_not_select`, `test_empty_service_notice_selects_nothing`, `test_the_two_search_fields_keep_selection_and_copy`; `test_reading_selection.py`: the twelve `R` functions).
- Confirmed `data-model.md` (n/a + invariants) and `contracts/README.md` (`none`) are present rather than absent, per SDD-12.
- Confirmed `spec.md` Status is `Accepted (gate 1, 2026-12-29)` and the `specs/INDEX.md` row reads `Accepted`; the card's status stays `backlog` (owner's Ready move, BRD-04).
- Confirmed quickstart runnability: the previews run now; the E2E commands are marked not-yet-runnable with the reason (no Playwright in the local Python environment).

## Escalated

- A1 (number collision recheck at delivery), A3 (preview block as the "after" evidence), A4 (scope boundary at the empty-service tiles), A5 (E2E lane not runnable locally) and A6 (22 checklist items awaiting the owner's tick) carry the dispositions above; each goes to the owner at gate 2 with the recommendation to accept as recorded. No HIGH or CRITICAL finding.

## History

- 2026-12-29 — first analysis run (Plan + Tasks after gate 1 Accept): zero CRITICAL, 100% coverage, findings A1–A6 presented at gate 2.
- 2026-12-29 — after Implement: A5 superseded — the E2E lane proved runnable on this machine with Python 3.11.9 and a temporary venv (Django 5.2.9, Playwright 1.66.1; the pinned Django 6.1.4 / Playwright 1.47.0 venv does not exist here), so both new modules ran red-first then green; the pinned-environment re-run stays for CI. Test-detail deviations from the plan text (`.preview__ref` absent in the live editable-text modal, `All` vs `Semua`, dialog computed `text`) are recorded in `converge.md`; no requirement changed. A6: the 22 checklist items stay unticked for the owner.
