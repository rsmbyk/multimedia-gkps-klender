---
id: ITEM-331
status: done
title: 'Fix the red test suite: unit-lane shape and E2E known-reds'
type: fix
priority: P1
effort: L
created: 2026-12-18
updated: 2026-12-21
spec: 307-red-suite-cleanup
branch: fix/307-red-suite-cleanup
pr: 976
issue: 975
closed_at: 2026-12-21
closed_reason: merged into develop via #976
bump: none
release_version: 1.52.0
---

# ITEM-331: Fix the red test suite: unit-lane shape and E2E known-reds

## Summary

The full suite is red on `develop` (`32f82b8b`): the unit lane passes 934/934 on its intended
Postgres shape but errors once on local SQLite (the song-search endpoint uses Postgres
full-text search unconditionally), and the E2E lane has 195 unique failing tests across 56 of
124 modules. Spec 306 deferred exactly this cleanup ("item 5 … the next slice"). This slice
attributes every red module to a family — test harness, stale expectation after a deliberate
spec change, or product regression — fixes each at its root, and verifies with the unit lane
on Postgres plus a full per-module E2E sweep. No test is deleted, skipped or weakened without
a recorded reason.

## Notes

- **2026-12-19/20 — resumable state:** spec 307's `converge.md` is the living handoff log; read it
  first. Both unit lanes report 934 OK. Three full 124-module sweeps ran; the all-serial shape
  is authoritative and its final run had 3 red. Every root-caused red was fixed (verse IDs, Go To
  route holding, daynight theme pinning after midnight, Jakarta-vs-UTC fixture dates, stale picker
  options, FLIP render cursor, rAF frame starvation, route callbacks on context close, projector
  library readiness). The last three — `test_goto_shared_state`, `test_mobile_pickers` and
  `test_obs_media_source` — have green isolated runs but still flake under full-suite load.
  No assertion was deleted, skipped or quarantined. Fold is prepared but not committed: GIT-06
  requires a green suite, and GIT-07 requires the owner's word before any push. See Pass 19–23.

- Owner instruction 2026-12-18: "can you fix all red/failing tests, including e2e?" — treated
  as the change request and approval for this cleanup slice. Test-only changes plus fixes that
  restore already-spec'd behaviour; anything beyond that escalates.
- Baseline method: one full parallel run cannot complete here — an unpicklable traceback
  (`WeakSet.__init__.<locals>._remove`) aborts Django's parallel runner — so the inventory
  comes from a per-module sweep (`scripts/run_e2e.py <module> --workers 4`, serial fallback).
  `tblib==3.2.2` (requirements-dev) must be installed in the venv.
- Known-red cards this slice absorbs: ITEM-137, 139, 140, 141, 144, 153, 156, 174, 175, 184,
  185, 215, 220, 261, 262, 294 (several already fixed by later slices; each is re-attributed
  against today's run before any expectation moves).

## Acceptance sketch

- `manage.py test --exclude-tag=e2e` on Postgres: 934 tests OK. The same lane on local SQLite
  (`DJANGO_DEVELOPMENT_MODE=True`) also passes: the song-search endpoint answers there too.
- Every E2E module that is red today passes in the per-module sweep; the full
  `python scripts/run_e2e.py` run completes without the pickler abort hiding later failures
  (or the abort is recorded with the serial-fallback evidence per module).
- Each expectation that moves cites the spec/fold that deliberately changed the behaviour;
  each product change cites the requirement it restores. No assertion is loosened silently.

## Links

- Spec: [307-red-suite-cleanup](../../specs/307-red-suite-cleanup/spec.md)
- Related items: ITEM-330 (spec 306, deferred item 5 here), ITEM-174, ITEM-184, ITEM-217
