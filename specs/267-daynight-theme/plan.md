# Implementation Plan: Day/night theme mode

**Spec**: `specs/267-daynight-theme/spec.md`
**Branch**: `feat/267-daynight-theme`
**Bump**: `minor`
**Preview**: `specs/267-daynight-theme/preview/`

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12, Django 4.0; browser JavaScript in the repo's ES5 style (no build step) |
| Primary dependencies | Django, WhiteNoise, Playwright (tests only). No new runtime dependency. |
| Storage | `localStorage` for the preference, week marker, and fix; Vercel request headers for the IP coordinates. No database change. |
| Testing | Django test runner; Playwright Python E2E from `StaticLiveServerTestCase` |
| Target platform | Vercel `@vercel/python`, Python 3.12; evergreen Chromium, Firefox, and WebKit |
| Project type | Server-rendered Django application with vanilla JS |
| Performance goals | One extra blocking static request (≈12 KB uncompressed, ≈4 KB gzipped, hashed and cached); boot under 5 ms; no new layout shift; one 60-second timer while a page is open; zero HTTP requests for the resolution itself |
| Constraints | Pre-paint correctness; no third-party geolocation or IP service; coordinates stay client-side; no server storage or logging; the OBS dock and projector unchanged |
| Scale / scope | Public reading pages only; one preference per browser origin; no per-user server state |

## Constitution Check

| Principle | Status | Note |
| --- | --- | --- |
| No constitution file | pass | `CONSTITUTION.md` is absent; SDD-01 makes it optional and never auto-created. Nothing to check beyond the repo rules in `docs/PROCESS.md`. |

Re-checked after Phase 1: **pass** — the design adds no new dependency, no database change, no new
HTTP route, and no third-party call; it stays inside the repo's existing static/template/context
patterns.

## Phase 0 — Research

See `research.md`. **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — the browser records (preference, week marker, position fix), the document-only
  IP variant, and the three derived values (resolved appearance, position source, daylight state); no
  database tables.
- `contracts/` — `contracts/theme-api.md` states the `window.GKPSTheme` surface, the DOM attributes,
  the three storage keys, the `ip_position` context, and the cache header.
