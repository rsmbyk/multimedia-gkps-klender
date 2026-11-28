# Tasks: live display transitions

**Spec**: `specs/259-live-display-transitions/spec.md` · **Plan**: `plan.md`

## Phase 1 — Payload identity

- [X] T001 `multimedia/web/tests.py` — failing payload identity tests
- [X] T002 `multimedia/web/reading/views.py` — emit stable keys, versions and comparison fields

## Phase 2 — Detection and refresh

- [X] T003 `tests/e2e/test_live_display_transitions.py` — failing projector detection tests
- [X] T004 `static/web/projector.js`, `multimedia/web/templates/reading/projector.html` — poll, guard, in-place refresh, detour guard

## Phase 3 — Keep / reset / fallback on the projector

- [X] T005 `tests/e2e/test_live_display_transitions.py` — failing projector place tests
- [X] T006 `static/web/projector.js`, `static/web/display-transitions.js` — keep/reset/fallback decision table

## Phase 4 — Dock mirror

- [X] T007 `tests/e2e/test_live_display_transitions.py` — failing dock mirror tests
- [X] T008 `static/web/display-transitions.js` — shared pure decision helper
- [X] T009 `static/web/obs-dock.js`, `multimedia/web/templates/reading/obs_dock.html` — mirror the decision on the dock

## Phase 5 — Fold

- [X] T010 `docs/spec/projector.md`, `docs/spec/dock.md` — fold R17/R21
- [X] T011 `VERSION`, `CHANGELOG.md`, `backlog/board.md`, both cards — release record and close
