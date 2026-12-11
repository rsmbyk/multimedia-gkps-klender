# Implementation Plan: Dock item click keeps hidden words

**Spec**: `specs/275-dock-item-click-keeps-hidden/spec.md` — Accepted at gate 1, 2026-12-11.
**Branch**: `fix/275-dock-item-click-keeps-hidden` (cut from `develop` at `b889d203`).
**Bump**: `patch` — `VERSION` reads `1.40.1` at Plan, so the target is `1.40.2`. Re-check
`origin/develop:VERSION` immediately before the pre-merge stamp; a sibling slice may take the next
patch while this pack is open.
**Preview**: static at `specs/275-dock-item-click-keeps-hidden/preview/index.html`; its numbers
(layout, motion and responsive values unchanged; the eye's pressed face surviving the click) were
frozen in the spec's `## UI/UX` before gate 1.

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12, Django 4.0; ES5-style vanilla JS in `display.js`, `obs-dock.js`, `projector.js` |
| Primary dependencies | none added — existing display-state module and dock/projector pages |
| Change surface | optional `shown` argument on two display verbs + `on` on the `show` broadcast (`display.js`); two call sites in `obs-dock.js`; two receiver lines in `projector.js`; one new E2E module |
| Storage | no migration, model, route, API, `localStorage` key or stored-state field; the broadcast gains one optional field |
| Testing | five new targeted E2E tests in `tests/e2e/test_dock_item_click_keeps_hidden.py`; existing dock/display suites unchanged; full suite deferred to push |
| Target platform | OBS dock, projector and overlay in Chromium (OBS CEF); local Django dev server (`DJANGO_DEVELOPMENT_MODE=True`, sqlite) and Vercel `@vercel/python` |
| Performance goals | unchanged — one stored write and one broadcast per item click, as today |
| Constraints | item clicks only; idle starts shown; no new control, copy, setting or motion; no commit before Fold; no push without a separate word |
| Scale / scope | three JS files, ~15 changed lines, five new browser tests |

## Constitution Check (before Phase 0)

No `CONSTITUTION.md` at the repo root (SDD-01: optional, never auto-created) — nothing to check.
Complexity Tracking stays empty.

## Phase 0 — Research

See `research.md`: D001–D005, each with decision, rationale, alternatives and provenance.
**Unknowns remaining: 0.** Scope and the idle case were both closed at gate 1.

## Phase 1 — Design

- `data-model.md` — no new entity; the stored shape is unchanged, the item-click move's
  transitions are tabled, and the two verb signatures plus the broadcast field are the only
  deltas.
- `contracts/display-state.md` — the verb/broadcast delta and each receiver's rule.
- `quickstart.md` — static preview path plus the targeted E2E commands; both run from this
  worktree.
- `preview/README.md` — static shape and every state reachable by hand.

The design follows the accepted preview: the eye's face is painted from `on` alone, so keeping
`on` in the item-click write is the whole behaviour; no markup or CSS moves.

## Constitution Check (after Phase 1)

Unchanged: still no constitution; no Complexity Tracking entry added.

## Traceability

| Requirement / scenario | Component | Verified by |
| --- | --- | --- |
| FR-001 — screen-row click keeps the flag | `obs-dock.js` item-click branch; `display.js` verbs | `test` → `test_hidden_words_stay_hidden_on_screen_row_click`, `test_shown_words_stay_shown_on_screen_row_click` |
| FR-002 — Next band keeps the flag | `obs-dock.js` band branch | `test` → `test_hidden_words_stay_hidden_on_next_band_click` |
| FR-003 — idle starts shown; eye still toggles | `projectScreen` idle rule; `blankBtn` handler unchanged | `test` → `test_idle_item_click_still_shows_words`; eye act `inspection` — handler untouched in the diff |
| FR-004 — one write; broadcast carries `on`; receivers honour it | `display.js` verbs + channel handler; `projector.js` `show` branches | `test` → projector `data-showing` and second-tab stored `on` assertions in `test_hidden_words_stay_hidden_on_screen_row_click` |
| FR-005 — every other path keeps today's flag behaviour | all other `show`/`screen` callers | `inspection` — omitted argument keeps `true`; diff shows no other call site changed |
| US1/AC1 — shown stays shown | screen-row click | `test` → `test_shown_words_stay_shown_on_screen_row_click` |
| US1/AC2 — hidden stays hidden, screen moves | screen-row click | `test` → `test_hidden_words_stay_hidden_on_screen_row_click` |
| US1/AC3 — band moves pointer, stays hidden | Next band click | `test` → `test_hidden_words_stay_hidden_on_next_band_click` |
| US1/AC4 — hidden switch stays hidden | item click in browsed service | `test` → `test_hidden_words_stay_hidden_when_item_switches_service` |
| US2/AC1 — idle click shows | screen-row click from no state | `test` → `test_idle_item_click_still_shows_words` |
| US2/AC2 — eye hides/shows as today | `blankBtn` | `inspection` — unchanged handler; exercised as the setup act in every hidden test |
| SC-001 — hidden + projector assertions | dock + projector pages, one browser | `test` → the hidden screen-row test |
| SC-002 — shown and idle unchanged | dock page | `test` → shown and idle tests |
| SC-003 — existing suites pass untouched | `test_obs_dock`, `test_obs_dock_follow`, `test_dock_open_reset`, `test_dock_goto`, `test_display_session` | `test` → suites run unchanged at Implement |

**Verification split**: 12 test · 2 inspection · 0 manual.

## Plan Exit Gate (SDD-14)

- Requirement coverage — every FR and scenario above names a component and a verification method. ✓
- Entity coverage — `data-model.md` tables every object the slice writes; no new entity. ✓
- Interface coverage — `contracts/display-state.md` states the verb and broadcast deltas. ✓
- Decision provenance — `research.md` D001–D005, each from code read this slice. ✓
- Constitution conformance — no constitution installed; nothing to conform to. ✓
- Zero unknowns — research.md closes at 0; scope and idle were owner answers at gate 1. ✓
- Verification declared — the traceability table above; `quickstart.md` commands are recorded
  and become runnable when Tasks writes the module. ✓
