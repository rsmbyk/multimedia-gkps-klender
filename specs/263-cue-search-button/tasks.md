# Tasks: Go To search button in the projector corner cue

**Spec**: `specs/263-cue-search-button/spec.md`
**Plan**: `specs/263-cue-search-button/plan.md`
**Verification split**: 22 test · 4 inspection · 0 manual

The template, CSS and JS edits were applied in the worktree before gate 1 so the preview was the
real code path. Their green tasks below confirm that accepted edit rather than re-authoring it.

## Phase 1 — Setup

- [X] T001 [P] Verify `specs/*/preview/shots/` is ignored and no new ignore entry is needed; leave the checked-in probe and helper in `specs/263-cue-search-button/preview/`.

## Phase 2 — Foundational

- [X] T002 Create `tests/e2e/test_cue_search_button.py` with the `StaticLiveServerTestCase` fixture, Playwright setup, a service with text/song/audio entries and the helpers for reading cue boxes, colours, focus and panel flags.

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: a pointer operator can open the existing Go To panel from the corner cue.
**Independent test**: click `#cue-find` on service 312 and read the panel, focus and cue boxes.

- [X] T003 [US1] Write a failing `test_click_opens_go_to_and_focuses_input` for US1/AC1, FR-002, SC-001.
- [X] T004 [US1] Confirm the accepted `multimedia/web/templates/reading/projector_controls.html` button and the `projector.js` `openFind('g')` call make T003 pass.
- [X] T005 [US1] Write a failing `test_button_states_match_service_list` for US1/AC2, FR-001, SC-003.
- [X] T006 [US1] Confirm the accepted shared `.cue-service, .cue-find` block in `static/styles/design/projector.css` makes T005 pass.
- [X] T007 [US1] Write a failing `test_focus_visible_outline` for US1/AC4 and the focus half of FR-001.
- [X] T008 [US1] Confirm the accepted 1px/3px focus rule on `.cue-find:focus-visible` makes T007 pass.
- [X] T009 [US1] Write a failing `test_chosen_result_follows_existing_go_to_flow` for US1/AC3.
- [X] T010 [US1] Confirm the unchanged `openFind('g')` / lookup / detour path makes T009 pass; no new Go To code is added.
- [X] T011 [US1] Write a failing `test_cue_geometry_shifts_by_26px` for FR-006 and SC-002.
- [X] T012 [US1] Confirm the accepted 24px shared box plus the 2px `.cue-find` margin makes T011 pass.

## Phase 4 — US2 (P2)

**Goal**: the new control obeys the same gates as the rest of the quiet HUD.
**Independent test**: empty service, overlay click, recording, `G`/Escape and `C` against the live route.

- [X] T013 [US2] Write a failing `test_empty_stage_keeps_cue_find` for US2/AC1, the empty half of FR-005 and SC-005.
- [X] T014 [US2] Confirm the accepted cue markup has no stage gate on the button, making T013 pass.
- [X] T015 [US2] Write a failing `test_overlay_click_over_button_closes_panel` for US2/AC2, FR-004 and the overlay half of SC-004.
- [X] T016 [US2] Confirm the accepted `closeFind()` write of `aria-expanded` and the absent button toggle make T015 pass.
- [X] T017 [US2] Write a failing `test_audio_playback_ignores_cue_find` for US2/AC3 and the playback half of FR-005.
- [X] T018 [US2] Confirm the accepted `audioPlaying()` guard in the click handler makes T017 pass.
- [X] T019 [US2] Write a failing `test_go_to_key_and_escape_mirror_button` for US2/AC5, FR-003 and the keyboard half of SC-004.
- [X] T020 [US2] Confirm the accepted `aria-expanded` writes in `openFind`/`closeFind` and the `cueFind.blur()` in `closeLayers()` make T019 pass.
- [X] T021 [US2] Write a failing `test_corner_hidden_hides_cue_find` for US2/AC6 and the `C` half of FR-005.
- [X] T022 [US2] Confirm the existing `cue.hidden = hide` path hides the button with the cue, making T021 pass.

## Phase 5 — Edge and Polish

- [X] T023 [P] Write a failing `test_other_layers_block_cue_find` for the keys/service-list edge.
- [X] T024 [P] Confirm the accepted layer guards make T023 pass.
- [X] T025 [P] Write a failing `test_narrow_window_keeps_button_box` for the narrow-window edge.
- [X] T026 [P] Confirm the accepted box declarations and unchanged `.cue` overflow rules make T025 pass.
- [X] T027 [P] Inspect FR-007, US2/AC4 and the index-loading edge: keydown block unchanged, `gotoBusy` guard intact, probe shows the existing loading line/spinner.
- [X] T028 [P] Inspect FR-008: `git diff --name-only` contains only the three source files and the spec pack — no model, route, migration or settings change.

## Phase 6 — Delivery (each step waits for its own owner word)

- [X] T029 Create `ITEM-285` in `Ready` with the spec/branch fields and declared patch before the first push; verify the tracker anchor number if one is opened.
- [X] T030 Run the targeted module with a throwaway database: `eval "$(python specs/263-cue-search-button/preview/db_url.py gkps263)"` then `manage.py test tests.e2e.test_cue_search_button --keepdb --noinput`; report the result. Full suite waits for the push step.
- [X] T031 Converge against the traceability table and Fold `projector/R19`; write `converge.md` and `fold.md`, make the first commit only when green.
- [X] T032 Pre-merge delivery commit: re-read `origin/develop:VERSION`, stamp `1.37.22` (retake if taken), add the `CHANGELOG.md` line, close the card `Done` and move its board row.
- [X] T033 On the `push` word: open the PR as a draft and move the card to `In review` in its own commit with the verified anchor and PR number.
- [X] T034 On the `merge` word: update the PR body to the card's `Done` state and squash-merge with the explicit body.
- [X] T035 After the merge, stop the preview and base servers by PID, name the freed ports, and report converged/folded state, verification split and PR body.

## Phase 7 — Convergence

<!-- written by Converge only; absent until it runs -->
