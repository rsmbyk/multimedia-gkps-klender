# Tasks: Day/night theme mode

**Spec**: `specs/267-daynight-theme/spec.md`
**Plan**: `specs/267-daynight-theme/plan.md`
**Verification split**: 59 test · 0 inspection · 0 manual

Every traceability row is declared `test`, so each row gets a red task and the green that makes it
pass; related rows share one pair where a single code path answers them. Rows whose green is the
same code path as an earlier story's are grouped into that earlier pair rather than staged as a
later test that would already pass — `US3/AC4` and `US1/AC4` boot with `FR-004`, `US2/AC5` with
`FR-018`, `US4/AC1`, `US4/AC2` and `US4/AC5` with `US1/AC3`, and `US3/AC3` with `US3/AC1`. The
Coverage table in `analysis.md` records where each row landed.

## Phase 1 — Setup

- [X] T001 [P] Verify `specs/*/preview/shots/` already ignores the preview screenshots for this spec, and confirm the four new paths against repo conventions (`static/web/theme.js` beside `reading.js`, `tests/e2e/test_daynight_theme.py`, `multimedia/web/test_reading_position.py`, `multimedia/web/reading/middleware.py`); no new ignore entry and no moved file.

## Phase 2 — Foundational

- [X] T002 Create `tests/e2e/test_daynight_theme.py` with the shared fixture: `StaticLiveServerTestCase`, a Playwright context with `geolocation` permission and `timezone_id`, `page.add_init_script` stubs for `navigator.geolocation` and storage, `page.clock.install(time=...)` before `goto`, plus helpers that seed `gkps-theme`/`gkps-theme-week`, read `document.documentElement` attributes and the button's glyph/label, and collect console errors.
- [X] T003 [P] Create `multimedia/web/test_reading_position.py` with the server fixture: Django test client plus `RequestFactory`, settings overrides for the processor and middleware, and a helper that sets `x-vercel-ip-latitude`/`x-vercel-ip-longitude` headers on a reading-page request.
- [X] T004 [P] Write the failing server tests for `FR-022`: `test_reading_page_carries_rounded_ip_coordinates` plus the absence case (no headers), the range case (out-of-range values rejected), the cache case (`Cache-Control: private, max-age=0, must-revalidate` on coordinate-bearing HTML) and the no-log case (coordinates never logged).
- [X] T005 Add `read_ip_position` and `reading_position` to `multimedia/web/reading/context_processors.py`, create `PrivateHtmlCacheMiddleware` in `multimedia/web/reading/middleware.py`, register both in `multimedia/settings.py`, and emit `data-ip-lat`/`data-ip-lon` on `<html>` in `multimedia/web/templates/reading/base.html` so T004 passes. One validator, no third-party service.
- [X] T006 [P] Write the failing position tests: `test_position_precedence` (`FR-009`, `SC-006` — cached fix over embedded IP over timezone baseline, with range checks), `test_unreadable_timezone_falls_back_without_error` (`FR-014` — `Intl` and `getTimezoneOffset` stubbed to throw) and `test_expired_fix_is_ignored` (edge — 30-day expiry).
- [X] T007 Create `static/web/theme.js` with the position API behind `window.GKPSTheme` (`boot`, `start`, `position`): the precedence chain cached fix → embedded `data-ip-*` → timezone standard-meridian baseline, guarded timezone reads, and the rounded 30-day cache — so T006 passes. Palette and controller come in later phases.

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: Day/night is the default reading mode, the first stop of the cycle, chosen before first paint and resolved by the sun at the reader's position.
**Independent test**: `tests/e2e/test_daynight_theme.py` loads the reading page at fixed instants and asserts `data-theme`, the glyph and the label without any other story's code.

