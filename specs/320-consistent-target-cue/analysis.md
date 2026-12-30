# Analysis: One consistent target highlight cue

**Date**: 2026-12-29 · **Run**: 1
**Artifacts read** (SHA-1 of working-tree files at analysis time):

- `spec.md` `fa71a04368970ff992badc4893ed325d210fec80`
- `plan.md` `3571cc1c1786477f022e81bc28b48dd3f134316f`
- `tasks.md` `3c9e4d98080a7c97f1195cfce457169ee5c65a33`
- `checklists/requirements.md` `007bf8034e0c92e9434c3cabf2700bf0a0a81afd`
- `research.md` `741d7d3167e2892435f65d0101685255e6e3fadb`
- `data-model.md` `15c522c0193b4eb382830a2b9b5a91d8c9654558`
- `quickstart.md` `e335dc62b2859db1698bdf9a43c5dcd6d1ddfa09`
- `contracts/README.md` `4da12fda8a9d774e341a762742b2744da8895bce`
- `docs/PROCESS.md` (SDD-16, SDD-17, SDD-18), `docs/spec/reading.md` (R85, R86)
- Source read for path and name checks: `static/web/reading.js`, `static/styles/design/components.css`, `multimedia/web/reading/views.py`, `multimedia/web/templates/reading/bible.html`, `tests/e2e/test_reading.py`, `tests/e2e/test_inplace_updates.py`, `multimedia/web/tests.py`

**Metrics**: coverage 38/38 requirements (40 traceability rows: FR-002 and
FR-009 each carry a second `inspection` row); verification split 37 test ·
3 inspection · 0 manual (per `plan.md`); CRITICAL 0; HIGH 0; MEDIUM 1; LOW 3.

## Findings

| ID | Severity | Kind | Artifact | Finding | Disposition |
| --- | --- | --- | --- | --- | --- |
| A1 | MEDIUM | requirement edge | `plan.md` D005, FR-010 | The target cue runs on the stage-swap branch. A same-page refresh of a URL that still carries `?v=&to=` or `?verses=` (freshness poll, unrelated save) re-renders and would replay the flash every time, so a target cue could repeat without a new pick. Today the same URL only re-paints a static tint, so this is new with a timed cue. Recommendation: run the cue only when the stage arrives with a new target identity, not on a same-URL reconcile, inside T007 and T013; cost to leave: a target URL can flash every poll. | **Fixed before Implement** (owner direction 2026-12-29): decision D008 adds the `targetArrivalKey()` / `isNewTargetArrival()` gate, cleared on `popstate`; T007 and T013 apply it, and T006 and T008 extend the named in-place cases with the reconcile assertion. No new test row, so the 40-row split stays 37 test · 3 inspection · 0 manual, and the Edge Case "same target URL loaded again plays again" still holds on a real arrival |
| A2 | LOW | requirement edge | `plan.md` D002, D006 | With JS off, a Bible verse target loses its only marker: `.v[data-search-target="true"]` keeps scroll margin only and the class that paints the tint is added by script. The chapter still opens and no requirement asks for a non-JS marker. | Accept — FR-001 forbids a persistent highlight, and reveal already needs script |
| A3 | LOW | requirement edge | `plan.md` D006, FR-006 | A target cue and a save cue can sit on one contents row at once (a pick during a save refresh). Both bind to `targetFlash`, so the row shows one visible cue, but the two classes end on separate timelines and one may outlive the other by up to the cue length. T009 confirms the target controller never strips a save class. | Accept — one animation, no combined or doubled flash; end state is already transparent |
| A4 | LOW | process / evidence | `quickstart.md` | `tests.e2e.test_reorder` is listed as a regression command but no traceability row names it; it is a guard for the moved contents list, not a requirement. | Accept — guard only; T019 records its result without claiming a requirement |

No CRITICAL and no HIGH finding, so gate 2 may open. Every one of the 40
traceability rows names a component and a verification method; coverage reads
`plan.md`'s table. All 40 declared `test` names appear in `tasks.md`, either as
a new failing-test task, a rewritten case or a named unchanged guard, so no
`test` row is orphaned; the three `inspection` rows map to T016–T018 and
produce no test task per C-SDD-TDD. Task ids are unique (T001–T021), every
task carries a path and none is ticked. Story order follows priority
(US1, US2, US5 are P1; US3, US4 are P2), with Setup before Foundational and
the shared keyframe and cue controller as the only blocking prerequisite.
Every FR and SC has an owner answer in `spec.md` Clarifications or research
provenance in `research.md` D001–D007. The bump stays `minor` under VER-10:
a new reading capability plus `reading/R85` modified.

## Applied mechanically

- `tasks.md` now names the 14 existing cases that the Plan lists as unchanged
  guards (T008, T019) after a script check showed them absent; no requirement
  or ordering changed.
- `tasks.md` maps each Plan `test` name to a task and was re-checked: 40 of 40
  names present, 21 tasks, 0 ticked.
- Traceability split re-counted from `plan.md`: 40 rows, 37 `test`, 3
  `inspection`, 0 `manual` — matches the Plan's declared split.
- `docs/spec/reading.md` R85 was read: it still pins the 2.6 s row cue and the
  1.3 s stage cue, which is exactly the text T020 modifies; no other
  requirement in the file carries the spec 075 contents-row rule, so the new
  reading requirement is the only place the retarget rule folds.

## Escalated

- A1 (flash replay on a same-URL refresh) — shown at gate 2 with its
  recommendation and cost; the owner chose the recommended fix on 2026-12-29.
  Closed by D008 and the T006/T007/T008/T013 edits; no further owner decision
  is open on it.

## History

- 2026-12-29 — Run 1: 0 CRITICAL, 100% coverage, findings A1–A4, four
  mechanical checks and fixes above
- 2026-12-29 — Run 1 revised: A1 closed before Implement — `research.md` D008
  added, T007/T013 gate the arrival cue, T006/T008 extend the in-place cases
  with the same-URL reconcile assertion; `tasks.md` and `research.md` SHA-1s
  refreshed above. Counts unchanged (40 rows, 21 tasks, 0 ticked).
