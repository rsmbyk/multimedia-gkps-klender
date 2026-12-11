# Tasks: Softer scrollbars

**Spec**: `specs/270-softer-scrollbars/spec.md`
**Plan**: `specs/270-softer-scrollbars/plan.md`
**Verification split**: 28 test · 7 inspection · 0 manual

The preview's CSS/JS is already in this tree, uncommitted, as gate-1 measurement material (the
spec 244 precedent). Implement therefore writes the tests against the accepted drawing and
fixes defects the tests expose; against unmodified `develop` the updated pins fail today (3 red
in `tests.test_design_scrollbars`), which is the TDD red evidence.

## Phase 1 — Setup

- [X] T001 [P] Verify the ignore files cover `.env`/`db.sqlite3` in this worktree and that `specs/270-softer-scrollbars/preview/` is ordinary tracked pack material; no new entry needed.

## Phase 2 — Foundational

- [X] T002 Read the spec-087 scrollbar class in `tests/e2e/test_reading.py` (occupied width, surface-probe column), the picker-edge module and the projector-keys sheet assertions; record the exact expected-value updates (5px→4px, thumb colour format) before editing any of them.

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: every surface paints the flat 4px bar with dim resting tones; scrolling morphs the thumb bright and back.
**Independent test**: computed lane 4px + resting/active thumb colours on a scrolling pane, light and dark.

- [X] T003 [US1] Update the pins in `tests/test_design_scrollbars.py`: bar width 5px→4px (rename to `test_the_custom_bar_is_four_pixels_and_buttonless`) and resting hexes/ratios (`#C9C3B2` 1.62, `#3A372F` 1.56), for FR-001, FR-002, SC-001, SC-003, US1/AC1, US1/AC4.
- [X] T004 [US1] Add `test_the_thumb_morphs_via_the_registered_property`, `test_the_padded_panes_reserve_their_lane_inside_padding` and `test_the_sheet_and_find_panel_join_the_shared_drawing` to `tests/test_design_scrollbars.py` (morph wiring, per-pane gutter/padding values, sheet/find rules, no pane-hover `--scroll-dim` rule), for FR-001–FR-004 (in part), FR-009, SC-001–SC-003, US1/AC2, US1/AC3, US2/AC2.
- [X] T005 [US1] Add E2E `test_the_panel_thumb_morphs_when_the_list_scrolls` to the spec-087 class in `tests/e2e/test_reading.py`: resting thumb, mid-morph strictly between tones after a scroll, active tone after the morph, resting again after idle+morph — for FR-002, FR-003, SC-003, US1/AC2 (the harness already forces classic scrollbars).
- [X] T006 [US1] Run `tests.test_design_scrollbars` and the new morph scenario; fix sheet/script defects until green (no spec change).

## Phase 4 — US2 (P1)

**Goal**: padded panes never shift when the bar appears; the flat 4px thumb is grabbable.
**Independent test**: first-row box identical Short vs Long on the panel list; a drag on its thumb scrolls it.

- [X] T007 [US2] Update the spec-087 class in `tests/e2e/test_reading.py`: occupied width 5→4 and the surface-probe column 5px→4px, for FR-004, FR-005 (in part), SC-002, US2/AC1, US3/AC1.
- [X] T008 [US2] Run `tests/e2e/test_picker_menu_scrollbar_edge.py` and `tests/e2e/test_song_modal_scrollbar.py`; update only thickness pins to 4px where they encode the lane, seating assertions unchanged — for FR-006, SC-004, US3/AC2.
- [X] T009 [US2] Add E2E `test_the_panel_thumb_can_be_dragged` to the spec-087 class: press on the panel thumb and drag ~60px in the classic-forced harness, assert `scrollTop` moved — for SC-006, US2/AC4.

## Phase 5 — US3 (P2)

**Goal**: edge panes and the standalone projector surfaces carry the same flat 4px drawing; seated bars keep their seats.
**Independent test**: projector sheet bar reads 4px in the dark resting tone; Transfers scenarios stay green.

