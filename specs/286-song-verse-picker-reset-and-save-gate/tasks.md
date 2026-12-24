# Tasks: a same-song re-pick keeps the verses, and Save follows the ticked set

**Spec**: `specs/286-song-verse-picker-reset-and-save-gate/spec.md` · **Plan**: `./plan.md`
**Verification split**: 9 test · 3 inspection · 0 manual
**Bump**: `patch` (declared at Plan; applied only in the pre-merge delivery commit)

## Phase 1 — Setup

- [x] T001 Confirm the worktree is based on `75987246`; re-check spec 286 and card IDs against
  `origin/develop`: spec 286 is free, but ITEM-307 is taken by the share-unregistered-media fix,
  so the card is renumbered **ITEM-308**.
- [x] T002 Create the spec pack (spec, checklist, research, data-model, `contracts/none.md`,
  quickstart, plan) and the static states preview.

## Phase 2 — US1 (P1) 🎯 A same-song re-pick keeps the ticked verses

**Goal**: re-picking the selected song keeps the ticked verse IDs (dropping missing ones; empty
stays empty); a different song still starts at verse 1.
**Independent test**: new entry, pick a 12-verse song, tick 1/2/4, re-pick the same song →
`[1, 2, 4]` and `Bait 1–2, 4`; Edit with saved 1/3/5 → `[1, 3, 5]`; pick a different song →
`[1]` only.

- [x] T003 [P] [US1] Write failing pins for the new-entry re-pick, the Edit re-pick and the
  different-song reset.
- [x] T004 [US1] Add `currentVerseIds`, the same-song keep in `choose`, `keepIds` through
  `loadVerses`, the string-normalized filter, and `renderVerses` mapping both sides to strings so
  an explicit empty array stays empty instead of falling back to verse 1.
- [x] T005 [US1] Run the three pins: 3/3 green.

## Phase 3 — US2 (P1) 🎯 Save follows the ticked set

**Goal**: after a programmatic verse render the form gate re-runs, so a pick with auto-ticked
verse 1 enables Save and a cleared checklist disables it; an empty kept set stays empty.
**Independent test**: New entry, pick a song → Save enabled with one tick; clear all → disabled;
clear all and re-pick the same song → still disabled with zero ticks.

- [x] T006 [P] [US2] Write failing pins for the auto-verse-1 Save, the clear-all refusal and the
  empty kept-set re-pick.
- [x] T007 [US2] Add `notifyVerseChange` after the programmatic render and after the All/Clear and
  drag commits, so `entryRequired` re-evaluates the form.
- [x] T008 [US2] Extend the clear test with the empty kept-set re-pick; run the six save-gate
  tests: 6/6 green.

## Phase 4 — Polish and delivery

- [x] T009 Run the modules on the throwaway `gkps286` database: `test_required_save_gate` 6/6;
  `test_song_entry_pickers` 15/15 after enabling the disabled Save button for the server-400
  attempt; the three-module run 49/51 with two pre-existing Tatib owed-ink color failures
  (reproduced on base `75987246`); the unit suite's 5 failures + 6 errors are also pre-existing
  on base. Record, do not quarantine.
- [x] T010 Converge pass 1 and write `converge.md`; fold `reading/R30` (modified) and write
  `fold.md`; update the `docs/spec/reading.md` header.
- [x] T011 Delivery commit: spec pack, `entries.js`, the E2E pins, the board row/card (ITEM-308),
  the `docs/spec/reading.md` delta, `VERSION` 1.43.3 and the `CHANGELOG.md` patch line. Open the PR
  as a draft only after the owner's word to push; do not push before it.