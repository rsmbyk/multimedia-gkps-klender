# Convergence: Show service media in the OBS media scenes

## Pass 1 — 2026-12-12

Checked every traceability row by its declared method against the slice tree
(branch `feat/276-obs-media-source`, no commits yet).

**Evidence runs** (this worktree, `DJANGO_DEVELOPMENT_MODE=True`):

- `multimedia.web.test_obs_media` — 4 tests OK (FR-001 route/template,
  FR-017 markup presence legs, keysheet line).
- `tests.e2e.test_obs_media_source` — 16 tests OK (FR-002…007, FR-009…016,
  FR-018, FR-019 legs; SC-002/SC-004/SC-005/SC-006).
- `tests.e2e.test_obs_dock…test_playing_video_prompts_before_any_navigation_method`
  — OK (FR-010: arrow, entry row, back-to-picker; Stay keeps state,
  Pause & switch writes intent `pause` and moves).
- Neighbours: `multimedia.web.test_obs_dock` + `tests.e2e.test_obs_dock` +
  `multimedia.web.test_media` — 74-test batch with `test_obs_media*`:
  failures are exactly the recorded baselines (scrollbar blink, wide-dock
  column, rest-payload keys, video heading — the last two verified failing
  identically on untouched `develop`; the chevron baseline error did not
  recur). `tests.e2e.test_projector` + `test_media_library` (141 tests):
  media-library failures are its three recorded baselines; projector
  failures are baseline shapes (spot-verified on `develop`) plus timeout
  flakes under full-matrix load (spot-verified passing isolated). No failure
  is attributable to this slice: it touches no projector, loader or
  display-state code, and its one server change is additive (`pk` in the
  entries island, read by nobody existing).

**Inspection** (FR-017): `git diff --stat` — transport-scoped changes only
(`obs_dock.html` transport rows/pad row/prompt/keysheet line,
`obs-dock.css` additions, `obs-dock.js` media section + two one-line hooks
in `updateChip`, the contextual `T` branch, and the `applyFreshData`
guard-bypass). Entry-list rendering code is byte-unchanged; no new panel.

**Findings**

| # | Type | Finding |
| --- | --- | --- |
| G1 | `partial` (verification) | FR-008 / SC-001 / SC-003 manual legs are outstanding: scene-entry restart behaviour is implemented and browser-verified by event dispatch (`test_scene_entry_restarts_held_video_from_beginning`), but the installed-OBS legs (event delivery/order, unmuted autoplay, HTTPS→loopback fetch) can only run on the projector computer. Tracked as ITEM-302; FR-008's fallback is pre-decided in the spec if a leg fails. Behaviour folds; site verification does not block it. |

No `missing`, `contradicts` or `unrequested` rows. Outcome: **Converged
with one accepted verification gap (G1)**, folded accordingly — see
`fold.md`.