- `quickstart.md` — how to run the app, the five test commands, the preview probe, and the checks.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| US1/AC1 | `static/web/theme.js`, `multimedia/web/templates/reading/base.html` | `test` → `tests/e2e/test_daynight_theme.py::test_four_sun_states_paint_the_expected_palette` | Jakarta, fixed clock, mocked fix |
| US1/AC2 | same | `test` → `tests/e2e/test_daynight_theme.py::test_four_sun_states_paint_the_expected_palette` | After-sunset state |
| US1/AC3 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_granted_fix_replaces_ip_palette_within_five_seconds` | IP paints first, fix corrects |
| US1/AC4 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_saved_mode_survives_until_monday` | Light, Dark, System each seeded |
| US1/AC5 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_cycle_and_labels` | Four clicks, glyph and label |
| US1/AC6 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_invalid_stored_mode_falls_back_to_daynight` | `unknown` |
| US1/AC7 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_unreadable_storage_falls_back_to_daynight` | Storage getter throws |
| US1/IT | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_reykjavik_winter_noon_is_light_afternoon_dark` | Latitude, not a fixed 06:00/18:00 |
| US2/AC1 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_open_page_crosses_sunrise` | 60-second tick |
| US2/AC2 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_open_page_crosses_sunset` | 60-second tick |
| US2/AC3 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_hidden_page_corrects_on_visibility` | Hidden across the boundary |
| US2/AC4 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_manual_choice_stops_boundary_change` | Light chosen before sunset |
| US2/AC5 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_os_scheme_change_is_ignored_in_daynight` | OS flips, palette does not |
| US2/AC6 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_pageshow_re_resolves` | `PageTransitionEvent` with `persisted` |
| US3/AC1 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_monday_midnight_resets_open_page` | Sunday 23:59 → Monday |
| US3/AC2 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_monday_load_paints_daynight_first` | Root attribute before paint |
| US3/AC3 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_choice_after_reset_survives_week` | Dark on Monday survives reloads |
| US3/AC4 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_first_load_records_week_without_reset` | Marker written, mode kept |
| US3/AC5 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_reset_with_unavailable_storage_is_noop` | No throw, Day/night stays |
| US4/AC1 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_prompt_requested_once_after_paint` | Stubbed call count |
| US4/AC2 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_granted_prompt_caches_and_repaints_once` | Fix cached and painted |
| US4/AC3 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_denied_prompt_keeps_ip_palette` | No error, no retry |
| US4/AC4 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_timeout_keeps_palette` | Silent fallback |
| US4/AC5 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_non_daynight_modes_never_prompt` | Zero calls |
| US4/AC6 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_unsupported_geolocation_falls_back` | API removed; insecure-context error path |
| FR-001 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_cycle_and_labels` | Four modes, click order |
| FR-002 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_published_sun_times_and_polar_states` | −0.833°, polar day/night |
| FR-003 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_invalid_stored_mode_falls_back_to_daynight` | Supersedes the System default |
| FR-004 | `multimedia/web/templates/reading/base.html`, `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_boot_writes_daynight_before_first_paint` | Authored `daynight`; boot writes the resolved pair before the stylesheets |
| FR-005 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_open_page_crosses_sunrise` | And sunset |
| FR-006 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_monday_midnight_resets_open_page` | Local Monday 00:00 |
| FR-007 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_choice_after_reset_survives_week` | Once per week |
| FR-008 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_choice_after_reset_survives_week` | Separate `gkps-theme-week` |
| FR-009 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_position_precedence` | Cached fix, IP, baseline; range checks |
| FR-010 | `static/web/theme.js` | `test` → `tests/e2e/test_reading.py::ReadingE2ETests::test_system_theme_follows_os_changes_when_selected` | Existing behaviour retained |
| FR-011 | `multimedia/web/templates/reading/base.html`, `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_cycle_and_labels` | `Day/night mode`, `.daynight` glyph |
| FR-012 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_cycle_and_labels` | `gkps-theme` value after a click |
| FR-013 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_unreadable_storage_falls_back_to_daynight` | Reset is a no-op |
| FR-014 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_unreadable_timezone_falls_back_without_error` | `Intl` and `getTimezoneOffset` stubbed; current offset then UTC |
| FR-015 | `multimedia/web/templates/reading/base.html`, `multimedia/web/templates/reading/obs_dock.html` | `test` → `tests/e2e/test_daynight_theme.py::test_dock_ignores_daynight_and_keeps_dark_default` | Dock not loaded by `theme.js` |
| FR-016 | `static/styles/design/components.css`, `multimedia/web/templates/reading/base.html` | `test` → `tests/e2e/test_daynight_theme.py::test_control_geometry_and_focus_ring` | 44/40 px, pointer and keyboard; reduced motion in `test_reduced_motion_has_no_added_transition` |
| FR-017 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_pageshow_re_resolves` | Before the restored page is current |
| FR-018 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_os_scheme_change_is_ignored_in_daynight` | Only System reacts |
| FR-019 | `static/styles/design/components.css` | `test` → `tests/e2e/test_daynight_theme.py::test_tooltip_inside_viewport_across_widths` | 320, 560, 720, 1440 px; focus ring and flip |
| FR-020 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_prompt_requested_once_after_paint` | ≤1 call; hidden deferral, denial, timeout, unsupported, late-fix tests |
| FR-021 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_no_network_request_and_rounded_cache` | One decimal, 30 days; re-request on a later load |
| FR-022 | `multimedia/web/reading/context_processors.py`, `multimedia/web/reading/middleware.py` | `test` → `multimedia/web/test_reading_position.py::test_reading_page_carries_rounded_ip_coordinates` | One `read_ip_position` validator; plus absence, range, cache, no-log, and dock tests |
| SC-001 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_four_sun_states_paint_the_expected_palette` | 4/4 states |
| SC-002 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_cycle_and_labels` | 4 assertions |
| SC-003 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_open_page_crosses_sunrise` | Sunrise and sunset, 3 boundary runs each |
| SC-004 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_monday_load_paints_daynight_first` | 3 simulated weeks; no old-mode frame |
| SC-005 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_choice_after_reset_survives_week` | 3 simulated weeks |
| SC-006 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_position_precedence` | Fix over IP over baseline; denial leaves IP |
| SC-007 | `tests/e2e/test_reading.py`, `tests/e2e/test_obs_dock.py` | `test` → `tests/e2e/test_reading.py::ReadingE2ETests.test_system_theme_follows_os_changes_when_selected` + `tests/e2e/test_obs_dock.py::ObsDockE2ETests::test_an_open_header_tints_at_half_the_hover_face` | Six theme tests updated; both full modules run for no unrelated regression |
| SC-008 | `static/styles/design/components.css` | `test` → `tests/e2e/test_daynight_theme.py::test_control_geometry_and_focus_ring` | 1440, 1280, 560, 500, 320 px |
| SC-009 | `static/styles/design/components.css` | `test` → `tests/e2e/test_daynight_theme.py::test_tooltip_inside_viewport_across_widths` | Tooltip box at 320 and 720 px; focus ring |
| SC-010 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_prompt_requested_once_after_paint` | ≤1 call; zero for Light/Dark/System; denial, timeout, unsupported; 0 errors |
| SC-011 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_published_sun_times_and_polar_states` | 69.6° N, both solstices |
| SC-012 | `static/web/theme.js` | `test` → `tests/e2e/test_daynight_theme.py::test_no_network_request_and_rounded_cache` | Zero fetch/XHR, rounded store |