- [X] T008 [P] [US1] Write a failing `test_cycle_and_labels` for `US1/AC5`, `FR-001`, `FR-011`, `FR-012` and `SC-002`: four clicks run Day/night → Light → Dark → System → Day/night, the label reads `Day/night mode` and shows the selected mode (not the resolved palette), the `.daynight` glyph renders, and `gkps-theme` holds the clicked value.
- [X] T009 [US1] Implement the controller in `static/web/theme.js` (`setMode`, `cycle`, `current`, the four-stop order, label and glyph state) and wire it: blocking `<script src="{% static 'web/theme.js' %}">` in `multimedia/web/templates/reading/base.html` before the stylesheets, authored Day/night default and label, and the theme block plus init call removed from `static/web/reading.js` — so T008 passes.
- [X] T010 [P] [US1] Write a failing `test_invalid_stored_mode_falls_back_to_daynight` for `US1/AC6` and `FR-003`: `gkps-theme` seeded `unknown` boots to Day/night, superseding the old System default.
- [X] T011 [US1] Add boot-time validation of the stored mode in `static/web/theme.js` (anything outside `daynight|light|dark|system` reads as `daynight`) — so T010 passes.
- [X] T012 [P] [US1] Write a failing `test_unreadable_storage_falls_back_to_daynight` for `US1/AC7` and `FR-013`: a storage getter that throws still boots Day/night and the reset path is a no-op.
- [X] T013 [US1] Guard every `localStorage` access in `static/web/theme.js` with try/catch (read and write) — so T012 passes.
- [X] T014 [P] [US1] Write three failing tests around boot: `test_boot_writes_daynight_before_first_paint` (`FR-004` — authored Day/night, resolved pair written before the stylesheets), `test_first_load_records_week_without_reset` (`US3/AC4` — absent `gkps-theme-week` records the current local Monday without resetting) and `test_saved_mode_survives_until_monday` (`US1/AC4` — seeded Light, Dark and System each survive reloads until Monday).
- [X] T015 [US1] Make boot write the resolved `data-mode`/`data-theme` pair before the stylesheets and record `gkps-theme-week` on first load without resetting — so T014 passes.
- [X] T016 [P] [US1] Write three failing sun tests: `test_published_sun_times_and_polar_states` (`FR-002`, `SC-011` — −0.833° horizon, 69.6° N both solstices, polar day/night constant), `test_four_sun_states_paint_the_expected_palette` (`US1/AC1`, `US1/AC2`, `SC-001` — Jakarta, fixed clock, mocked fix, 4/4 states) and `test_reykjavik_winter_noon_is_light_afternoon_dark` (`US1/IT` — latitude, not a fixed 06:00/18:00).
- [X] T017 [US1] Implement the NOAA altitude-at-now formula against the −0.833° horizon with the polar constants in `static/web/theme.js`, and the resolver that paints light/dark for the current altitude — so T016 passes.
- [X] T018 [P] [US1] Write the failing prompt-and-cache tests: `test_granted_fix_replaces_ip_palette_within_five_seconds` (`US1/AC3` — IP paints first, fix corrects), `test_no_network_request_and_rounded_cache` (`FR-021`, `SC-012`, offline edge — one decimal, 30 days, zero fetch/XHR, re-request on a later load), `test_prompt_requested_once_after_paint` (`US4/AC1`, `FR-020`, `SC-010` — ≤1 call, hidden deferral, zero errors), `test_granted_prompt_caches_and_repaints_once` (`US4/AC2`) and `test_non_daynight_modes_never_prompt` (`US4/AC5`).
- [X] T019 [US1] Implement prompt acquisition in `static/web/theme.js`: request after `load` only while mode is Day/night, at most once per page load and never while hidden, cache the granted fix rounded to one decimal with a 30-day expiry, repaint once on the fix, and make no other network request — so T018 passes.
- [X] T020 [P] [US1] Update the six theme tests in `tests/e2e/test_reading.py` (`FR-010`, `SC-007`) to the new expectations and names — `test_dark_mode_toggles_and_persists`, `test_system_theme_follows_os_changes_when_selected`, `test_theme_button_cycles_modes_and_current_labels`, `test_system_mode_can_be_restored_after_manual_override`, `test_invalid_theme_storage_defaults_to_daynight`, `test_unavailable_theme_storage_defaults_to_daynight` (plus `test_theme_button_keeps_original_rail_style` unchanged) — and add the failing `test_os_scheme_change_is_ignored_in_daynight` for `US2/AC5` and `FR-018` in the new module.
- [X] T021 [US1] Implement the `matchMedia` system-scheme listener in `static/web/theme.js` so it reacts only when the selected mode is System (Day/night ignores OS changes) — so T020 passes.

