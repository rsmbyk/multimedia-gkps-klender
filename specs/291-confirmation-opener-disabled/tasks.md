# Tasks: Confirmation buttons stay enabled while their dialog is open

**Spec**: `specs/291-confirmation-opener-disabled/spec.md`
**Plan**: `specs/291-confirmation-opener-disabled/plan.md`
**Verification split**: 31 test · 6 inspection · 0 manual
**Task order**: Setup → Foundational → US1 → US2 → US3 → US4 → US5 → US6 → Polish.
Every changed behaviour is red before green. FR/SC rows are discharged by the
same test functions named in the plan; neighbour regressions are single run
tasks (spec 289 precedent).

## Phase 1 — Setup

- [x] T001 Verify the slice worktree/branch and that the lane from `quickstart.md` runs on the base (`a59e5baf`): the six neighbour dialog tests pass — `../multimedia-gkps-klender-291`

## Phase 2 — Foundational

- [x] T002 Scaffold the five E2E files: `StaticLiveServerTestCase`, `e2e` tags, Playwright guards, helpers to open each surface, and route stubs for failed POSTs — no product code

## Phase 3 — US1 (P1) 🎯 Copy as template

- [x] T003 [US1] Red: opening disables the header button (US1/AC1, FR-001) — `tests/e2e/test_confirmation_button_lock.py`
- [x] T004 [US1] Green: disable the opener in the delegated click path before `showModal()` — `static/web/editors.js`
- [x] T005 [US1] Red: Leave guard keeps the button disabled until Leave (US1/AC2, SC-001) — `tests/e2e/test_confirmation_button_lock.py`
- [x] T006 [US1] Green: unlock on the copy dialog's `close` event (D001) — `static/web/editors.js`
- [x] T007 [US1] Red: Cancel/Escape/scrim/Leave each unlock and reopen works (US1/AC3, FR-001) — `tests/e2e/test_confirmation_button_lock.py`
- [x] T008 [US1] Green: confirm the single `close` listener covers every route — `static/web/editors.js`
- [x] T009 [US1] Red: failed accept stays disabled, Name edit does not unlock, reopen reapplies the gate (US1/AC4, FR-003, SC-004) — `tests/e2e/test_confirmation_button_lock.py`
- [x] T010 [US1] Green: keep accept disabled on failure; reapply name gating on next open — `static/web/editors.js`
- [x] T011 [US1] Red: a re-rendered fragment starts with an unlocked opener — `tests/e2e/test_confirmation_button_lock.py`
- [x] T012 [US1] Green: no module-level lock survives a fresh button — `static/web/editors.js`

## Phase 4 — US2 (P1) 🎯 Generate Create

- [x] T013 [US2] Red: opening disables footer Create (US2/AC1, FR-001) — `tests/e2e/test_confirmation_button_lock.py`
- [x] T014 [US2] Green: add `showConfirm()`/`hideConfirm()` helpers (D002) — `static/web/generate.js`
- [x] T015 [US2] Red: Cancel/Escape/layer click unlock Create (US2/AC2, SC-001, SC-002) — `tests/e2e/test_confirmation_button_lock.py`
- [x] T016 [US2] Green: funnel every layer toggle through `hideConfirm()` — `static/web/generate.js`
- [x] T017 [US2] Red: close/refusal/fresh open unlock and hide the layer (US2/AC3) — `tests/e2e/test_confirmation_button_lock.py`
- [x] T018 [US2] Green: route `close()`, `attemptClose()`, refusal and `reset()` through `hideConfirm()` — `static/web/generate.js`
- [x] T019 [US2] Red: no name/date never locks (US2/AC4, FR-002, SC-002) — `tests/e2e/test_confirmation_button_lock.py`
- [x] T020 [US2] Green: keep validation return before `showConfirm()` — `static/web/generate.js`
- [x] T021 [US2] Red: failed accept stays disabled until reopen (US2/AC5, FR-003, SC-004) — `tests/e2e/test_confirmation_button_lock.py`
- [x] T022 [US2] Green: keep accept disabled in both failure branches; enable in `showConfirm()` — `static/web/generate.js`

## Phase 5 — US3 (P2) 🎯 Sidebar record delete

