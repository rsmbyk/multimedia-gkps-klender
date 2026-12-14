# Implementation Plan: one placeholder per destination

**Spec**: `specs/295-consistent-placeholders/spec.md`
**Branch**: `feat/295-consistent-placeholders`
**Bump**: `patch` — a behaviour fix on existing surfaces (no new surface, no
contract change); `VERSION` is `1.45.6` at Plan, unchanged in this slice's
commits and applied with the changelog line in the pre-merge delivery commit
(C-SDD-VER). Precedent: spec 293 declared `patch` for the same class of change.
Re-check `VERSION` and the next free patch before delivery — sibling slices
take the next patch number.
**Preview**: `specs/295-consistent-placeholders/preview/index.html` (static
preview, gate 1 accepted 2026-12-14)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12, Django 4.0.1; vanilla JS (no build step) |
| Primary dependencies | None added. Existing: `static/web/reading.js` (shell navigation, `seedFrom`, `placeholderFor`), `static/web/media-library.js` (list render), `multimedia/web/templates/reading/media_library.html`; `static/styles/design/components.css` (pending/media CSS) |
| Storage | None touched (no models, migrations, endpoints) |
| Testing | Playwright (Python) E2E via Django `StaticLiveServerTestCase`, `tests/e2e/`; targeted runs during the slice, full matrix deferred to push (repo convention) |
| Target platform | Desktop + narrow reading shell; Media Library page on the projector computer |
| Project type | Server-rendered Django app, in-place shell navigation |
| Performance goals | No extra fetch: the refresh reuses the existing `navigate()` fetch; the media template adds three static skeleton rows and `render()` removes them before its existing reconcile. No new request |
| Constraints | R61/R62 destination pending state unchanged; spec 293 quiet saves stay quiet; R60/R65 reorder/template rules untouched; media reconciler's `data-sha`/bucket cleanup unchanged (skeletons get a `data-skeleton` exception); list bars unchanged |
| Scale / scope | `reading.js` resolver + result binding, `media-library.html`/`media-library.js` direct-load skeleton, one new E2E module plus one updated media test; F5 and save-triggered refresh out of scope |

## Constitution Check

No `CONSTITUTION.md` exists in this repo (SDD-01: optional, never
auto-created), so there is no principle table to check against.

Re-checked after Phase 1: pass — no constitution to violate; the binding
constraints are the folded requirements R61/R62 (modified by Fold) and the
spec 293 quiet rule, each traced below.

## Phase 0 — Research