## Phase 4 — US2 (P1)

**Goal**: a page left open crosses a sun boundary and corrects itself; a manual choice stops the boundary from touching it.
**Independent test**: fixed-clock E2E runs that cross sunrise and sunset while the page stays open.

- [X] T022 [P] [US2] Write failing `test_open_page_crosses_sunrise` and `test_open_page_crosses_sunset` for `US2/AC1`, `US2/AC2`, `FR-005` and `SC-003`: sunrise and sunset, 3 boundary runs each, on the 60-second tick.
- [X] T023 [US2] Add the 60-second re-resolve tick in `static/web/theme.js` that recomputes altitude and flips the palette at the boundary — so T022 passes.
- [X] T024 [P] [US2] Write a failing `test_hidden_page_corrects_on_visibility` for `US2/AC3`: hidden across the boundary, the palette corrects when the tab becomes visible.
- [X] T025 [US2] Handle `visibilitychange` in `static/web/theme.js` to re-resolve on return — so T024 passes.
- [X] T026 [P] [US2] Write a failing `test_manual_choice_stops_boundary_change` for `US2/AC4`: Light chosen before sunset stays Light across the boundary.
- [X] T027 [US2] Apply the resolver only while the selected mode is Day/night in `static/web/theme.js` — so T026 passes.
- [X] T028 [P] [US2] Write a failing `test_pageshow_re_resolves` for `US2/AC6` and `FR-017`: a `PageTransitionEvent` with `persisted` re-resolves before the restored page is current.
- [X] T029 [US2] Handle `pageshow` in `static/web/theme.js` — so T028 passes.
- [X] T030 [P] [US2] Write a failing `test_clock_jump_re_resolves_on_next_tick` for the clock-jump and timezone/DST edges.
- [X] T031 [US2] Recompute from `Date.now()` on every tick with no cached instants in `static/web/theme.js` — so T030 passes.

## Phase 5 — US3 (P2)

**Goal**: the first moment the page is open at or after local Monday 00:00 returns the preference to Day/night, at most once per local week.
**Independent test**: `page.clock` runs that step Sunday 23:59 → Monday 00:00 on an open page and on a fresh load.

