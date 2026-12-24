# Implementation Plan: Show service media in the OBS media scenes

**Spec**: `specs/276-obs-media-source/spec.md`
**Branch**: `feat/276-obs-media-source`
**Bump**: `minor`
**Preview**: `specs/276-obs-media-source/preview/index.html` (static; fetching unverified there — see spec UI/UX)
**Gate 1**: Accepted, 2026-12-12

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 + Django 4.0 server-rendered templates; ES5-style vanilla JS (`'use strict'` IIFEs, `window.GKPS*` globals) |
| Primary dependencies | None new. Existing seams: `display.js`/`obs-dock.js` transport, `GKPSMediaImage/Audio/Video/PDF` loaders, `media-handoff.js` endpoints, `_projector_data` islands |
| Storage | Browser-profile records `gkps-media*` (data-model.md); companion SQLite + named volume unchanged; no DB migration |
| Testing | Django unit tests beside apps; Playwright E2E through `LiveServerTestCase` (`tests/e2e/`), classicist TDD |
| Target platform | OBS browser source (CEF) + OBS dock on the streaming computer; production origin or local web app origin per setup |
| Project type | Existing Django app; one new route/page, dock transport additions, no server payload changes |
| Performance goals | Streamed slide/image reveal is a local loopback fetch + paint; no spinner may ever reach program (SC-001). Pan follows pointer at display rate with no layout thrash beyond a transform |
| Constraints | No new dock; entry list/expanded entries untouched; no scene-name configuration; decks/video contain-only; guard dock-only; projector untouched |
| Scale / scope | One page + one JS module, dock transport surgery, companion reconcile in the dock; files listed in Project Structure |

**Bump rationale**: `minor` — a new user-visible capability (media on the
livestream) with no breaking change, per VER-10. Applied in the pre-merge
delivery commit (C-SDD-VER) with one `### Added` line in `## [Unreleased]`.

## Constitution Check

No `CONSTITUTION.md` exists; SDD-01 says it is never auto-created. The check
passes by absence. The repo bars that matter — owner gates held, no commits
before Fold, no push without the owner's word, board ships in the PR — are
process, not code shape, and the plan's task list carries them.

Re-checked after Phase 1: still passes. Phase 1 adds browser-profile records
and consumes existing endpoints; no new dependency, endpoint or stored
server shape.

## Phase 0 — Research

See `research.md` (D001 signals, D002 autoplay flag, D003 control levels,
D004 state records, D005 guard choke point, D006 dock reconcile, D007 fit
math, D008 route, D009 page-count publish-back, D010 spike-with-fallback).
**Unknowns remaining: 0** for design purposes — the installed-OBS spike is
an Implementation verification with its fallback pre-decided (FR-008).

## Phase 1 — Design

- `data-model.md` — the three profile records and the derived held entry.
- `contracts/` — `README.md`: route, records, companion and Django
  endpoints consumed unchanged.
- `quickstart.md` — run the dock + source against the local stack, the
  owner-machine OBS spike, and the verify commands.

## Traceability