**Verification split**: 59 test · 0 inspection · 0 manual

### Edge coverage

| Edge case | Test |
| --- | --- |
| Horizon instant resolves Light | `test_published_sun_times_and_polar_states` (altitude at the crossing) |
| Polar day / polar night | `test_published_sun_times_and_polar_states` |
| Expired fix | `test_expired_fix_is_ignored` |
| Travel after a cached fix | `test_granted_fix_replaces_ip_palette_within_five_seconds` |
| Offline | `test_no_network_request_and_rounded_cache` (no resolver request) |
| Late fix after a mode change | `test_late_fix_after_mode_change_is_cached_not_painted` |
| Timezone / DST change | `test_unreadable_timezone_falls_back_without_error` and `test_clock_jump_re_resolves_on_next_tick` |
| Clock jump | `test_clock_jump_re_resolves_on_next_tick` |
| Week marker in the future | `test_week_marker_in_future_is_rebased` |
| Another tab reset first | `test_other_tab_reset_is_adopted_on_next_check` (no corrupt write) |
| Storage full | `test_storage_full_keeps_default` |
| Storage blocked after a click | `test_unavailable_storage_click_survives_next_check` |
| Reduced motion | `test_reduced_motion_has_no_added_transition` |
| Dock reads `daynight` | `test_dock_ignores_daynight_and_keeps_dark_default` |

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| — | No constitution or repo-rule violation. | — |

## Project Structure

### Documentation

```
specs/267-daynight-theme/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  contracts/  checklists/  preview/
```

### Source

```
static/web/theme.js                              new — resolver, position chain, sun maths, reset,
                                                 prompt, controller
multimedia/web/templates/reading/base.html       blocking script, data attributes, fourth glyph,
                                                 authored label and default
multimedia/web/reading/context_processors.py     reading_position + read_ip_position
multimedia/web/reading/middleware.py             PrivateHtmlCacheMiddleware
multimedia/settings.py                           processor and middleware registration
static/web/reading.js                            theme block and init call removed
static/styles/design/components.css              daynight glyph rule, focus ring, tooltip flip
tests/e2e/test_daynight_theme.py                 new E2E module
tests/e2e/test_reading.py                        six theme tests updated
multimedia/web/test_reading_position.py          new server tests
```

### Structure Decision

`theme.js` lives at `static/web/` beside `reading.js` because that is where this repo keeps browser
modules and because the template loads it with `{% static %}`; a nested folder would be the only one
of its kind. The server side joins the existing reading context-processor module rather than creating
a new app: `reading_position` is the same kind of request-derived value as `sidebar_editors`, and the
middleware gets its own file because `settings.MIDDLEWARE` needs a dotted path. The tests split by
subject: the new module owns every Day/night scenario, and `test_reading.py` keeps only the six
existing theme tests whose expectations the new default and cycle change.

## Exit Gate

Run 2026-12-06; all seven checks pass, and every quickstart command that can run before Tasks was
executed in this worktree.

- Requirement coverage: 59/59 rows — 22 FR, 12 SC, and 25 story rows (US1–US4 plus US1/IT); no gaps
  and no extras.
- Entity coverage: 6/6 spec entities modelled in `data-model.md`; `Resolved appearance` is an added
  derived value, not a missing or extra spec entity.
- Interface coverage: 6/6 rows in `contracts/README.md` resolve to `contracts/theme-api.md` —
  `GKPSTheme`, the HTML payload, `ip_position`, the Vercel headers, the cache header, and the three
  storage keys.
- Decision provenance: `D001`–`D010`, each with Decision / Rationale / Alternatives / Provenance;
  nine `research` and one `preview` (D010, approved at gate 1). The owner decisions remain in the
  spec's Clarifications.
- Constitution conformance: `CONSTITUTION.md` is absent; the Phase 0 and Phase 1 re-checks are both
  pass and add no dependency, table, route, or third-party call.
- Zero unknowns: `research.md` reports 0 and `## Open` is empty.
- Verification declared: 59 `test` rows, 0 inspection, 0 manual; every row names a file and a test
  function. `quickstart.md` marks the two new modules and the renamed reading tests as post-Tasks;
  `manage.py check`, `makemigrations --check --dry-run`, one existing theme E2E test, and the preview
  probe ran successfully on 2026-12-06.