- [X] T032 [P] [US3] Write failing `test_monday_midnight_resets_open_page` (`US3/AC1`, `FR-006`) and `test_choice_after_reset_survives_week` (`US3/AC3`, `FR-007`, `FR-008`, `SC-005` — reset writes a separate `gkps-theme-week`, the Dark chosen after the reset survives reloads for 3 simulated weeks).
- [X] T033 [US3] Make the tick compare `gkps-theme-week` with the current local Monday, reset once when older, and write the marker forward so a later choice survives — so T032 passes.
- [X] T034 [P] [US3] Write a failing `test_monday_load_paints_daynight_first` for `US3/AC2` and `SC-004`: 3 simulated weeks, no frame of the old mode before paint.
- [X] T035 [US3] Run the marker check inside boot before the stylesheets in `static/web/theme.js` — so T034 passes.
- [X] T036 [P] [US3] Write failing `test_reset_with_unavailable_storage_is_noop` (`US3/AC5`) and `test_storage_full_keeps_default` (edge): no throw, Day/night stays.
- [X] T037 [US3] Swallow quota and storage throws in the reset path of `static/web/theme.js` — so T036 passes.
- [X] T038 [P] [US3] Write failing `test_week_marker_in_future_is_rebased`, `test_other_tab_reset_is_adopted_on_next_check` and `test_unavailable_storage_click_survives_next_check` (edges — newer marker re-based, another tab's reset adopted with no corrupt write, a click survives the next check when storage is blocked).
- [X] T039 [US3] Implement the `sync` check in `static/web/theme.js` (60 s / visibility / pageshow): re-run the marker check, re-base a newer marker, and adopt `gkps-theme` only when the read succeeds and is valid — so T038 passes.

## Phase 6 — US4 (P1)

**Goal**: the geolocation prompt and every refusal degrade silently in the declared order, and a late fix never repaints after a mode change.
**Independent test**: stubbed-`navigator.geolocation` runs counting calls and reading the painted palette.

- [X] T040 [P] [US4] Write failing `test_denied_prompt_keeps_ip_palette`, `test_timeout_keeps_palette` and `test_unsupported_geolocation_falls_back` for `US4/AC3`, `US4/AC4` and `US4/AC6`: no error, no retry, palette unchanged, insecure-context error path covered.
- [X] T041 [US4] Add the silent deny/timeout/unsupported paths in `static/web/theme.js` (keep the current palette, no retry, no console error) — so T040 passes.
- [X] T042 [P] [US4] Write a failing `test_late_fix_after_mode_change_is_cached_not_painted` for the late-fix edge: a fix arriving after the mode changed is cached but never painted.
- [X] T043 [US4] Drop repaint when the mode is no longer Day/night while still writing the cache in `static/web/theme.js` — so T042 passes.

## Phase 7 — Polish

- [ ] T044 [P] Write a failing `test_control_geometry_and_focus_ring` for `FR-016` and `SC-008`: 44 px pointer / 40 px touch hit area, visible focus ring for pointer and keyboard, at 1440, 1280, 560, 500 and 320 px.
- [X] T045 Add the button box and `--focus` ring rules in `static/styles/design/components.css` — so T044 passes.
- [ ] T046 [P] Write a failing `test_reduced_motion_has_no_added_transition` for the `FR-016` reduced-motion note.
- [X] T047 Add the `prefers-reduced-motion` guard for the glyph transition in `static/styles/design/components.css` — so T046 passes.
- [ ] T048 [P] Write a failing `test_tooltip_inside_viewport_across_widths` for `FR-019` and `SC-009`: tooltip box inside the viewport at 320, 560, 720 and 1440 px, with the focus-ring flip.
- [X] T049 Add the tooltip placement/flip rules in `static/styles/design/components.css` — so T048 passes.
- [X] T050 [P] Write a failing `test_dock_ignores_daynight_and_keeps_dark_default` for `FR-015`: `gkps-theme` seeded `daynight` leaves the dock dark, its cycle still three modes, and `theme.js` never loads on `obs_dock.html`.
- [X] T051 Clamp the dock's stored mode to `light|dark|system` in the dock's own JS and confirm no `theme.js` script tag in `multimedia/web/templates/reading/obs_dock.html` — so T050 passes.
- [X] T052 Run the two changed reading modules and the new module end to end — `tests/e2e/test_daynight_theme.py`, `tests/e2e/test_reading.py` (the six updated theme tests plus `test_system_theme_follows_os_changes_when_selected`) and `tests/e2e/test_obs_dock.py` with `SC-007`'s regression anchor `ObsDockE2ETests::test_an_open_header_tints_at_half_the_hover_face` — and the `quickstart.md` commands marked post-Tasks (`manage.py check`, `makemigrations --check --dry-run`, the `curl` header check); report every result.

## Phase 8 — Delivery (each step waits for its own owner word)

- [X] T053 Re-read the traceability table against the landed code at Converge: every `FR-`, `SC-`, story row and edge has its named test present and green; write `specs/267-daynight-theme/converge.md`.
- [X] T054 Fold: write `specs/267-daynight-theme/fold.md`, make the first commit only with the suite green (spec pack, code, board row, capability delta together), per C-SDD-GIT.
- [ ] T055 On the version word: re-read `origin/develop:VERSION`, stamp the `minor` bump this slice declares (retake if taken), add the `CHANGELOG.md` line, move the card and its board row.
- [ ] T056 On the `push` word: open the PR as a draft and move the card to `In review` in its own commit with the verified anchor and PR number.
- [ ] T057 On the `merge` word: update the PR body to the card's `Done` state and squash-merge with the explicit body.
- [ ] T058 After the merge, stop the preview and base servers by PID, name the freed ports, and report converged/folded state, the verification split and the PR body.

## Phase 9 — Convergence

<!-- written by Converge only; absent until it runs -->
