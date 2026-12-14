# Analysis: one placeholder per destination (spec 295)

**Date**: 2026-12-14 · **Run**: 1
**Artifacts read** (SHA-1 of working-tree files at analysis time):

- `spec.md` `7cefdaa8d3d59a8e0845d2e87c48a90fe1b0fdab`
- `plan.md` `7be8f2bd30c43e96ecd2ffa22c2ddc7b89fb4e79`
- `tasks.md` `f62f26c2fbc2f68a34fc77b43c884527205625ba`
- `checklists/requirements.md` `3ba5b4c908320771ee05f9589d10f5d8af0a889a`
- `research.md` `2c3e6208a87b363724f9bfe9c43eef88754f59e1`

**Metrics**: coverage 20/20 traced rows (12 FR · 8 SC); verification split
10 test · 1 inspection · 1 manual (per `plan.md`); CRITICAL 0; HIGH 0;
MEDIUM 1; LOW 3.

## Findings

| # | Severity | Finding | Disposition |
| --- | --- | --- | --- |
| A1 | MEDIUM | The spec says “in-place refresh”, but the reading shell’s visible refresh trigger is the freshness badge, which appears only when a server version change invalidates the page. The planned tests call `window.gkpsNavigate(location.href, {kind:'refresh'})` directly — the same entry the badge uses — so they exercise the placeholder but not a user-visible control. If the owner expects a manual refresh button/control, that is a UI surface addition beyond this slice. | Escalated to Gate 2: accepted as “badge/direct entry” for this slice, or the owner adds a refresh control to the next slice. The resolver itself is method-agnostic and would serve either. |
| A2 | LOW | `bump: patch` is arguable as `minor` (VER-10: a new capability is minor). The change adds no new surface; it fixes which placeholder an existing navigation shows. Precedent spec 293 declared `patch` for the same class. | Shown at Gate 2 with the plan; owner may flip it there. |
| A3 | LOW | A Bible search result’s chapter seed must be parsed from the row title/URL (`1 Raja-raja 10:1`, `?v=1&to=1`). If the parsing is ambiguous, the fallback is the row title as the placeholder name and the verse as the eyebrow, still with chapter anatomy. | Accepted; the test uses a clean reference and asserts the parsed book/number, and the fallback is covered by a probe if time allows. |
| A4 | LOW | The Media Library template’s three `data-skeleton` rows must be removed before `render()` computes `firstPaint`; otherwise the reconciler’s `data-sha`/bucket cleanup leaves them beside real rows. | Accepted as a build-order constraint in T008; `test_media_direct_matches_the_rail_skeleton` asserts zero skeletons after settlement. |
| A5 | LOW | `test_media_library_direct_load_shows_a_loading_state` asserts the old empty-spinner behaviour, which the spec intentionally replaces with three skeleton rows. Per TDD-07 the test is updated, not deleted: the old behaviour is gone by design, and the new assertions cover the count/settlement. | Accepted; T009 updates it and runs it green. |

No CRITICAL and no HIGH findings, so Gate 2 may open. 100% of FR/SC rows
trace to a component and a verification method; every `test` row has its
test-first task (T003/T004, T005/T006, T007/T008/T009, T010/T011 pattern);
terminology matches `docs/GLOSSARY.md` (Songbook, Song, Service order/item)
and the folded R61/R62 wording. The plan’s structure decision keeps the
resolver in `reading.js` and the skeleton in the existing Media Library
reconciler, so no new module or render path is introduced.

## Applied mechanically

- None yet; analysis is run 1 before implementation.

## Escalated

- A1 (refresh trigger visibility) — presented at Gate 2 with its cost; the
  owner’s tick decides whether the badge/direct entry is enough or a manual
  control is a separate slice.

## History

- 2026-12-14 — Run 1: 0 CRITICAL, 20/20 coverage, findings A1–A5, one escalation.

## Converge (2026-12-14 · run 2)

**Artifacts at run 2** (SHA-1 of working-tree files): `spec.md`
`3bf96d5af5fa85459b9a54e3b1d100bc02c4014e`, `plan.md`
`add002fb4c38f20a7d5707f7f72bfcc07cd8a729`, `tasks.md`
`d29ec434657889e77f78ece2549deeb625fac13f`,
`checklists/requirements.md` `3ba5b4c908320771ee05f9589d10f5d8af0a889a`,
`research.md` `2c3e6208a87b363724f9bfe9c43eef88754f59e1`.

**Verification matrix**: 9 new tests in `tests/e2e/test_pending_consistency.py` OK; the
updated `test_media_library_direct_load_shows_a_loading_state` OK; `test_navigation_pending`
full 24 OK; `test_inplace_updates` 7 OK; `preview/probe.py` 15/15. FR-001–FR-012 each have
a test; FR-005 includes the passage-result test added at T014. The spec pack is grepped: no
R75 outside the correction note; R86 is present in `spec.md`/`plan.md`, and `docs/spec/reading.md`
carries R86 plus the R61/R62 modifications.

**Findings**

| # | Severity | Finding | Disposition |
| --- | --- | --- | --- |
| C1 | LOW | The bible passage test needs a verse-text query (`Verse 1`); the book name `Kejadian` returns no passage in the fixture. | Test fixture choice; no product change. The test is deterministic and green. |
| C2 | LOW | The failure test must distinguish the aborted in-page fetch (abort) from the fallback navigation (continue); the final test asserts the full-page load and the real chapter. The pending-before-unload moment is covered by the slow-fetch/supersede tests, and `fail` was not changed. | Accepted; regression guard for the fallback path. |
| C3 | LOW | The media direct/rail comparison strips only the template’s `data-skeleton` attribute; the placeholder row and the template row otherwise match. | Accepted; the test passes and asserts the full row markup. |
| C4 | INFO | The preview’s Now matrix is the old generic state by design (Before/Now illustration), not the live code. | Not a defect; the live tests are the evidence. |
| C5 | INFO | The reduced-motion sweep computes as `1e-05s`; the test asserts <1ms. The global reduced-motion rule covers it. | Accepted; no CSS change needed. |
| C6 | MEDIUM | The pack used R75, which `docs/spec/reading.md` already assigns to the appearance control. Corrected to R86 in `spec.md`/`plan.md`; `docs/spec/reading.md` gains R86 and the R61/R62 modifications. T016/T017. | Corrected; the spec is consistent and the code/tests re-run. No code change. |
| C7 | LOW | The card was created as ITEM-316, but spec 294 (custom error pages, PR #747) already held ITEM-316 on develop. Renumbered to ITEM-317 (next free on develop/all refs) before push; the card, spec pack and board row updated; the board row moves with the PR. T018/T019. | Corrected before push; no code change. |

No CRITICAL/HIGH findings; one MEDIUM (C6) and one LOW (C7), both corrected; A1/A2 closed
by the Gate 2 acceptance; A3 closed by T014; A4/A5 closed by T008/T009. **Applied
mechanically**: the R75→R86 correction, the `reading.md` R86/R61/R62 additions and the
ITEM-316→317 renumber; no code change.

- 2026-12-14 — Run 2: 9/9 new tests, updated media test, 24 sibling navigation tests and 7
  inplace tests green; preview 15/15; C1–C5 LOW/INFO, C6 MEDIUM (R86) and C7 LOW (ITEM-317)
  corrected; no code change.