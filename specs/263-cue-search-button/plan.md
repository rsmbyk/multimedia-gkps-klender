# Implementation Plan: Go To search button in the projector corner cue

**Spec**: `specs/263-cue-search-button/spec.md` — Accepted at gate 1, 2026-11-30.
**Branch**: `feat/263-cue-search-button` (cut from `origin/develop` at `868832ce`).
**Bump**: `patch` — declared here; `VERSION` reads `1.37.21` at Plan, so the target is `1.37.22`.
Re-check `origin/develop` immediately before the pre-merge stamp; a sibling slice can take the next
patch while this pack is open.
**Preview**: live at `http://127.0.0.1:8787/projector?service=312`; base at 8788; numbers frozen in
the spec's `## UI/UX` before gate 1.

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12, Django 4.0.1; ES5-style vanilla JS |
| Primary dependencies | none added — existing SVG sprite, `projector.css`, `projector.js` |
| Change surface | `multimedia/web/templates/reading/projector_controls.html`, `static/styles/design/projector.css`, `static/web/projector.js` |
| Storage | no migration, model field, route, API or display-state key |
| Testing | new targeted `tests/e2e/test_cue_search_button.py`; frozen live probe; full suite deferred to push |
| Target platform | local Django dev server and Vercel `@vercel/python`; Chromium 1920×1080, DPR 1 |
| Performance goals | unchanged — one extra 24px button, no new fetch, no new timer |
| Constraints | reuse `openFind('g')`; overlay owns the second click; cue states and Go To panel stay byte-identical; no commit before Fold; no push without a separate word |
| Scale / scope | one button, one SVG symbol, one shared CSS block, two JS write sites and one blur |

## Constitution Check (before Phase 0)

No `CONSTITUTION.md` at the repo root — nothing to check. Complexity Tracking stays empty.

## Phase 0 — Research

See `research.md`: D001–D007, each with rationale, alternatives and provenance. **Unknowns remaining:
0.** The owner's gate-1 answer closed the only ambiguity; the intercepted second click was found and
resolved before acceptance (D002), so no later stage changes the accepted spec.

## Phase 1 — Design

- `data-model.md` — no new entity; the button, `aria-expanded` and the existing `find-open` class are
  the only objects this slice adds or writes.
- `contracts/README.md` — `none`, with the reason written down.
- `quickstart.md` — worktree server, probe and targeted-test commands; the test command is marked
  not-yet-runnable until Tasks creates the module.
- `preview/README.md` — live shape, route and every state reachable by hand.

The design follows the accepted live preview: the button calls the existing opener, shares the
service button's CSS declarations and mirrors state at the two shared functions.

## Constitution Check (after Phase 1)

Unchanged: still no constitution; no Complexity Tracking entry added.

## Traceability