- [X] T010 [US3] Update the sheet assertions in `tests/e2e/test_projector_keys.py` (width `5px`→`4px`, thumb computed colour to the new dark resting value in the harness's format) and run that scenario — for FR-009, SC-001.
- [X] T011 [US3] Run the Transfers scenarios in `tests/e2e/test_media_library.py`; update thickness pins if any (seating/end-inset assertions unchanged) — for FR-006, SC-004, US3/AC3.

## Phase 6 — Edge and Polish

- [X] T012 [P] Inspect the hidden-bar rules and the mini `gutter: auto` for FR-007; grep the three sheets for any pane-hover `--scroll-dim` rule (must be none) and for the reduced-motion `0ms` blocks (must be present).
- [X] T013 [P] Inspect `git diff --name-only`: only the five stylesheets, `scrollbars.js`, three template script tags, the test files above, card/board and this pack.
- [X] T014 [P] Run the targeted set together — `tests.test_design_scrollbars`, the spec-087 class, picker-edge, song-modal, projector-keys sheet scenario, media Transfers — all green; full suite deferred to push.

## Phase 7 — Delivery (each step waits for its own owner word)

- [X] T015 Converge against the traceability table and Fold: create `reading/R77`, modify `projector/R9` and the media-library Transfers rule (5px→4px), note the shared-drawing thickness under `reading/R59`; write `converge.md` and `fold.md`; first commit only when the targeted suite is green.
- [ ] T016 Pre-merge delivery commit: owner promotes `ITEM-291` to Ready (anchor issue created then, per BRD-10); re-read `origin/develop:VERSION`, stamp the next patch (retake if taken), add the `CHANGELOG.md` line, close the card and move its board row on the owner's word.
- [ ] T017 On the `push` word: open the PR as a draft, write the card's `pr:` and move it to `In review` in its own commit, then mark ready.
- [ ] T018 On the `merge` word: set the card's `Done` state in the PR body and squash-merge with the explicit body.

## Phase 8 — Convergence

- [X] T019 Pass 1 (2026-12-10): checked every traceability row by its declared method — F1 spec-wording correction applied (give-back arithmetic), F2 pre-existing E2E failures accepted as identical-on-develop, F3 shorthand left-padding bug fixed at Implement. See `converge.md`.
- [X] T020 Revision 6 (2026-12-10): shorten the scroll-activity idle window 1000ms → 300ms at the owner's request (`scrollbars.js`), re-probe live timing, adjust the morph E2E samples, update spec/plan/research and folded `reading/R77`; commit as its own revision commit.
- [X] T021 Revision 7 (2026-12-10): shorten again, 300ms → 100ms at the owner's request; re-probe live (pulse peak ~75% toward active, dim by ~250ms), adjust morph E2E + design pin, update spec/plan/research and folded `reading/R77`; own revision commit.
- [X] T022 Revision 8 (2026-12-10): flat 4px → flat 2px at the owner's decision (4px still ungrabbable; spend the thinness); padding compensation +1px → +3px, design/E2E pins to 2px, spec/plan/research and folded `reading/R77`/`R9`/`R1` updated; re-probed insets + drags; own revision commit.
- [X] T023 Revision 9 (2026-12-11): flat 2px → flat 3px at the owner's decision (2px too thin to see confidently); padding compensation +3px → +2px, design/E2E pins to 3px, spec/plan/research and folded `reading/R77`/`R9`/`R1` updated; re-probed insets + drags; own revision commit.
- [X] T024 Revision 10 (2026-12-11): JS grab-assist strip at the owner's decision (3px-target misses read as track-click jumps; lag measured ≤1px, classic painting confirmed); `scrollbars.js` assist + E2E strip-drag/no-jump scenarios + design pin; spec/plan/research and folded `reading/R77` updated (FR-008 exception); own revision commit.
- [X] T025 Revision 11 (2026-12-11): snap bright while dragging at the owner's decision (measured lag exonerates mechanics; colour trail removed for drags); `is-dragging` in script + three sheets, E2E snap scenario + design pin; spec/research and folded `reading/R77` updated; own revision commit.
- [X] T026 Revision 12 (2026-12-11): scope the morph transition to inventoried scrollers and snap the document thumb (measured whole-document per-frame restyle: tatib page drag 6853ms → 1008ms wall); class renamed `is-scrolldragging`; design pin for scoping; spec/research and folded `reading/R77` updated; own revision commit.
- [X] T027 Revision 13 (2026-12-11): show the real 3px bar in the song-mode second sidebar (tatib entries had neither bar nor chevrons — spec-004 rule combination, diagnosed live); scoped override + design pin + E2E scenario; spec/research and folded `reading/R77` updated; own revision commit.
- [X] T028 Revision 14 (2026-12-11): dimmer resting tones at the owner's request (light 1.62→1.35:1, dark 1.56→1.34:1); tokens + design-band pins + morph E2E updated; spec/research/plan and folded `reading/R77` updated; own revision commit.
- [X] T029 Revision 15 (2026-12-11): slightly dimmer again at the owner's request (light 1.35→1.31:1, dark 1.34→1.28:1); tokens + design-band pins + morph E2E updated; spec/research/plan and folded `reading/R77` updated; own revision commit.
- [X] T030 Revision 16 (2026-12-11): slightly dimmer again at the owner's request (light 1.31→1.27:1, dark 1.28→1.25:1); tokens + design-band pins + morph E2E updated; spec/research/plan and folded `reading/R77` updated; own revision commit.
- [X] T031 Revision 17 (2026-12-11): hover/active slightly brighter at the owner's request (light 2.95→3.10:1, dark 3.02→3.16:1); tokens + design-band pins + morph/snap E2E updated; spec/research/plan and folded `reading/R77` updated; own revision commit.
- [X] T026 Revision 12 (2026-12-11): scope the morph transition to inventoried scrollers and snap the document thumb (measured whole-document per-frame restyle: tatib page drag 6853ms → 1008ms wall); class renamed `is-scrolldragging`; design pin for scoping; spec/research and folded `reading/R77` updated; own revision commit.
