# Tasks: Show service media in the OBS media scenes

**Spec**: `specs/276-obs-media-source/spec.md`
**Plan**: `specs/276-obs-media-source/plan.md`
**Verification split**: 21 test · 1 inspection · 3 manual

## Phase 1 — Setup

- [X] T001 Verify the slice tree: branch `feat/276-obs-media-source`, no product
  code changed yet, preview opens at
  `specs/276-obs-media-source/preview/index.html` (quickstart commands).

## Phase 2 — Foundational

- [X] T002 Baseline the neighbouring suites on the untouched slice tree
  (`multimedia.web.test_obs_media` does not exist yet;
  `tests.e2e.test_obs_dock`, `tests.e2e.test_projector`,
  `tests.e2e.test_media_library`, `multimedia.web.test_media`) and record
  every failure by test name — the baseline later failures are compared
  against. Baseline (2026-12-12, dock suites): 27 tests, 2 failures +
  1 error — `test_the_standard_properties_stay_out_of_blink`,
  `test_a_wide_dock_keeps_the_picker_in_one_column`,
  `test_the_chevron_marks_the_state_and_the_eligible_rows` (error).
- [ ] T003 Run the OBS spike on the streaming computer (quickstart §OBS
  spike): event delivery + order in Studio Mode, unmuted programmatic
  playback, HTTPS→loopback companion fetch. Record the outcome under
  research D010. Any failed leg activates FR-008's pre-decided fallback;
  a failed loopback fetch stops the slice for escalation.
  **Deferred to ITEM-302**: needs the owner's OBS machine; research
  (D002/D003/D010) settled the design and the fallback in the meantime.

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: the media source follows the dock's pointed media entry, holds it
across songs/text, paints stills and deck pages contain-fit, and remembers
page/fit/pan/position per entry.
**Independent test**: point the dock at a media entry, preview the media
scene, and see the right image/page; step to a song and back and see the
same held frame.

- [X] T004 [US1] Write the failing tests — `test_media_source_paints_nothing_without_state_and_has_no_focusable_controls`,
  `test_media_source_holds_held_entry_across_a_song_entry`,
  `test_media_memory_restores_page_fit_and_pan_per_entry`,
  `test_media_source_paints_nothing_when_bytes_are_missing_locally`,
  `test_deck_has_no_fit_toggle_or_pad_row` (in `tests/e2e/test_obs_media_source.py`)
  and the route/template units in `multimedia/web/test_obs_media.py` — and
  run them red for the right reason (no route/page), per TDD-01/TDD-02.
- [X] T005 [US1] Make them pass: route + view + `obs_media.html`, `obs-media.js`
  (follow/hold/resolve via islands, per-entry memory, loader reuse,
  transparent-on-missing), `media-fit.js` (contain path first).
- [X] T006 [US1] Re-run the US1 tests green; confirm by inspection that the
  source page holds no focusable element and fetches nothing but islands
  and companion bytes.

## Phase 4 — US2 (P1)

**Goal**: cued video restarts on scene entry, resumes only by hand, and the
dock cannot navigate away from a playing video silently.
**Independent test**: preview a cued video (starts from 0:00), pause it,
step away and back (frozen frame), press play (resumes); attempt every
navigation method while playing and meet the prompt each time.

- [X] T007 [US2] Write the failing tests —
  `test_video_transport_play_pause_stop_semantics`,
  `test_playing_video_prompts_before_any_navigation_method` (in
  `tests/e2e/test_obs_dock.py`),
  `test_returning_to_a_video_entry_stays_paused_until_play`,
  `test_video_loads_paused_at_remembered_position_contain_fit`,
  `test_scene_entry_restarts_held_video_from_beginning` (event dispatch;
  the real-OBS leg is SC-003's manual spike) — red for the right reason.
- [X] T008 [US2] Make them pass: dock transport play/pause/stop (icon-only,
  spec 266 faces), the navigation guard at the D005 choke point reading
  `gkps-media-info.playing`, source video state + OBS event listeners
  (FR-008, or its fallback if T003 failed a leg).
- [X] T009 [US2] Re-run the US2 tests green; confirm by inspection that no
  navigation path in `obs_dock.html` bypasses the guard.

## Phase 5 — US3 (P2)

**Goal**: images/PDFs fit-toggle and joystick-pan per entry; page strip;
mid-service uploads become paintable without a refresh.
**Independent test**: fit-width a tall page, scroll with the joystick,
step away and back to the same fit/scroll; upload a new entry mid-test and
watch it appear in the dock and paint on the source.

- [X] T010 [US3] Write the failing tests —
  `test_fit_toggle_cycles_and_t_key_toggles_fit_with_keysheet_line`,
  `test_pad_row_appears_only_on_overflow_and_pan_stops_dead_on_release`,
  `test_pan_clamps_to_overflow_and_recenters_on_fit_change`,
  `test_overflow_recomputed_on_resize`,
  `test_page_strip_jumps_pages_and_remembers_per_entry`,
  `test_dock_reconcile_downloads_missing_bytes_and_marks_ready`,
  `test_replaced_file_takes_over_on_held_source_without_refresh`,
  `test_transport_contextual_slot_by_entry_kind` — red for the right reason.
- [X] T011 [US3] Make them pass: fit toggle (owner-supplied directional
  glyphs) + `T` shortcut + keysheet line, page strip in the bait slot,
  conditional pad row with the spring-back rate joystick (axis-locked,
  stop-dead), `media-fit.js` width/height paths, dock byte reconcile
  (D006), source re-resolve on poll.
- [X] T012 [US3] Re-run the US3 tests green, including the axis-lock and
  release-stops assertions.

## Phase 6 — Polish

- [X] T013 Run the full neighbouring matrix (`test_obs_media`,
  `test_obs_media_source`, `test_obs_dock`, `test_projector`,
  `test_media_library`, `multimedia.web.test_media`); classify every
  failure against the T002 baseline and name any pre-existing one.
  Result (2026-12-12): new suites green (`test_obs_media` 4,
  `test_obs_media_source` 16, dock guard test); every neighbour failure
  is a recorded baseline or a full-matrix load flake spot-verified
  passing isolated / on `develop` — see `converge.md`.
- [X] T014 Fold (SDD-23), only once Converged: write the capability delta
  into `docs/spec/overlay.md` (new media-source requirements; declare the
  caption overlay's R6 unchanged for text screens) per the capability-home
  decision in the plan.
- [ ] T015 Delivery bookkeeping after the closing report and the owner's
  word to push (GIT-07): draft PR, board `In review` commit, then the
  pre-merge commit applying `bump: minor` (`VERSION` + one `[Unreleased]`
  line) and board `Done`. Nothing is pushed before that word.

## Phase 7 — Convergence

- [X] Converge pass 1 (2026-12-12): every traceability row checked by its
  declared method — see `converge.md`. Outcome: Converged with one accepted
  verification gap G1 (FR-008/SC-001/SC-003 site legs), tracked as ITEM-302;
  nothing `missing`, `contradicts` or `unrequested`.
