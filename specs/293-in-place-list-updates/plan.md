# Implementation Plan: In-place list updates after add/edit/delete

**Spec**: `specs/293-in-place-list-updates/spec.md`
**Branch**: `feat/293-in-place-list-updates`
**Bump**: `patch` — a behaviour fix on existing surfaces (no new surface, no
contract change); `VERSION` is `1.45.2` at Plan, unchanged in this slice's
commit and applied with the changelog line in the pre-merge delivery commit
(C-SDD-VER). Precedent: spec 283 (library blink) declared `patch` likewise.
**Preview**: `specs/293-in-place-list-updates/preview/index.html` (static
preview, gate 1 accepted 2026-12-14)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12, Django 4.0.1; vanilla JS (no build step) |
| Primary dependencies | None added. Existing: `static/web/reading.js` (shell navigation + reconciler), `entries.js`, `editors.js`, `media-library.js`; `static/styles/design/components.css` + `tokens.css` |
| Storage | None touched (no models, migrations, endpoints) |
| Testing | Playwright (Python) E2E via Django `StaticLiveServerTestCase`/`LiveServerTestCase`, `tests/e2e/`; targeted runs during the slice, full matrix deferred to push (repo convention) |
| Target platform | Desktop + narrow reading shell; Media Library page on the projector computer |
| Project type | Server-rendered Django app, in-place shell navigation |
| Performance goals | No extra fetch: the save's existing refresh is reused, only its pending state and post-reconcile presentation change. FLIP reads are one `getBoundingClientRect` per row per quiet refresh, same task as the reconcile |
| Constraints | R61/R62 destination pending state unchanged; R57 sort retention and R64 group retirement unchanged; spec 148 one-draw library rule unchanged; `viewUpdate` settlement semantics for entry delete unchanged (research D3) |
| Scale / scope | 3 JS files + 1 CSS file + 1 new E2E module; OBS dock/overlay and legacy management lists out of scope (spec Assumptions) |

## Constitution Check

No `CONSTITUTION.md` exists in this repo (SDD-01: optional, never
auto-created), so there is no principle table to check against.

Re-checked after Phase 1: pass — no constitution to violate; the binding
constraints are the folded requirements R57/R61/R62/R64/R73 and
media-library R10, each traced below.

## Phase 0 — Research

See `research.md`. **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — `none` (no entity or persistence change)
- `contracts/` — `none` (internal `quiet` argument only; see contracts/README.md)
- `quickstart.md` — targeted test commands + manual smoke

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 | `static/web/reading.js` (`navigate` quiet pending suppression; `editor:saved` handler), `static/web/editors.js` (on-stage delete passes `quiet`) | `test` → `tests/e2e/test_inplace_updates.py::test_edited_song_row_updates_in_place_without_a_placeholder_frame` | Frame sampler asserts zero `.pv-placeholder` and zero stage-bar samples |
| FR-002 | `static/web/reading.js` (reconcile identity diff) | `test` → `test_inplace_updates.py::test_unchanged_neighbour_row_keeps_its_dom_node_after_a_save` | Probe-marked neighbour compared by identity (`===`) before/after |
| FR-003 | `static/web/reading.js` (enter class + FLIP), `static/styles/design/components.css` (`.row-exit`) | `test` → `test_inplace_updates.py::test_added_entry_enters_and_deleted_entry_leaves_with_neighbours_sliding` | Enter class sampled on the new entry; neighbours' nodes preserved across delete |
| FR-004 | `static/web/reading.js` (edited diff → `row-flash` / `tatib__flash`) | `test` → `test_inplace_updates.py::test_edited_entry_flashes_on_the_stage` | Class present on the reconciled entry after save |
| FR-005 | `static/web/media-library.js` (`render()` reconciles by `data-sha`) | `test` → `test_inplace_updates.py::test_media_library_remove_exits_only_that_row_and_survivors_keep_their_nodes` | Survivor node identity + focus; spec 148 frame assertions in `test_media_library.py` must stay green |
| FR-006 | `static/web/reading.js` (existing sort/filter passes run after reconcile) | `test` → existing `tests/e2e/test_song_sort_retained.py` + `tests/e2e/test_empty_date_group.py` (R64) | No new row; the existing modules are the evidence |
| FR-007 | `static/web/reading.js`, `media-library.js` (reduced-motion checks), `components.css` (media query) | `test` → `test_inplace_updates.py::test_in_place_changes_are_instant_under_reduced_motion` | `emulate_media(reduced_motion='reduce')`: no enter/exit class survives, row gone immediately |
| FR-008 | `static/web/reading.js` (non-quiet kinds untouched) | `test` → existing `tests/e2e/test_navigation_pending.py` | Destination placeholder on rail/row navigation must still appear |
| SC-001 | frame sampler in the FR-001 test | `test` | Same row as FR-001 |
| SC-002 | probe identity in FR-002/FR-005 tests | `test` | Same rows as FR-002/FR-005 |
| SC-003 | flash/enter class assertions in FR-003/FR-004 tests | `test` | Same rows as FR-003/FR-004 |
| SC-004 | targeted module runs (quickstart.md) | `inspection` — run the five named modules; confirm green, and confirm no full-suite claim is made from them | Full matrix deferred to push per repo convention |

**Verification split**: 11 test · 1 inspection · 0 manual

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| (none) | — | — |

No constitution exists to violate, and no folded requirement is contradicted:
R61 gains a same-page-refresh exception (folded at Fold as a modification),
which is a spec change through the gate, not a silent violation.

## Project Structure

### Documentation

```
specs/293-in-place-list-updates/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  contracts/  checklists/  preview/  analysis.md  converge.md  fold.md
```

### Source

```
static/web/reading.js        quiet navigate option; quiet-refresh row diff
                             (enter/flash/FLIP) around the existing reconcile
static/web/editors.js        applyDelete exit-then-remove; on-stage delete
                             navigation passes quiet
static/web/media-library.js  render() reconciles by data-sha
static/styles/design/components.css  .row-exit + reduced-motion suppression
tests/e2e/test_inplace_updates.py    new acceptance module
backlog/items/ITEM-314-in-place-list-updates.md  (Ready → In progress → Done)
docs/spec/reading.md          Fold: R61 modified, new R85
docs/spec/media-library.md    Fold: R10 modified
CHANGELOG.md                  Fold: one Unreleased line (delivery commit)
```

### Structure Decision

The motion diff lives beside the reconciler that already owns row identity
(`reading.js`), not in a new module and not in `freshness.js`: freshness
(spec 258) serves external polls with its own cruder reconcile and is
ITEM-273's surface to improve; sharing its post-hoc class vocabulary
(`freshness-row-enter`) without sharing its code path keeps both contracts
honest. The library gets its own reconciler because its rows are JS-built
divs with no server fragment to reconcile against.
