# Analysis: the projector remembers where each PDF, deck, text, song, and passage entry was left

**Spec**: `specs/322-projector-entry-position-memory/spec.md` (Accepted — gate 1, 2026-12-31)
**Analysed**: 2026-12-31 · **Stage**: Plan/Tasks (gate 2 review copy)
**Branch**: `fix/322-projector-entry-position-memory` · **Card**: ITEM-355 (Speccing)
**Bump**: patch (declared at Plan)

## Artifacts

| Artifact | SHA-256 (first 12) |
| --- | --- |
| `spec.md` | `ecb8ea63d5fe` |
| `plan.md` | `74b5b1d11660` |
| `research.md` | `ba354a8338cd` |
| `data-model.md` | `c27e192f7d34` |
| `contracts/README.md` | `ed976bf99d2f` |
| `quickstart.md` | `a86d12e1b426` |
| `tasks.md` | `196ed1dc2631` |
| `checklists/requirements.md` | `c1028dc40464` |

Preview: `preview/index.html` (static, gate-1 accepted with the corrected trailing-rest rule);
its checked states and limits are in `preview/README.md`.

## Metrics

- 6 user stories · 39 acceptance scenarios · 12 functional requirements · 10 success criteria ·
  61 traceability rows
- Verification split: **59 test · 2 inspection · 0 manual**
- 14 tasks, sequential; every `test` row has a red-first task and a make-pass task
- 0 open unknowns in `research.md` · 0 open `[NEEDS CLARIFICATION]` markers
- Checklist: **22 items, all unticked** (owner-owned; no item self-ticked)
- Findings: **4** — 0 critical · 0 high · 0 medium · 2 low · 2 info
- Coverage: **100%** of FR-001–FR-012, SC-001–SC-010 and all 39 US1–US6 acceptance scenarios
  have a component and a verification method; every task maps to at least one requirement row

## Coverage check

| Requirement group | Traceability rows | Verification method(s) | Status |
| --- | --- | --- | --- |
| FR-001–FR-012 | 12 | 12 test (some rows multiple functions) | covered |
| SC-001–SC-010 | 10 | 9 test, 1 inspection (SC-008) | covered |
| US1/AC1–AC4 | 4 | test | covered |
| US2/AC1–AC8 | 8 | test | covered |
| US3/AC1–AC7 | 7 | test | covered |
| US4/AC1–AC8 | 8 | test | covered |
| US5/AC1–AC6 | 6 | test | covered |
| US6/AC1–AC5 | 5 | test | covered |
| US6/AC6 | 1 | inspection (run focused guard suites; read unchanged fit/pan/ring paths) | covered |
| Tasks → requirements | 14 tasks | each task lists its FR/SC/US/AC; T002–T013 pair red-first tests with make-pass code | covered |

No requirement row is orphaned (row without component or verification), no test function cited
in `plan.md` is missing from `tasks.md`, and no task lacks a requirement mapping. All 37 test
functions are distributed across T002 (3), T004 (8), T006 (6), T008 (12), T010 (4), T012 (4).

## Findings