| Requirement / scenario | Component | Verified by |
| --- | --- | --- |
| FR-001 — button, symbol, name, 24×24/19×19, aria | `projector_controls.html`, `projector.css` | `test` → `test_button_states_match_service_list`, `test_focus_visible_outline` |
| FR-002 — click calls `openFind('g')`, no extra fetch | `projector.js` handler | `test` → `test_click_opens_go_to_and_focuses_input` |
| FR-003 — `aria-expanded` follows every open/close path | `openFind`, `closeFind`, `closeLayers` | `test` → `test_go_to_key_and_escape_mirror_button` |
| FR-004 — overlay consumes the second click | `.projector-find-dismiss` z-index 7 | `test` → `test_overlay_click_over_button_closes_panel` |
| FR-005 — empty, hidden and playback-locked states | cue markup + `audioPlaying()` guard | `test` → `test_empty_stage_keeps_cue_find`, `test_audio_playback_ignores_cue_find`, `test_corner_hidden_hides_cue_find` |
| FR-006 — only the 26px shift | `.cue-service, .cue-find`, `.cue-find` margin | `test` → `test_cue_geometry_shifts_by_26px` |
| FR-007 — keyboard and Go To behaviour unchanged | `projector.js` keydown block, `projector-library.js` | `inspection` — keydown block and lookup path untouched; `tests.e2e.test_goto_shared_state.py` is unchanged and deferred to push |
| FR-008 — no server change | three changed source files only | `inspection` — `git diff --name-only` contains no model, route, migration or settings file |
| SC-001 — one click opens Go To | button handler | `test` → `test_click_opens_go_to_and_focuses_input` |
| SC-002 — separator/prefix/next shift 26px, keys fixed | cue CSS | `test` → `test_cue_geometry_shifts_by_26px` |
| SC-003 — rest/hover/active/open colours | shared CSS block | `test` → `test_button_states_match_service_list` |
| SC-004 — pointer and keyboard mirror | shared open/close functions | `test` → `test_go_to_key_and_escape_mirror_button`, `test_overlay_click_over_button_closes_panel` |
| SC-005 — empty and locked states | cue markup + guards | `test` → `test_empty_stage_keeps_cue_find`, `test_audio_playback_ignores_cue_find` |
| US1/AC1 — click opens, input focused | button handler | `test` → `test_click_opens_go_to_and_focuses_input` |
| US1/AC2 — states equal service button | CSS | `test` → `test_button_states_match_service_list` |
| US1/AC3 — chosen result follows existing Go To | `openFind('g')` path | `test` → `test_chosen_result_follows_existing_go_to_flow` |
| US1/AC4 — focus-visible outline | shared focus rule | `test` → `test_focus_visible_outline` |
| US2/AC1 — empty stage keeps button | cue markup | `test` → `test_empty_stage_keeps_cue_find` |
| US2/AC2 — overlay closes on second click | overlay z-index | `test` → `test_overlay_click_over_button_closes_panel` |
| US2/AC3 — recording playback ignores button | `audioPlaying()` guard | `test` → `test_audio_playback_ignores_cue_find` |
| US2/AC4 — fetch lock refuses input | `gotoBusy` guard | `inspection` — the guard sits in `closeFind`/layer handling; the live probe shows the panel's existing loading state, no new path |
| US2/AC5 — `G`/Escape mirror state | shared open/close | `test` → `test_go_to_key_and_escape_mirror_button` |
| US2/AC6 — `C` hides button with cue | `cue.hidden` toggle | `test` → `test_corner_hidden_hides_cue_find` |
| Edge — keys or service list owns pointer | layer guards in handler | `test` → `test_other_layers_block_cue_find` |
| Edge — index still loading | existing `waitForIndex()` | `inspection` — probe reads "Loading search…" and the existing spinner at `right: 74px; bottom: 25px` |
| Edge — narrow window | `.cue` overflow rules | `test` → `test_narrow_window_keeps_button_box` |

**Verification split**: 22 test · 4 inspection · 0 manual. The full browser suite is deferred to the
push step; in-between evidence is the frozen probe plus the targeted module named above.

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| — | — | — |

## Plan exit checks

| Check | Result |
| --- | --- |
| Requirement coverage | pass — every FR-001…FR-008 and SC-001…SC-005 appears above |
| Entity coverage | pass — `data-model.md` names every DOM/state object the slice adds or writes |
| Interface coverage | pass — `contracts/README.md` declares `none` with a reason |
| Decision provenance | pass — D001–D007 each carry a rationale, alternatives and provenance |
| Constitution conformance | pass — no constitution exists at the repo root |
| Zero unknowns | pass — `research.md` ends with no open item |
| Verification declared + quickstart runnable | pass — 22/4/0 split declared; server and probe commands run, test command explicitly not-yet-runnable until Tasks |

## Project Structure

### Documentation

```
specs/263-cue-search-button/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  contracts/README.md  checklists/requirements.md  preview/
    README.md  db_url.py  probe.py  shots/
```

### Source

```
multimedia/web/templates/reading/projector_controls.html   search symbol + button
static/styles/design/projector.css                         shared .cue-service/.cue-find block
static/web/projector.js                                    handler + aria mirroring + blur
tests/e2e/test_cue_search_button.py                         new targeted module
```

### Structure Decision

The button belongs in the cue's own template beside the service-list control; its styles belong in
the existing `.cue-service` block, not a new component file, and its wiring belongs with the other
quiet-HUD handlers in `projector.js`. The probe, helper and screenshots stay in the slice's
`preview/` folder; `shots/` is already ignored by the repo's `.gitignore`.
