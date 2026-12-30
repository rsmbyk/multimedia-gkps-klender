# Analysis: upload progress and control for media entries and the Media Library

**Date**: 2026-12-29
**Spec**: `specs/321-upload-progress-and-cancel/spec.md`
**Plan**: `specs/321-upload-progress-and-cancel/plan.md`
**Tasks**: `specs/321-upload-progress-and-cancel/tasks.md`
**Artifacts read** (worktree `feat/321-upload-progress-and-cancel` at base `3a97014e`, all
uncommitted as C-SDD-GIT requires until Fold; sha256 prefix):

| Artifact | sha256 |
| --- | --- |
| `spec.md` | `62d15133ee51` |
| `plan.md` | `b47fe4dd3c7f` |
| `research.md` | `7cb389784f2b` |
| `data-model.md` | `f81133fe560f` |
| `quickstart.md` | `851dce28fe05` |
| `tasks.md` | `2df77a6bfe55` |
| `contracts/README.md` | `5245c7335e3e` |
| `checklists/requirements.md` | `32ccd1aae40f` |
| `preview/index.html` | `7f0620333408` |
| `preview/README.md` | `6eec9f20818a` |

**Status**: zero CRITICAL; 100% of the plan's 74 traceability rows accounted for

## Metrics

`5 stories · 26 AC · 18 FR · 11 SC · 74 traceability rows (69 test · 3 inspection · 2 manual) · 21 tasks · 0 unknowns · 29 checklist items`

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A1 | LOW | collision | `spec.md`, `plan.md`, `tasks.md` | At delivery (2026-12-30) origin/develop had taken spec 320 and ITEM-350/351 (`320-consistent-target-cue`, `319-escape-minimizes-bible-sidebar`); this slice was renumbered 321 with cards ITEM-352/353/354 and merged with develop before the push. `media-library` R13+ stayed free (develop's media-library.md ended at R12). No intent change. |
| A2 | LOW | version | `plan.md` | `bump: patch` declares the level only; the concrete number depends on what merges first (VER-04 stamps it pre-merge). | Declared as level per VER-03; no plan change. |
| A3 | INFO | evidence | `preview/index.html` | The preview's "after" states are a static page built from the real templates and stylesheets with the proposed CSS block; the shipped rules are measured by the E2E modules at Implement. | As accepted at gate 1; the E2E modules test the shipped behaviour (plan traceability). |
| A4 | LOW | consistency | `research.md` D007–D008, `plan.md` FR-011 | The companion's `DELETE /v1/transfers/<id>` answers before its worker has marked the row `cancelled` (it only sets the event). FR-011 ("the row shows Share online as soon as the cancellation is known, without waiting for the next poll") is met in the client: the acknowledged job id goes into a `dismissed` map and the row redraws at once, then an immediate `poll()` confirms the `cancelled` row — no companion endpoint is changed (FR-016). | Recorded so Implement does not add a wait to the companion; no spec change. Cost of leaving: none observable; the alternative (waiting DELETE) would change the endpoint's timing. |
| A5 | LOW | environment | `quickstart.md` §Not yet runnable | The E2E and unit lanes need the Playwright-enabled Django venv; on the machine that ran spec 318 no pinned venv existed and a temporary Python 3.11 env (Django 5.2.9, Playwright 1.66.1) was used. | Recorded in quickstart; at Implement the lane must be available (or the `test` rows are unverified) — check recorded in T001/T019. |
| A6 | INFO | checklist | `checklists/requirements.md` | 29 checklist items are unticked; SDD-15 makes them reviewer-owned. | Presented unticked at gate 2 for the owner's tick; an unticked item is a change request per SDD-18. |
| A7 | LOW | intent change | `spec.md` FR-003, `plan.md`, `tasks.md` T009 | Two existing tests (`tests/e2e/test_media_library.py::MediaEntryWithoutCompanionTests::test_cancel_during_online_upload_aborts_without_saving` and `::test_closing_during_online_upload_asks_for_confirmation`) assert spec 273's confirmation-first rule that FR-003 deliberately modifies for a media entry save. | Both are rewritten to the FR-003 rule in T009 (the confirmation still opens during the **check**); recorded because an existing passing test changes intent, not because anything is dropped (SDD-23). |
| A8 | INFO | boundary | `spec.md` FR-006, FR-016 | The pending ring is added to the Media Library row only; the Transfers dialog's stop button keeps its existing handler and look (it already disables on press and calls `poll`), and the download direction keeps its 1 MB loop. | As written (FR-016, D008); no plan change. |

## Coverage

| Requirement | In plan | In tasks | Accounts for |
| --- | --- | --- | --- |
| FR-001 | ✅ | ✅ T006, T008 | Save button disabled, its own label shows the saving state |
| FR-002 | ✅ | ✅ T006, T008 | same-frame label; `Uploading… N%` with a total on import and online; `Saving…` otherwise |
| FR-003 | ✅ | ✅ T006, T009, T018 | non-cancellable save; confirmation kept for the check (inspection) |
| FR-004 | ✅ | ✅ T006, T008 | failure restores `Save`; success closes |
| FR-005 | ✅ | ✅ T006, T008 | edit save progress; no-byte save not relabelled |
| FR-006 | ✅ | ✅ T013, T015 | pending ring before any answer; slot, height, hover/focus; clicks ignored |
| FR-007 | ✅ | ✅ T013, T014, T015 | determinate ring when active (50% at 1024/2048) |
| FR-008 | ✅ | ✅ T013, T015 | refusal returns the button and names the cause |
| FR-009 | ✅ | ✅ T013, T017 | in-place progress; no rebuild |
| FR-010 | ✅ | ✅ T002–T003, T013, T016 | companion ≤ 64 KB after cancel; `cancelled` |
| FR-011 | ✅ | ✅ T013, T016 | cancel answers at once; Share online without a poll wait |
| FR-012 | ✅ | ✅ T013, T016 | cancel failure restores and names the failure |
| FR-013 | ✅ | ✅ T006, T011 | dialog names the missing configuration before a file is chosen |
| FR-013 server answer | ✅ | ✅ T004–T005 | `GET /media-library/cloud/config/` |
| FR-013 save refused, no request, no entry | ✅ | ✅ T006, T011 | |
| FR-014 | ✅ | ✅ T006, T011 | configured fallback unchanged; real-R2 row manual |
| FR-015 | ✅ | ✅ T006, T011, T013, T015 | reachable local path and row readings unchanged |
| FR-016 | ✅ | ✅ T003, T013, T016, T018 | endpoints, poll cadence, Transfers unchanged; stop cancels |
| FR-017 | ✅ | ✅ T006, T007 | `Checking…` in the drop area; check still cancellable/replaceable |
| FR-018 | ✅ | ✅ T006, T010, T012, T018 | file non-replaceable while saving; controls return; cache busters |
| SC-001 | ✅ | ✅ T006, T008 | live working label from the press, tracking the bytes |
| SC-002 | ✅ | ✅ T006, T009 | Save and Cancel both disabled while saving |
| SC-003 | ✅ | ✅ T006, T009 | Cancel, backdrop, Escape do nothing; the save completes |
| SC-004 | ✅ | ✅ T013, T015 | indefinite ring before the network answers |
| SC-005 | ✅ | ✅ T013, T015 | 50% at 1024 of 2048 |
| SC-006 | ✅ | ✅ T002–T003, T013, T016 | unit bound + E2E at once |
| SC-007 | ✅ | ✅ T013, T017 | the cancel element survives a progress poll |
| SC-008 | ✅ | ✅ T004–T005, T006, T011 | dialog says so; no request; no entry |
| SC-009 | ✅ | ✅ T006, T008 | button carries progress; no overlay/bar/spinner |
| SC-010 | ✅ | ✅ T006, T007 | `Checking…` after choosing a file |
| SC-011 | ✅ | ✅ T006, T010 | file non-replaceable while saving; controls return |
| US1/AC1–10 | ✅ | ✅ T006–T010 | check state, press label, import percent, online percent, no total, inert cancel, failure, success, edit, replace lock |
| US2/AC1–4 | ✅ | ✅ T013–T015 | pending ring, determinate, refusal, geometry |
| US3/AC1–5 | ✅ | ✅ T002–T003, T013, T016–T017 | bound, at once, in place, failure, finished upload |
| US4/AC1–4 | ✅ | ✅ T004–T006, T011 | unconfigured wording, refusal, configured fallback, reachable path |
| US5/AC1–3 | ✅ | ✅ T013, T016–T018 | idle poll, Transfers stop, online glyph |

**Coverage**: 100% (74/74 rows) · **CRITICAL**: 0 · **HIGH/MED/LOW/INFO**: 0/0/5/4

## Applied mechanically

- Counted the plan's traceability table: 74 rows (60 FR and SC rows, 26 US scenario rows, 4 edge
  rows plus supporting rows), split 69 test · 3 inspection · 2 manual; aligned `tasks.md`'s
  header to the same split.
