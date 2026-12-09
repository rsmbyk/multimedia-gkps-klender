# Convergence: Day/night theme mode

**Spec**: `specs/267-daynight-theme/spec.md`
**Plan**: `specs/267-daynight-theme/plan.md`
**Passes**: 1 of 3

## Pass 1 — 2026-12-06

| Gap | Type | Requirement | Evidence |
| --- | --- | --- | --- |
| T044/T048 measurement tests not authored | partial | FR-016, FR-019, SC-008, SC-009 | CSS is present (`.rail__theme:focus-visible` ring, tooltip flip at `max-width: 720px`) but the named Playwright measurement tests (`test_control_geometry_and_focus_ring`, `test_tooltip_inside_viewport_across_widths`) were not written. Owner directed fold without full-module run; these two measurement tests remain unwritten. |
| T046 measurement test not authored | partial | FR-016 (reduced motion) | `@media (prefers-reduced-motion: reduce) { .rail__theme svg { transition: none; } }` is present, but `test_reduced_motion_has_no_added_transition` was not written. |

**Checked by `test` (ran):**

- `multimedia.web.test_reading_position` — 6 tests OK. Covers FR-022 (rounded coords, absence, range/malformed, cache header, no logging, dock carries no coords).
- `tests.e2e.test_daynight_theme` — 37 tests OK. Covers US1/AC1–AC7, US1/IT, US2/AC1–AC6, US3/AC1–AC5, US4/AC1–AC6, FR-001–FR-006, FR-009–FR-015, FR-017–FR-018, FR-020–FR-021, SC-001–SC-007 (daynight side), SC-010–SC-012, and edges: expired fix, travel/cached fix, offline (no resolver request), late fix after mode change, timezone unreadable, clock jump, week marker future, other-tab reset adopted, storage full, storage blocked after click, dock reads daynight.
- `tests.e2e.test_reading` (6 updated theme tests named in plan) — 6 OK: `test_dark_mode_toggles_and_persists`, `test_system_theme_follows_os_changes_when_selected`, `test_theme_button_cycles_modes_and_current_labels`, `test_system_mode_can_be_restored_after_manual_override`, `test_invalid_theme_storage_defaults_to_daynight`, `test_unavailable_theme_storage_defaults_to_daynight`.
- `tests.e2e.test_obs_dock.ObsDockE2ETests.test_an_open_header_tints_at_half_the_hover_face` — 1 OK (SC-007 anchor).
- `manage.py check` — clean. `manage.py makemigrations --check --dry-run` — no changes.

**Checked by inspection (not run as full modules, per owner instruction):** full `tests.e2e.test_reading` and full `tests.e2e.test_obs_dock` modules were not run; only the named anchors above. FR-016/FR-019/SC-008/SC-009 CSS rules inspected in `static/styles/design/components.css`.

**Outcome**: 2 partial gaps (3 unwritten measurement tests). Core behaviour is green on the declared tests that were authored and run. No `missing`, `contradicts`, or `unrequested` finding.

## Accepted gaps

- FR-016/SC-008/FR-019/SC-009 measurement tests (`test_control_geometry_and_focus_ring`, `test_reduced_motion_has_no_added_transition`, `test_tooltip_inside_viewport_across_widths`) not authored. CSS is present. Owner directed fold without full modules. Recommend a follow-up card if measurement coverage is required.

## Cap reached

Not reached — fold proceeds with accepted gaps recorded (owner word: "fold, no full modules").