- [x] T023 [US3] Red: opening disables the clicked row button (US3/AC1, FR-001, SC-005) — `tests/e2e/test_sidebar_delete_confirm_lock.py`
- [x] T024 [US3] Green: disable the tracked `trigger` in `openDeleteConfirm()` — `static/web/editors.js`
- [x] T025 [US3] Red: Cancel/backdrop/Escape unlock and reopen works (US3/AC2, SC-005) — `tests/e2e/test_sidebar_delete_confirm_lock.py`
- [x] T026 [US3] Green: re-enable `trigger` on confirmation close — `static/web/editors.js`
- [x] T027 [US3] Red: failed delete accept stays disabled until reopen; `R70` gate preserved (US3/AC3, FR-003, SC-004) — `tests/e2e/test_sidebar_delete_confirm_lock.py`
- [x] T028 [US3] Green: keep accept disabled after `release()` in the catch; restore on next open — `static/web/editors.js`

## Phase 6 — US4 (P2) 🎯 Preview mode switch

- [x] T029 [US4] Red: opening disables the pending mode button (US4/AC1, FR-001, SC-005) — `tests/e2e/test_preview_mode_confirm_lock.py`
- [x] T030 [US4] Green: disable `pendingButton` when the popover opens — `static/web/preview.js`
- [x] T031 [US4] Red: Cancel/scrim/Escape/dialog cancel unlock (US4/AC2, SC-005) — `tests/e2e/test_preview_mode_confirm_lock.py`
- [x] T032 [US4] Green: unlock in the shared `cancelConfirmation()` — `static/web/preview.js`
- [x] T033 [US4] Red: failed save accept stays disabled until reopen (US4/AC3, FR-003, SC-004) — `tests/e2e/test_preview_mode_confirm_lock.py`
- [x] T034 [US4] Green: keep accept disabled after `finally`; restore on next open — `static/web/preview.js`

## Phase 7 — US5 (P2) 🎯 Media Library Remove

- [x] T035 [US5] Red: opening disables the fresh row button (US5/AC1, FR-001, SC-005) — `tests/e2e/test_media_remove_confirm_lock.py`
- [x] T036 [US5] Green: capture the post-`refresh()` button and disable it — `static/web/media-library.js`
- [x] T037 [US5] Red: Cancel/scrim/Escape unlock and reopen works (US5/AC2, SC-005) — `tests/e2e/test_media_remove_confirm_lock.py`
- [x] T038 [US5] Green: re-enable on every `closeDialog()` route — `static/web/media-library.js`
- [x] T039 [US5] Red: failed remove accept stays disabled until reopen (US5/AC3, FR-003, SC-004) — `tests/e2e/test_media_remove_confirm_lock.py`
- [x] T040 [US5] Green: add busy + persistent-failure lock to `#mediaConfirmRemove`; restore on open — `static/web/media-library.js`

## Phase 8 — US6 (P2) 🎯 Entry delete accept

- [x] T041 [US6] Red: failed delete accept stays disabled (US6/AC1, FR-003, SC-004) — `tests/e2e/test_entry_delete_accept_lock.py`
- [x] T042 [US6] Green: drop the `deleteButton.disabled = false` line in the catch — `static/web/entries.js`
- [x] T043 [US6] Red: reopening builds an enabled accept (US6/AC2) — `tests/e2e/test_entry_delete_accept_lock.py`
- [x] T044 [US6] Green: confirm `confirmDelete()`'s fresh button needs no extra unlock — `static/web/entries.js`

## Phase 9 — Polish

- [x] T045 [P] Inspection: changed-file list has only the five scripts and five E2E files; no `static/styles/**`, `songs_verse.js` or `obs-dock.js` (FR-004/005, SC-006)
- [x] T046 Run the six neighbour dialog tests green (SC-003)
- [x] T047 [P] Inspection: static preview specimens cover all five openers and six failed accepts with no CSS change (UI/UX)
- [x] T048 Run `node --check` on the five scripts and `makemigrations --check --dry-run`
- [ ] T049 Fold preparation (executed at Fold): add `reading/R85`, board/card moves, patch bump + changelog in the pre-merge delivery commit — `docs/spec/reading.md`, `backlog/`, `VERSION`, `CHANGELOG.md`

## Phase 10 — Convergence

<!-- written by Converge only; absent until it runs -->