- Checked FR-001..FR-018, SC-001..SC-011 and all 26 acceptance scenarios appear in the plan; no
  orphan and no duplicate ID.
- Matched the test-function names cited in the plan with the ones the tasks create (`E`:
  `tests/e2e/test_media_entry_save_progress.py`; `L`:
  `tests/e2e/test_media_library_share_progress.py`; `U`: `multimedia/test_local_media.py`
  `UploadCancelTests`; `V`: `multimedia/web/test_media.py` `CloudConfigTests`).
- Confirmed `data-model.md` (n/a + invariants I1–I10) and `contracts/README.md` (one new internal
  endpoint + the unchanged contracts) are present rather than absent, per SDD-12.
- Confirmed `spec.md` Status is `Accepted (gate 1, 2026-12-29)` and the `specs/INDEX.md` row reads
  `Accepted`; the three cards' status stays `backlog` (owner's Ready move, BRD-04).
- Confirmed quickstart runnability: the preview opens now; the unit and E2E commands are named
  with the existing tooling (`scripts/run_e2e.py`, `manage.py test`).
- Checked the spec's `[NEEDS CLARIFICATION]` count: 0; 29 checklist items present.

## Escalated

- A1 (number collision recheck at delivery), A3 (preview block as the "after" evidence), A4 (the
  client-side dismissed map for FR-011; no companion wait), A5 (E2E lane environment), A6 (29
  unticked checklist items awaiting the owner's tick) and A7 (two existing tests rewritten to the
  FR-003 rule) carry the dispositions above; each goes to the owner at gate 2 with the
  recommendation to accept as recorded. No HIGH or CRITICAL finding.

## History

- 2026-12-29 — first analysis run (Plan + Tasks after gate 1 Accept): zero CRITICAL, 100%
  coverage, findings A1–A8 presented at gate 2.
