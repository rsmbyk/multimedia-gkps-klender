# Implementation Plan: Only changed rows flash after an in-place update

**Spec**: `specs/311-in-place-changed-row-flash/spec.md`
**Branch**: `fix/311-in-place-changed-row-flash`
**Bump**: `patch` — a behaviour fix on existing reading-shell rows (no new
surface, no contract change); `VERSION` is `1.52.0` at Plan, unchanged in this
slice's commit and applied with the changelog line in the pre-merge delivery
commit (C-SDD-VER). Precedent: spec 293 declared `patch` for the same class of
change.
**Preview**: `specs/311-in-place-changed-row-flash/preview/index.html` (static
preview, gate 1 accepted 2026-12-24; includes the added-row flash)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12, Django 4.0.1; vanilla JS (no build step) |
| Primary dependencies | None added. Existing: `static/web/reading.js` (quiet-refresh snapshot/diff), `static/styles/design/components.css` + `tokens.css`, existing list/keyboard scripts (`list-nav.js`, `stage-nav.js`, `focus.js`, `preview.js`, `entries.js`, `editors.js`) |
| Storage | None touched (no models, migrations, endpoints) |
| Testing | Playwright (Python) E2E via Django `StaticLiveServerTestCase`; new cases in `tests/e2e/test_inplace_updates.py`; targeted runs with `scripts/run_e2e.py`; no full-matrix claim |
| Target platform | Desktop and narrow reading shell; Media Library unchanged |
| Project type | Server-rendered Django app, in-place shell navigation |
| Performance goals | No extra fetch and no new layout reads: one row clone plus attribute/class clean-up per sidebar row and stage entry per quiet refresh, in the existing snapshot task |
| Constraints | R85/R61 semantics unchanged; existing spec 293 tests unchanged, including `freshness-row-enter` on added rows; Media Library has no flash cue; no template, server, API or storage change; card stays in Speccing until the owner promotes it to Ready (BRD-04) |
| Scale / scope | `static/web/reading.js` + `static/styles/design/components.css` + `tests/e2e/test_inplace_updates.py`; no new module or dependency |

## Constitution Check

| Principle | Status | Note |
| --- | --- | --- |
| 1. Each document has one job | pass | Plan and research carry design; behaviour folds into `docs/spec/reading.md` at Fold |
| 2. The owner approves; the agent never grants itself an approval | pass | Gate 1 accepted 2026-12-24; card promotion to Ready and checklist ticks stay with the owner; no checklist is ticked by this plan |
| 3. Evidence beats assertion | pass | Every FR, SC and story scenario has a declared verification method; new tests fail red first under TDD |
| 4. The record keeps what it retracts | pass | Superseded preview/spec drafts remain in the working record; existing tests are not rewritten |
| 5. Reversible by default | pass | No branch or worktree deletion, no push, no history rewrite; no commit before Fold |
| 6. No names, no secrets | pass | Artifacts and tests carry roles only; no credentials |
| 7. The smallest honest thing | pass | One normaliser and two CSS selectors; no new module, dependency or server change |

Re-checked after Phase 1: pass — no principle violated; no Complexity Tracking
entries.

## Phase 0 — Research

See `research.md`. **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — `none` (no entity or persistence change; transient browser
  signature described)
- `contracts/` — `none` (internal reconciler and CSS only; see
  `contracts/README.md`)
