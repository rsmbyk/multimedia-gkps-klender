# Fold: Day/night theme mode

**Capability**: `docs/spec/reading.md`
**Folded at**: 2026-12-06

## Delta

| Type | Requirement | Change |
| --- | --- | --- |
| `added` | `R75` | Day/night mode: 4-mode cycle (`daynight → system → dark → light`), sun-resolved palette (NOAA altitude, −0.833°), position chain (cached geo fix → embedded IP coords → timezone baseline), pre-paint boot, 60 s / visibility / pageshow resync, weekly Monday 00:00 reset with separate week marker, guarded geolocation prompt, client-only rounded geo cache, server IP-coord context + private cache header, dock/projector isolation. Supersedes 062/063 default/cycle for the reading site. |

## Drift guard

- **Files changed in this capability**: `static/web/theme.js`, `multimedia/web/templates/reading/base.html`, `static/web/reading.js`, `static/styles/design/components.css`, `static/web/obs-dock.js`, `multimedia/web/reading/context_processors.py`, `multimedia/web/reading/middleware.py`, `multimedia/settings.py`, `tests/e2e/test_daynight_theme.py`, `tests/e2e/test_reading.py`, `multimedia/web/test_reading_position.py`, `docs/spec/reading.md`, `specs/267-daynight-theme/*`, `backlog/*ITEM-287*`, `backlog/board.md`.
- **Declared no behaviour change**: no — new Day/night mode, new default, new reset/position/prompt behaviour (as declared by spec 267 / R75).

## Not folded (accepted gaps)

- `test_control_geometry_and_focus_ring` (FR-016/SC-008), `test_reduced_motion_has_no_added_transition` (FR-016), `test_tooltip_inside_viewport_across_widths` (FR-019/SC-009) — measurement tests not authored; CSS rules present. Owner directed fold without full modules. Follow-up card recommended if measurement coverage is required.
- Full `tests.e2e.test_reading` and full `tests.e2e.test_obs_dock` modules not run (named anchors only), per owner instruction.

## Evidence

- `multimedia.web.test_reading_position` — 6 OK.
- `tests.e2e.test_daynight_theme` — 37 OK.
- Updated reading theme tests (6 named) — 6 OK.
- `tests.e2e.test_obs_dock.ObsDockE2ETests.test_an_open_header_tints_at_half_the_hover_face` — 1 OK.
- `manage.py check` clean; `makemigrations --check --dry-run` no changes.