| # | Severity | Area | Finding | Recommendation / disposition | Cost |
| --- | --- | --- | --- | --- | --- |
| F001 | LOW | Consistency | FR-007 says changed content starts at the first position "as `projector/R17` requires", while R17 allows title-only edits, reordering and reflow to bump entry data; a memory keyed or gated on raw `entry.version` would wrongly reset a title-only edit or reorder. | **Resolved in plan:** research D004 and data-model I9 reconcile memory by content/identity rules mirroring `display-transitions.js::decide` (title-only/reorder keep; changed text/media content drops; passage keeps a surviving verse; song keeps an unchanged lyric/split and clamps split; missing falls back first); `decide` stays unchanged. Tasks T005, T007, T009, T013; E2E `test_live_display_transitions` guard. | none |
| F002 | LOW | Environment | The E2E lane cannot run on this worktree machine yet: no `.venv` with Django/Playwright (`python` is 3.14.6 without `playwright`). The 37 new E2E tests and guard suites cannot be executed before Implement sets up the pinned environment. | **Accepted and recorded:** `quickstart.md` §Not yet runnable and T001/T013 require recording the real run result or the environment reason; no pass is claimed now. Run with `requirements-dev.txt` + Chromium before Fold; if still unavailable, hand to CI's pinned environment and say so in Converge/History. | one environment setup step before E2E verification; no code cost |
| F003 | INFO | Consistency | The original completion reading (last content → trailing rest completes) contradicted the rest screen comment and the existing PDF/deck tests, which step page 3 → rest → back and expect page 3 (`test_projector_steps_within_pdf_before_adjacent_entry`, `test_projector_steps_within_slides_before_adjacent_entry`). | **Resolved by owner at gate 1 (2026-12-31):** trailing rest stays unfinished; completion/reset only when advancing normally from the rest into the next entry. Recorded in spec US2/AC8, US3/AC7, US4/AC8, FR-005, FR-011, SC-009, Edge Cases, preview and README; research D005; existing two tests stay unchanged and are expected green (verify in T005/T013). | none |
| F004 | INFO | Process | All 22 checklist items are unticked (owner-owned), and 2 traceability rows are `inspection` rather than automated `test` (SC-008, US6/AC6). | **Presented at gate 2:** checklist items and the split (59 test · 2 inspection · 0 manual) are in the gate-2 materials; the 2 inspection rows name the exact focused suites and source paths to read and require real results only. Agent does not tick checklist items. | none |

No CRITICAL or HIGH finding; no requirement gap, contradiction, vague metric or untestable
requirement remains after gate 1 clarification. No open question is left in `research.md`.

## Recommended gate 2 decision

Accept the plan, research, data model (no persisted entities, invariants I1–I13), contracts
(none external), quickstart, tasks (14, story-ordered) and this analysis; tick the 22 checklist
items if satisfied. Implement remains blocked until gate 2 is accepted and the owner moves
ITEM-355 to Ready (BRD-04). No commits, pushes or checklist ticks were made by the agent.

## Phase 1: Convergence (2026-12-31)

- Pass 1 in `converge.md`: every one of the 61 traceability rows checked by its declared method —
  59 test rows exercised by `tests.e2e.test_projector_entry_position` (37 tests OK) and the 11
  focused guard suites (91 tests OK); 2 inspection rows (SC-008, US6/AC6) checked by those runs
  and a source-diff read (`static/web/projector.js` only production file changed;
  `display-transitions.js`, templates, CSS, URLs, server, storage and dependencies untouched).
- Gaps: 0 missing · 0 partial · 0 contradicts · 0 unrequested. Deviations recorded in
  `converge.md`: (1) internal `entry.key + '#' + entry.pk` key for media entries whose payload
  key is shared (`pdf_sha256`/`slides_sha256`); (2) red-first was not observed — module written
  after JS due runner interruption, first run 35 pass / 2 harness errors, final 37 OK; (3) local
  E2E venv uses Python 3.14.6 + Django 6.1.4 + Playwright 1.66.1 because pinned Playwright 1.47
  cannot build on 3.14 (CI pinned remains authority); (4) no existing test rewritten or skipped.
- All 14 tasks marked `[X]` as they landed (SDD-20); checklist 22 items remain unticked
  (owner-owned). Fold written: `projector/R24` added, header moved and slice prepended.

## History

- 2026-12-31 — Plan/Tasks/Analyze completed after owner gate 1 acceptance of the corrected spec
  (trailing rest unfinished). 61 traceability rows (59 test · 2 inspection · 0 manual), 14 tasks,
  0 unknowns, 4 findings (2 low, 2 info; 0 critical/high), 100% coverage; checklist 22 unticked;
  gate 2 presented.
- 2026-12-31 — Gate 2 accepted by owner (move card Ready and implement). Implement landed all 14
  tasks in `static/web/projector.js` and new `tests/e2e/test_projector_entry_position.py`;
  Converge pass 1: 0 requirement gaps, 37 new E2E tests OK, 91 guard tests OK; Fold: `projector/R24`
  added, `fold.md` written. Deviations: media position key suffix, red-first not observed, local
  venv versions; checklist still unticked. Fold commit made; delivery bump/changelog/PR pending
  owner word on push.
