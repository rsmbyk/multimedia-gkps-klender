# Implementation Plan: Confirmation buttons stay enabled while their dialog is open

**Spec**: `specs/291-confirmation-opener-disabled/spec.md`
**Branch**: `fix/291-confirmation-opener-disabled`
**Bump**: `patch` — a fix to present control state; `VERSION` unchanged in the
slice's commit, applied with the changelog line in the pre-merge delivery
commit (C-SDD-VER)
**Preview**: `specs/291-confirmation-opener-disabled/preview/index.html` (static preview, Gate 1 re-entry accepted)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 + Django 4.0 test harness; vanilla ES5-style browser JS |
| Primary dependencies | none added; Playwright (Python) for E2E |
| Storage | none; no migration, no endpoint or payload change |
| Testing | Playwright E2E in five new files under `tests/e2e/` via `StaticLiveServerTestCase`; neighbours in `tests/e2e/test_tatib_templates.py` |
| Target platform | Web management UI and OBS dock-adjacent surfaces: Edit Tata Ibadah, Generate, sidebar rows, entry Preview, Media Library |
| Project type | Server-rendered templates + static JS |
| Performance goals | none |
| Constraints | No CSS changes (spec 266 paints already exist); focus unchanged; verse delete, OBS media prompt and legacy Fomantic modals untouched (FR-004/005) |
| Scale / scope | Five scripts, five new E2E files; no template edits |

## Constitution Check

No `CONSTITUTION.md` exists at the base commit — optional, never auto-created
(SDD-01); the table is empty by absence, not by waiver.

Re-checked after Phase 1: pass — no new dependency, no schema, no CSS; the only
production change is disabled-state timing on controls that already exist.

## Phase 0 — Research

See `research.md` (D001–D008). **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — the opener/accept lock invariants for all six surfaces plus
  the three exclusions; no entities.
- `contracts/` — `none.md`: no external interface changes.
- `quickstart.md` — five E2E lanes using the main checkout's venv, neighbours.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| US1/AC1 | `editors.js` copy click | `test` → `tests/e2e/test_confirmation_button_lock.py::CopyConfirmationLockTests::test_opening_disables_the_header_button` | name gating on accept unchanged |
| US1/AC2 | `editors.js` Leave guard | `test` → `…::test_leave_guard_keeps_the_button_disabled_until_leave` | Stay keeps both open and locked |
| US1/AC3 | `editors.js` `close` listener | `test` → `…::test_copy_every_close_route_hands_the_button_back` | Cancel/Escape/scrim/Leave |
| US1/AC4 | `editors.js` failure branch | `test` → `…::test_failed_accept_stays_disabled_until_reopen` | Name edit does not unlock |
| US2/AC1 | `generate.js` `showConfirm()` | `test` → `…::GenerateConfirmationLockTests::test_opening_disables_create` | — |
| US2/AC2 | `generate.js` `hideConfirm()` | `test` → `…::test_generate_every_close_route_hands_the_button_back` | Cancel/Escape/layer click |
| US2/AC3 | `generate.js` `close()`/`attemptClose()`/`reset()`/refusal | `test` → `…::test_close_refusal_and_fresh_open_unlock` | fresh modal starts unlocked |
| US2/AC4 | `generate.js` validation early return | `test` → `…::test_invalid_create_never_locks` | no confirmation, no lock |
| US2/AC5 | `generate.js` failure branch | `test` → `…::test_failed_accept_stays_disabled_until_reopen` | reopen enables |
| US3/AC1 | `editors.js` `openDeleteConfirm()` opener lock | `test` → `tests/e2e/test_sidebar_delete_confirm_lock.py::SidebarDeleteLockTests::test_opening_disables_the_row_button` | `trigger` is the tracked node |
| US3/AC2 | `editors.js` confirmation close | `test` → `…::test_every_close_route_hands_the_button_back` | Cancel/backdrop/Escape |
| US3/AC3 | `editors.js` `submitDelete()` catch | `test` → `…::test_failed_delete_accept_stays_disabled` | `R70` reference gate preserved |
| US4/AC1 | `preview.js` `pendingButton` lock | `test` → `tests/e2e/test_preview_mode_confirm_lock.py::PreviewModeLockTests::test_opening_disables_the_mode_button` | popover open |
| US4/AC2 | `preview.js` `cancelConfirmation()` | `test` → `…::test_every_close_route_hands_the_button_back` | Cancel/scrim/Escape/dialog cancel |
| US4/AC3 | `preview.js` `saveBreaks()` catch | `test` → `…::test_failed_save_accept_stays_disabled_until_reopen` | close happens before save resolves |
| US5/AC1 | `media-library.js` fresh Remove button | `test` → `tests/e2e/test_media_remove_confirm_lock.py::MediaRemoveLockTests::test_opening_disables_the_row_button` | `refresh()` replaces clicked node |
| US5/AC2 | `media-library.js` `closeDialog()` | `test` → `…::test_every_close_route_hands_the_button_back` | Cancel/scrim/Escape |
| US5/AC3 | `media-library.js` `#mediaConfirmRemove` | `test` → `…::test_failed_remove_accept_stays_disabled_until_reopen` | new busy state on accept |
| US6/AC1 | `entries.js` failed delete catch | `test` → `tests/e2e/test_entry_delete_accept_lock.py::EntryDeleteAcceptLockTests::test_failed_delete_accept_stays_disabled` | opener replaced by confirmation |
| US6/AC2 | `entries.js` fresh confirmation | `test` → `…::test_reopen_enables_the_accept` | fresh button built by `confirmDelete()` |
| Edge: dirty copy Name + Leave guard | `editors.js` | `test` → `CopyConfirmationLockTests::test_leave_guard_keeps_the_button_disabled_until_leave` | same as US1/AC2 |
| Edge: invalid Generate create | `generate.js` | `test` → `GenerateConfirmationLockTests::test_invalid_create_never_locks` | same as US2/AC4 |
| Edge: fragment re-render | `editors.js` fresh opener | `test` → `CopyConfirmationLockTests::test_a_re_rendered_fragment_starts_unlocked` | no module-level lock |
| Edge: exclusions unchanged | verse delete, OBS prompt, Fomantic modals | `inspection` — changed-file list excludes `songs_verse.js` and `obs-dock.js`; targeted neighbours green | FR-005 |
| FR-001 | all five opener invariants | `test` → the five opener tests above | capability `reading/R85` |
| FR-002 | blocked openings | `test` → invalid Generate test + inspection of protected-file/`canOpen()` paths | capability `reading/R85` |
| FR-003 | all six accept invariants | `test` → the six failed-accept tests above | capability `reading/R85` |
| FR-004 | no endpoint/template/CSS change; focus unchanged | `inspection` — `git diff --name-only`; focus assertions after Cancel in the new E2E | capability `reading/R85` |
| FR-005 | exclusions named and unchanged | `inspection` — Edge row above | capability `reading/R85` |
| SC-001 | copy + generate tracking | `test` → US1/AC2–AC3, US2/AC2 | browser `.disabled` assertions |
| SC-002 | invalid create never locks | `test` → US2/AC4 | — |
| SC-003 | neighbours green | `test` → the six neighbour tests in `quickstart.md` | regression run |
| SC-004 | failed accept locked until close/reopen on all six | `test` → the six failed-accept tests | network-boundary stubs (TDD-03/04) |
| SC-005 | sidebar/preview/media openers lock and unlock | `test` → US3/AC1–AC2, US4/AC1–AC2, US5/AC1–AC2 | — |
| SC-006 | exclusions unchanged | `inspection` — Edge/FR-005 rows | — |
| UI/UX states | disabled paints from spec 266, plus row/media/danger families | `inspection` — static preview specimens for all five openers and six failed accepts | no CSS numbers added |

