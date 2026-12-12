# Tasks: Discard Use template progress from the leave confirmation

**Spec**: `specs/274-discard-use-template-progress/spec.md`
**Plan**: `specs/274-discard-use-template-progress/plan.md`
**Verification split**: 14 test · 3 inspection · 0 manual

## Phase 1 — Setup

- [X] T001 Verify the slice tree: branch `feat/274-discard-use-template-progress`, no product
  code changed yet, preview opens at
  `specs/274-discard-use-template-progress/preview/index.html` (quickstart commands).

## Phase 2 — Foundational

- [X] T002 Baseline both progress E2E modules on the untouched slice tree
  (`tests.e2e.test_use_template_progress`, `tests.e2e.test_use_template_progress_persist`) and
  record any failure by test name — the D007 baseline a later failure is compared against.
  Baseline (2026-12-11): 32 tests, 1 failure — `test_cancel_backdrop_and_escape_each_show_the_
  leave_confirm` (`how='escape'`: the leave layer stayed hidden) on the untouched tree.
  Pre-existing per A3/SC-003; named here, not fixed in this slice.

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: Discard in the leave confirmation clears the whole saved record and closes.
**Independent test**: settle a slot, cancel, click Discard — record gone, modal hidden, reopen
empty, other template's record intact.

- [X] T003 [US1] Write the two failing tests in `tests/e2e/test_use_template_progress.py` —
  `test_discard_clears_the_saved_progress_and_closes` (danger face, box left of Stay, copy
  sentence, record cleared, reopen empty) and
  `test_discard_leaves_another_templates_progress_untouched` — and run them red for the right
  reason (no Discard button), per TDD-01/TDD-02. Red confirmed: the card text was
  "Stay / Leave" only, both tests failing on the missing Discard.
- [X] T004 [US1] Make them pass: add the Discard button (filled danger face, first in the row)
  and the copy sentence in `multimedia/web/templates/reading/_generate_modal.html`, and the
  `[data-leave-discard]` branch (`clearSaved()`, clear `settled`, hide, `close()`) in
  `static/web/generate.js`. No CSS, no `enter-primary.js` change (D002–D005).
- [X] T005 [US1] Re-run the two new tests green; confirm by inspection that Discard fires no
  request and writes nothing server-side (US1/AC4, SC-004). Green confirmed (2 tests OK);
  inspection: the branch only calls `clearSaved()`/`close()` — no `fetch`, no form, no URL.

## Phase 4 — US2 (P2)

**Goal**: Stay, Leave and the clean silent close are unchanged.
**Independent test**: the existing spec 253/255 tests for those paths.

- [X] T006 [US2] Run the existing Stay/Leave/clean-close tests
  (`test_stay_keeps_the_modal_and_the_settled_rows`,
  `test_leave_closes_and_the_progress_survives`,
  `test_a_clean_modal_closes_without_a_confirm`) — green, or a named baseline failure from T002.
  Green (3 tests OK).

## Phase 5 — Polish

- [X] T007 Run both progress modules in full; classify every failure against the T002 baseline
  (D007/SC-003) and name any pre-existing one in the closing report. Result: 34 tests, 1
  failure — the T002 baseline `how='escape'` failure only, identical before and after.
- [X] T008 Fold (SDD-23): write the `modified: reading/R67` delta into `docs/spec/reading.md`
  with scenarios, only once Converged; declare the `reading/R65` clean-close behaviour unchanged.
  Done 2026-12-11 — see `fold.md` (G1 not folded, tracked as ITEM-294).
- [X] T009 Delivery bookkeeping after the closing report and the owner's word to push (GIT-07):
  draft PR, board `In review` commit, then the pre-merge commit applying `bump: patch`
  (`VERSION` + one `[Unreleased]` line) and board `Done` (C-SDD-VER, C-BOARD-GIT). Nothing is
  pushed before that word. Done: owner word 2026-12-11 ("push and merge, then cleanup");
  PR #705, anchor #704 (retitled ITEM-295 after the origin renumber), in-review commit pushed
  and PR marked ready, this pre-merge commit stamps 1.40.1 + Done; squash merge follows.

## Phase 6 — Convergence

- [X] Converge pass 1 (2026-12-11): every traceability row checked by its declared method —
  see `converge.md`. Outcome: Converged with one accepted gap G1 (the pre-existing Escape-route
  failure, baselined at T002), tracked as ITEM-294; nothing `missing`, `contradicts` or
  `unrequested` in this slice.