See `research.md`. **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — `none` (no entity or persistence change; transient skeleton rows)
- `contracts/` — `none` (internal resolution inside `navigate()`; see `contracts/README.md`)
- `quickstart.md` — targeted test commands + manual smoke

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 | `static/web/reading.js` (`navigate` resolution, `seedFrom`, `placeholderFor`) | `test` → `tests/e2e/test_pending_consistency.py::test_same_destination_same_placeholder_across_methods` | One resolver per destination; method must not change anatomy/seed |
| FR-002 | `reading.js` (`seedFrom` chapter/song/service, `placeholderFor` bodies) | `test` → `test_chapter_refresh_seeds_the_open_chapter`, `test_song_search_result_uses_the_song_placeholder`, `test_service_search_result_uses_the_service_placeholder` | Anatomy + seed per destination |
| FR-003 | `reading.js` (`navigate` refresh resolution from `#read`/URL) | `test` → `test_chapter_refresh_seeds_the_open_chapter`, `test_search_refresh_uses_the_results_placeholder` | Refresh uses the open page, not a generic bible |
| FR-004 | `reading.js` (`seedFrom` results/media, `placeholderFor` results/media) | `test` → `test_search_refresh_uses_the_results_placeholder`, `test_media_direct_matches_the_rail_skeleton` | Search keeps query; media keeps file rows |
| FR-005 | `reading.js` (`.result-row` binding, `seedFrom` result branch) | `test` → `test_song_search_result_uses_the_song_placeholder`, `test_service_search_result_uses_the_service_placeholder`, `test_bible_search_result_uses_the_chapter_placeholder` | Row kind maps to song/service/chapter; seed from title/meta/URL |
| FR-006 | `reading.js` (`sectionsFor`/`writesStage` unchanged) + existing `tests/e2e/test_navigation_pending.py::test_a_list_only_fetch_leaves_the_stage_untouched` | `test` (existing, reused) | List-only leaves stage; stage fetch shows placeholder; both clear together |
| FR-007 | `reading.js` quiet option (unchanged) + `tests/e2e/test_inplace_updates.py::test_edited_song_row_updates_in_place_without_a_placeholder_frame` | `test` (existing, reused) | Save-triggered refresh stays quiet |
| FR-008 | `media_library.html` (3 `data-skeleton` rows), `media-library.js` (`render()` removes skeletons before reconcile; init count) | `test` → `test_media_direct_matches_the_rail_skeleton`; updated `test_media_library_direct_load_shows_a_loading_state` | Direct open shows 3 file rows + count; rail matches |
| FR-009 | `reading.js` (`finish`/`cancel`/`fail`, supersede) | `test` → `test_pending_clears_on_settlement_and_supersede`, `test_failure_falls_back_with_pending_until_unload` | No residue; full-page fallback keeps pending until unload |
| FR-010 | `reading.js` (`announce`, reduced-motion CSS/JS) | `test` → `test_pending_is_instant_under_reduced_motion`; `inspection` — live region one announcement per open/settle | Reduced motion keeps pending, stops sweep |
| FR-011 | Diff review of `reading.js`, `media-library.js`, `media_library.html`, tests | `inspection` — `git diff`/`git status` read: no endpoint/model/migration/navigation/save change | The slice is client presentation + one static skeleton |
| FR-012 | `reading.js` resolver | `test` → `test_same_destination_same_placeholder_across_methods` (1440×900 and ≤720px runs) | Same classes/seed/offsets across methods |
| SC-001 | `test_chapter_refresh_seeds_the_open_chapter`, `test_same_destination_same_placeholder_across_methods` | `test` | 0px offset difference, same seed |
| SC-002 | `test_song_search_result_uses_the_song_placeholder`, `test_service_search_result_uses_the_service_placeholder` | `test` | Song/service anatomy, not bible |
| SC-003 | `test_search_refresh_uses_the_results_placeholder`, `test_media_direct_matches_the_rail_skeleton` | `test` | Results query; media rows |
| SC-004 | `test_media_direct_matches_the_rail_skeleton`, updated media direct test | `test` | Same 3-row anatomy, count |
| SC-005 | `test_edited_song_row_updates_in_place_without_a_placeholder_frame` (existing) | `test` | Save stays quiet |
| SC-006 | `test_pending_clears_on_settlement_and_supersede`, `test_failure_falls_back_with_pending_until_unload` | `test` | No residue |
| SC-007 | `test_same_destination_same_placeholder_across_methods` | `test` | 1440×900 and ≤720px |
| SC-008 | `test_pending_is_instant_under_reduced_motion` | `test` | Pending kept, sweep off |

**Verification split**: 10 test · 1 inspection · 1 manual

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| (none) | — | — |

No constitution exists to violate, and no folded requirement is contradicted:
R61/R62 are modified through the spec gate, and spec 293's quiet rule is
preserved.

## Project Structure

### Documentation

```
specs/295-consistent-placeholders/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  contracts/  checklists/  preview/  analysis.md  converge.md  fold.md
```

### Source

```
static/web/reading.js              resolve kind/seed in navigate(); result-row binding;
                                   refresh seed from #read/URL
static/web/media-library.js        render() drops [data-skeleton] rows before reconcile
multimedia/web/templates/reading/media_library.html
                                  three static skeleton rows with data-skeleton
tests/e2e/test_pending_consistency.py
                                  new gap tests (refresh seeds, search-result kinds,
                                  media direct/rail, supersede/failure, reduced motion,
                                  same-destination cross-method, list-only)
tests/e2e/test_navigation_pending.py
                                  updated media-direct loading test (three rows)
backlog/items/ITEM-317-consistent-placeholders.md  Ready → In progress → Done
docs/spec/reading.md               Fold: R86 new, R61/R62 modified
CHANGELOG.md / VERSION             Fold/delivery: one Unreleased line, 1.46.1
```

### Structure Decision

The resolver lives in `reading.js` beside the reconciler that already owns
navigation and placeholder anatomy (`seedFrom`/`placeholderFor`), not in a new
module and not in `freshness.js`: the freshness badge uses the same `navigate()`
entry and would otherwise bypass the fix. The Media Library skeleton is static
server markup with a `data-skeleton` exception in the existing reconciler, not a
second render path: the page must show the skeleton before the companion answers,
and the existing reconciler already owns row replacement.