**Verification split**: 31 test · 6 inspection · 0 manual

## Plan exit gate (SDD-14)

| Check | Result |
| --- | --- |
| Requirement coverage — every FR/SC/story scenario traced | pass — 37 rows above (20 story, 4 edge, 5 FR, 6 SC, 2 inspection) |
| Entity coverage — lock invariants named with no entities | pass — `data-model.md` |
| Interface coverage — none declared with reason | pass — `contracts/none.md` |
| Decision provenance — every D has rationale, alternatives, provenance | pass — `research.md` D001–D008 |
| Constitution conformance — no constitution, no violations | pass — both checks above |
| Zero unknowns | pass — `research.md` ends at 0 |
| Verification declared — every row has a method and runnable path | pass — split 31/6/0; `quickstart.md` |

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| | | |

No violations. The widened scope is kept in one slice because it is one
durable behaviour (FR-003's accept lock) across the design-system surfaces;
the excluded surfaces are named rather than folded in silently.

## Project Structure

### Documentation

```
specs/291-confirmation-opener-disabled/
  spec.md plan.md research.md data-model.md quickstart.md
  contracts/none.md checklists/requirements.md
  preview/README.md preview/index.html preview/assets/
  tasks.md analysis.md converge.md fold.md        (later stages)
```

### Source

```
static/web/editors.js                       # copy + sidebar delete locks
static/web/generate.js                      # create opener/accept locks
static/web/entries.js                       # entry delete failed-accept lock
static/web/preview.js                       # mode switch opener/accept locks
static/web/media-library.js                 # Remove opener/accept locks
tests/e2e/test_confirmation_button_lock.py  # copy/generate acceptance
tests/e2e/test_sidebar_delete_confirm_lock.py
tests/e2e/test_preview_mode_confirm_lock.py
tests/e2e/test_media_remove_confirm_lock.py
tests/e2e/test_entry_delete_accept_lock.py
backlog/board.md, backlog/items/ITEM-313-*   # card moves with the slice
docs/spec/reading.md                         # R85 added at Fold
VERSION, CHANGELOG.md                        # patch bump + line at delivery
```

### Structure Decision

Each lock is implemented in the module that already owns its confirmation's
state, because D001–D008 established that no cross-cutting signal covers every
dismissal route. E2E files are split per surface so each file's fixtures and
network stubs stay reviewable; neighbour tests remain the regression proof.