- `quickstart.md` — targeted test commands and manual preview smoke

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 | `static/web/reading.js` (`quietRecords`, `diffQuietGroup`) | `test` → `tests/e2e/test_inplace_updates.py::test_edited_song_row_flashes_only_that_row` | Exact `row-flash` set across all song rows after save |
| FR-002 | `static/web/reading.js` (`quietRecords`, `diffQuietGroup`), `static/styles/design/components.css` | `test` → `test_inplace_updates.py::test_edited_entry_flashes_only_that_entry` | Exact `tatib__flash` set across all stage entries |
| FR-003 | `static/web/reading.js` (`quietRowSignature`) | `test` → `test_inplace_updates.py::test_edited_song_reorder_flashes_only_that_row`, `::test_client_only_row_state_never_flashes_unchanged_rows`, `::test_edited_entry_label_flashes_only_its_contents_row`, `::test_deleted_entry_leaves_without_flashing_unchanged_rows` | Normalised signature ignores runtime attrs/classes, `data-o`, and contents `data-num`/`.songrow__c` |
| FR-003 | same | `inspection` — read `research.md` D002 and the signature helper; confirm each runtime writer observed in the code is listed | Adds coverage beyond the browser cases |
| FR-004 | `static/web/reading.js` (`diffQuietGroup`), `static/styles/design/components.css` (combined enter+flash rules) | `test` → `test_inplace_updates.py::test_added_entry_and_contents_row_enter_then_flash`, `::test_deleted_entry_leaves_without_flashing_unchanged_rows`, `::test_added_entry_flashes_without_enter_under_reduced_motion` | Existing enter class stays; flash follows after 180ms; reduced motion keeps flash only |
| FR-005 | `static/web/reading.js` (`quietRecords`, `diffQuietGroup`) | `test` → `test_inplace_updates.py::test_second_song_save_flashes_only_the_newly_edited_row`, `::test_second_entry_save_flashes_only_the_newly_edited_entry` | Earlier cue classes are ignored and wiped by reconcile |
| FR-006 | `static/web/reading.js` (existing reconcile, focus, filter, sort), `static/styles/design/components.css` | `test` → `test_inplace_updates.py::test_unchanged_neighbour_row_keeps_its_dom_node_after_a_save`, `::test_deleted_sidebar_row_exits_and_neighbours_keep_their_nodes`, `::test_added_entry_enters_and_deleted_entry_leaves_with_neighbours_sliding`, `::test_in_place_changes_are_instant_under_reduced_motion`, `tests/e2e/test_editor.py::test_a_created_template_restores_focus_to_its_row` | Existing tests unchanged; sort/filter/panel modules run under SC-005 inspection |
| SC-001 | `static/web/reading.js` | `test` → `test_inplace_updates.py::test_edited_song_row_flashes_only_that_row` | Same row as FR-001 |
| SC-002 | `static/web/reading.js` | `test` → `test_inplace_updates.py::test_edited_entry_flashes_only_that_entry` | Same row as FR-002 |
| SC-003 | `static/web/reading.js`, `static/styles/design/components.css` | `test` → `test_inplace_updates.py::test_added_entry_and_contents_row_enter_then_flash`, `::test_deleted_entry_leaves_without_flashing_unchanged_rows`, `::test_added_entry_flashes_without_enter_under_reduced_motion` | New entry and contents row enter then flash; unchanged and renumbered rows carry no flash |
| SC-004 | `static/web/reading.js` | `test` → `test_inplace_updates.py::test_second_song_save_flashes_only_the_newly_edited_row`, `::test_client_only_row_state_never_flashes_unchanged_rows`, `::test_second_entry_save_flashes_only_the_newly_edited_entry` | Second-save and client-state cases |
| SC-005 | `tests/e2e/` existing modules | `inspection` — run the existing `test_inplace_updates` module plus the regression modules named in `quickstart.md`; confirm green and claim only those targeted runs | No full-suite result claimed |
| US1/AC1 | `static/web/reading.js` | `test` → `test_inplace_updates.py::test_edited_song_row_flashes_only_that_row` | Edited song flashes; other rows unflashed and node-identical |
| US1/AC2 | `static/web/reading.js` | `test` → `test_inplace_updates.py::test_second_song_save_flashes_only_the_newly_edited_row` | Earlier flashed row not flashed again |
| US1/AC3 | `static/web/reading.js` | `test` → `test_inplace_updates.py::test_edited_song_reorder_flashes_only_that_row` | Order index shift: neighbours slide, no flash |
| US1/AC4 | `static/web/reading.js` | `test` → `test_inplace_updates.py::test_client_only_row_state_never_flashes_unchanged_rows` | `tabindex`, `data-nav-group`, `focus-restore-quiet` on unchanged rows |
| US2/AC1 | `static/web/reading.js` | `test` → `test_inplace_updates.py::test_edited_entry_flashes_only_that_entry` | Edited stage entry only; neighbours keep nodes |
| US2/AC2 | `static/web/reading.js` | `test` → `test_inplace_updates.py::test_edited_entry_label_flashes_only_its_contents_row` | Changed contents label flashes; other contents rows do not |
| US2/AC3 | `static/web/reading.js`, `static/styles/design/components.css` | `test` → `test_inplace_updates.py::test_added_entry_and_contents_row_enter_then_flash`, `::test_deleted_entry_leaves_without_flashing_unchanged_rows` | Add: new entry and contents row enter then flash; delete: unchanged rows calm; renumber-only rows calm |
| US2/AC4 | `static/web/reading.js` | `test` → `test_inplace_updates.py::test_second_entry_save_flashes_only_the_newly_edited_entry` | Stale cue and focus/keyboard classes on unchanged entries |

**Verification split**: 18 test · 1 inspection · 0 manual

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| (none) | — | — |

No constitution violation and no folded requirement is contradicted: R85 gains
a refinement of which rows receive the flash cue and that added rows also
flash, folded at Fold as a modification through the gate.

## Project Structure

### Documentation

```
specs/311-in-place-changed-row-flash/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  analysis.md  contracts/  checklists/  preview/
```

### Source

```
static/web/reading.js                quietRowSignature + quietRecords/diffQuietGroup
                                     use normalised signatures; added rows get
                                     enter (when motion allowed) + surface flash
static/styles/design/components.css  combined enter+flash animation rules for
                                     sidebar rows and stage entries
tests/e2e/test_inplace_updates.py    ten new acceptance cases
backlog/items/ITEM-338-in-place-changed-row-flash.md  card updates (owner moves Ready)
backlog/board.md                     board row updates
docs/spec/reading.md                 Fold: R85 modified
CHANGELOG.md                         delivery commit: one Unreleased line
```

### Structure Decision

The change stays beside the quiet-refresh helpers that already own row
identity and snapshot timing (`reading.js:315-392`), and the motion rules stay
beside the shipped flash rules in `components.css`, reusing the existing
`freshness-row-in`, `tatibRowFlash` and `tatibFlash` keyframes. No new module,
template or server change is needed; tests extend the module that already
owns spec 293's in-place harness.
