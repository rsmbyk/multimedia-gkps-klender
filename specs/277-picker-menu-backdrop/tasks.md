# Tasks: Picker menus inside the entry modal get the modal's backdrop

**Spec**: `specs/277-picker-menu-backdrop/spec.md`
**Plan**: `specs/277-picker-menu-backdrop/plan.md`
**Verification split**: 4 test · 6 inspection · 1 manual

## Phase 1 — Setup

- [X] T001 Verify the slice tree: branch `feat/277-picker-menu-backdrop`, the CSS rule and E2E in
  place, the spec pack complete, and the preview at `http://127.0.0.1:8766/tatib/332/` serving the
  patched worktree (fresh `collectstatic`). The 1440 targeted tests (new, outside-click,
  new-passage filter) are green.

## Phase 2 — Foundational

- [X] T002 Baseline: the 1200×900 capped-menu test is the known ITEM-174 red (the drawer backdrop
  swallows pointers), identical on unmodified develop; the 1440 targeted tests are green. The
  baseline is named here, not fixed in this slice.

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: every picker menu paints the modal's scrim — Book, Chapter and Song, light and dark,
closed and reduced-motion states — with the dialog's colour and 190ms animation.
**Independent test**: the new E2E plus the live probe on 8766.

- [X] T003 [US1] Write the failing E2E and run it red with the rule removed (transparent
  `::backdrop`): the failure is `rgba(0, 0, 0, 0)` vs the dialog's `rgba(20, 20, 18, 0.52)`.
  Red confirmed for the right reason (TDD-01/TDD-02).
- [X] T004 [US1] Make it pass: add `.editor__picker-menu::backdrop` with `--backdrop` and
  `modal-backdrop-in 190ms ease both`, plus a dedicated reduced-motion override after the base
  rule. No JS, HTML or token change. Green.
- [X] T005 [US1] Re-run green and probe: Song opens with `rgba(0,0,0,.68)` in dark; reduced motion
  reports `animation: none`, `duration: 0s`; narrow/flip keep the menu box and the full-viewport
  scrim; a closed menu paints no picker backdrop. Before/after luminance: dark `7812.6 → 2638.9`,
  light `59765.6 → 33115.9`.

## Phase 4 — US2 (P2)

**Goal**: Escape, outside click and option choice close only the menu; the modal stays; no new
pointer handling.
**Independent test**: the existing outside-click and new-passage filter tests plus the new test.

- [X] T006 [US2] Run the existing `test_outside_click_closes_only_the_book_menu` and
  `test_new_passage_opens_with_the_book_filter_open` with the new test — 3 tests green. The
  outside-click probe also confirms TB/SIM toggles and book selection still work with the scrim
  painted.

## Phase 5 — Polish

- [ ] T007 [US2/Polish] Full `test_entry_pickers` module / heavy suite: deferred to the push step
  per the user's heavy-suite preference. The targeted checks are green; the 1200×900 known
  ITEM-174 red is named and not fixed here.
- [X] T008 [Polish] Fold (SDD-23) after Converge: write the `modified: reading/R59` delta into
  `docs/spec/reading.md` (scrim requirement, attribution, scenario), prepend 277 to the header's
  slices and set `last folded`; write `fold.md`. Done 2026-12-11 — see `fold.md`; Converge pass 1
  is in `converge.md`.
- [ ] T009 [Polish] Delivery bookkeeping: draft PR, board `In review` commit, pre-merge commit
  applying `bump: patch` (`VERSION` + one `[Unreleased]` line) and board `Done`. Nothing is
  pushed before the owner's word (GIT-07). Pending.

## Phase 6 — Convergence

- [ ] Converge pass 1 after Implement: every row of Plan's traceability table checked by its
  declared method; outcome recorded in `converge.md`. Pending.

## Rev 2 — half strength (2026-12-11)

**Goal**: the picker scrim is half the modal's — same RGB, half alpha — and the full-strength
d1d07caa is superseded. No token, HTML or JS change.

- [X] T010 [US1] Change the rule to `color-mix(in srgb, var(--backdrop) 50%, transparent)`; rename
  the E2E to `test_picker_menu_backdrop_is_half_the_modal_scrim` and assert alpha half / RGB same;
  red with the full rule, green with the half rule. Done 2026-12-11.
- [X] T011 [US1] Restart 8766 and collectstatic; probe dark/light/reduced: dark
  `rgba(0,0,0,0.339216)` vs dialog `0.68`, light `rgba(20,20,18,0.260784)` vs `0.52`; luminance
  dark `3443.08` / light `39667.3` (full `2638.93` / `33115.9`; none `7812.6` / `59765.6`); menu
  box unchanged. Done 2026-12-11.
- [ ] T012 [Polish] Update spec/plan/research/analysis/converge/fold/preview README for rev. 2;
  commit the revision; update the card/board to half. Nothing pushed; delivery still held.