New tests are named here so Implement writes them red first (TDD-01).
E2E lives in `tests/e2e/test_obs_media_source.py` (new) and
`tests/e2e/test_obs_dock.py` (guard/transport additions); unit tests in
`multimedia/web/test_obs_media.py`. Companion bytes in E2E ride the
existing loopback-interception pattern from the media/projector suites.

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 — listen-only media page, transparent, no focusable chrome | `obs_media.html`, `obs-media.js` | `test` — `test_media_source_paints_nothing_without_state_and_has_no_focusable_controls` | |
| FR-002 — follows last media entry, holds across songs/goto | `obs-media.js` (poll + hold) | `test` — `test_media_source_holds_held_entry_across_a_song_entry` | |
| FR-003 — per-entry memory + reset rules | `obs-media.js` memory | `test` — `test_media_memory_restores_page_fit_and_pan_per_entry` | file-replacement reset asserted in the same test's second half |
| FR-004 — return restores frame, never auto-resumes | `obs-media.js` | `test` — `test_returning_to_a_video_entry_stays_paused_until_play` | |
| FR-005 — local verified bytes only; missing paints transparent | `obs-media.js` + loaders | `test` — `test_media_source_paints_nothing_when_bytes_are_missing_locally` | route-blocked companion |
| FR-006 — dock reconcile downloads + shows byte state | `obs-dock.js` (reconcile) | `test` — `test_dock_reconcile_downloads_missing_bytes_and_marks_ready` (fake R2 harness, spec 273 pattern) | |
| FR-007 — video contain-fit, loaded paused at remembered position | `obs-media.js`, `media-fit.js` | `test` — `test_video_loads_paused_at_remembered_position_contain_fit` | |
| FR-008 — scene-entry restart+play; inactive pause+rewind | `obs-media.js` (OBS listeners) | `manual` — quickstart spike on the OBS computer (event log, order, sound); E2E dispatch of both events covers the page logic under SC-003 | fallback pre-decided |
| FR-009 — transport play/pause toggle + stop | `obs_dock.html`, `obs-dock.js` | `test` — `test_video_transport_play_pause_stop_semantics` | |
| FR-010 — switch guard on every navigation method | `obs-dock.js` navigation choke point (D005) | `test` — `test_playing_video_prompts_before_any_navigation_method` (click, arrows, strip, recenter, goto, back) | |
| FR-011 — contain default; decks always contain | `obs-media.js` | `test` — `test_deck_has_no_fit_toggle_or_pad_row` + image contain assertion | |
| FR-012 — page strip in bait slot, tap jumps, remembered | `obs_dock.html`, `obs-dock.js`, `gkps-media-info.page_count` | `test` — `test_page_strip_jumps_pages_and_remembers_per_entry` | |
| FR-013 — fit toggle cycle, glyphs, `T` + keysheet | `obs_dock.html`, `obs-dock.js`, `obs-dock.css` | `test` — `test_fit_toggle_cycles_and_t_key_toggles_fit_with_keysheet_line` | cycle incl. contain (gate-1 assumption) |
| FR-014 — conditional pad row, rate joystick, stop dead | `obs_dock.html`, `obs-dock.css`, `obs-dock.js` | `test` — `test_pad_row_appears_only_on_overflow_and_pan_stops_dead_on_release` | axis-lock asserted here too |
| FR-015 — pan clamped to measured overflow; recenter rules | `media-fit.js` | `test` — `test_pan_clamps_to_overflow_and_recenters_on_fit_change` | |
| FR-016 — overflow recomputed on load/page/fit/resize | `obs-media.js`, `media-fit.js` | `test` — `test_overflow_recomputed_on_resize` | |
| FR-017 — no new panel/section; list untouched | diff scope | `inspection` — diff touches transport markup/JS/CSS only; entry-list rendering code unchanged | |
| FR-018 — main row navigation/contextual slot unchanged per kind | `obs_dock.html`, `obs-dock.js` | `test` — existing `test_obs_dock` suite green + `test_transport_contextual_slot_by_entry_kind` | |
| FR-019 — no-refresh propagation (poll re-resolve) | `obs-media.js` (island poll), dock freshness | `test` — `test_replaced_file_takes_over_on_held_source_without_refresh` | poll interval overridable in tests (D004) |
| SC-001 — prepared media revealed instantly at the cut | OBS Studio Mode | `manual` — quickstart OBS steps, recorded in `converge.md` | |
| SC-002 — misclick freeze + manual resume | E2E | `test` — FR-004's test through the dock | |
| SC-003 — restart on preview and on program entry | spike + E2E dispatch | `manual` — spike (FR-008); page logic also under `test_scene_entry_restarts_held_video_from_beginning` | counted manual |
| SC-004 — no unguarded navigation away from playing video | E2E | `test` — FR-010's test | |
| SC-005 — fit-width overflow, joystick rate/stop, row morph-out | E2E | `test` — FR-014/FR-015 tests | |
| SC-006 — mid-service upload reaches dock + source, no refresh | E2E fake-R2 | `test` — FR-019 + FR-006 tests | |

**Verification split**: 21 test · 1 inspection · 3 manual

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| — | — | — |

## Project Structure

### Documentation

```
specs/276-obs-media-source/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md  analysis.md
  contracts/  checklists/  preview/
```

### Source

```
multimedia/urls.py                              (+ /obs/source/media route)
multimedia/web/reading/views.py                 (+ obs_media view)
multimedia/web/templates/reading/obs_media.html (new, sibling of obs_overlay.html)
multimedia/web/templates/reading/obs_dock.html  (transport rows + keysheet line)
static/web/obs-media.js                         (new: source page logic)
static/web/media-fit.js                         (new: fit/pan pure math, D007)
static/web/obs-dock.js                          (media transport, guard, reconcile)
static/styles/design/obs-media.css              (new: source stage)
static/styles/design/obs-dock.css               (pad row, prompt, icon buttons)
static/web/display.js                           (read for the choke point; edited only if D005 lands there)
multimedia/web/test_obs_media.py                (new: route/template/keysheet units)
tests/e2e/test_obs_media_source.py              (new)
tests/e2e/test_obs_dock.py                      (guard + transport additions)
```

### Structure Decision

The media source mirrors the caption overlay's proven shape (spec 119) as a
sibling page rather than a mode of it (D008), because the owner requires the
two sources independent — different scenes, different responsibilities,
different failure modes. All new behaviour lands in the dock's existing
transport rows and two small JS modules; the server gains one route and no
payload, model or endpoint changes, which keeps the room projector's surface
byte-identical.
