# Implementation Plan: Editing a settled fill-in reopens its form filled

**Spec**: `specs/280-edit-fill-in-prefill/spec.md`
**Branch**: `fix/280-edit-fill-in-prefill`
**Base**: `32bd7909` (`develop`), 2026-12-12
**Bump**: patch 1.42.0 → 1.42.1 (declared at Plan; applied pre-merge per VER-04)
**Preview**: live — `specs/280-edit-fill-in-prefill/preview/README.md` (dev server + seed)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12, Django 4.0; vanilla browser JavaScript (no framework) |
| Primary dependencies | Django template fragment rendering (`_entry_form.html`), `editors.js` form loader, `entries.js` pickers, `media-entry.js`, Playwright (Python) E2E via Django `StaticLiveServerTestCase` |
| Storage | PostgreSQL/SQLite per settings; no schema, model or migration change. Settled data stays client-held (dialog + localStorage draft, spec 255) |
| Testing | Django `manage.py test` (throwaway DB): new server tests in `SlotEndpointTests`, new e2e file, generate-contract and progress/template neighbours; base comparison on a detached worktree at `32bd7909` |
| Target platform | Vercel (`@vercel/python`) and the browser; companion at `127.0.0.1:63174` unchanged |
| Project type | Server-rendered Django app with template partials and vanilla JS |
| Performance goals | One extra POST body on an existing fragment fetch (settled words included); no new query per kind beyond the slot lookup; no p95 goal |
| Constraints | Initial data honoured only for the slot's own fill-in on its own template (D004); no model/migration/endpoint/Create-payload change (FR-006); heading `Edit <kind>` and edit-mode picker behaviour (D002); media unchanged re-save sends no upload/register (D003) |
| Scale / scope | Four kinds × one reopening path each (text, song, passage, media), plus blank/guard/restore states |

## Constitution Check

`CONSTITUTION.md` is not present at the repo root (SDD-01: optional, never auto-created), so
there is no principle table to check. Re-checked after Phase 1: still absent; no check is owed.

## Phase 0 — Research

See `research.md`. **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — settled slot data, the `initial__*` request shape, the settled media
  selection; no database entity.
- `contracts/slot-form.md` — the additive parameters on the existing entry-form route; the
  Create payload is unchanged.
- `quickstart.md` — the runnable test commands, the base comparison, and the live preview.

## Traceability

| Story / requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| US1/AC1 + FR-001 — text reopens with words + mode | `views.py` bound form; `_entry_form.html`; `entries.js`; `generate.js` | `test` → `tests/e2e/test_generate_fill_in_edit_prefill.py::…test_editing_a_settled_text_fill_in_reopens_with_its_text_and_mode` + `multimedia/web/test_tatib_templates.py::…test_editing_a_settled_text_fill_in_opens_with_its_text_and_mode` | textarea holds the settled words, switcher reads Single-screen, Save enabled |
| US1/AC2 + FR-001 — song reopens named, verses ticked | same | `test` → e2e song test + server song test | search reads `NKB 152 Ada Kuasa`, checked IDs = settled IDs, summary `Bait 1–2` |
| US1/AC3 + FR-001 — passage reopens with its passage | same | `test` → e2e scripture test + server scripture test | `Matius` / `5` / `13` / `14`, settled edition, Save enabled after verse load |
| US1/AC6 + FR-001 — heading reads Edit | `views.py` title context; `entries.js` loading title | `test` → server text test (`Edit text` heading assertion) | blank Set keeps `New <kind>` |
| US1/AC4 + FR-003 — unchanged re-save settles same | validate path (unchanged) | `test` → e2e song + scripture tests | row value after re-save equals before |
| US1/AC5 + FR-003 — changed value replaces settled data | `generate.js` saved handling (unchanged) | `test` → e2e text test | draft record's `data.text` is the revision |
| US2/AC1 + FR-005 — media reopens with its file preselected | `_entry_form.html` strip; `media-entry.js` prefilled selection | `test` → e2e media test + server media test | hidden hash/filename, strip names the file, library row `aria-selected=true` |
| US2/AC2 + FR-005 — unchanged media re-save sends no upload/register | `media-entry.js` bypass | `test` → e2e media test | companion mock answers only `/files`; any upload/register attempt would fail the settle |
| US2/AC3 — a different file uses the existing paths | `media-entry.js` upload/library submit (unchanged) | `inspection` — the submit handler's upload/register branches are untouched except the initial-selection bypass, which keys on the seeded item only; existing spec 271/273 media e2e stay green | no new file path |
| US3/AC1 + FR-004 — first Set stays blank | `entries.js` (no initial data, GET as today) | `test` → e2e text test's first-Set assertion | empty textarea, save gated |
| US3/AC2 + FR-002 — restored draft reopens filled | `generate.js` draft restore → `openSlotForm` | `test` → e2e song/scripture/media tests (preseeded v2 records) | same settled object, restored or in-dialog |
| US3/AC3 + SC-004 — another template's values never prefill | `views.py` `_settled_slot_form` guard | `test` → server `test_settled_values_only_prefill_their_own_fill_in` | slot filtered by `pk + tatib + FILL_IN` |
| US3/AC4 + FR-003 — cancelling a filled Edit changes nothing | editor close handlers (unchanged) | `test` → e2e text test (filled-form Escape assertion) | settled record byte-identical after cancel |
| US3/AC5 — error re-render keeps resolvable values | `entry_validate` 400 fragment (unchanged rendering) | `inspection` — bound initial rendering and the 400 re-render are the same `_entry_form.html` bound-form path; a deleted reference yields its ordinary field error there | no new error surface |
| FR-002 + SC-005 — bound rendering pinned per kind, repeated keys kept | `views.py`; `entries.py` forms | `test` → the five server tests in `SlotEndpointTests` | textarea content, mode selection, song label + checked verses, selected book + initials, media fields + strip |
| FR-006 — no model/migration/endpoint/Create-payload change | changed-file list | `inspection` — list the slice's files; the generate POST shape and `tatib_generate` are untouched | the only route change is additive parameters (`contracts/slot-form.md`) |
| SC-001…SC-003 — the fills, the media fill, blank/restore states pass in a browser | all components | `test` → `tests/e2e/test_generate_fill_in_edit_prefill.py` (4 tests) | — |
| SC-006 — neighbours stay green | — | `test` → `tests/test_tatib_generate_contract.py`, `tests/e2e/test_use_template_progress.py`, template e2e neighbours in `quickstart.md` | base comparison on `32bd7909` for the new tests |

**Verification split**: 14 test · 3 inspection · 0 manual.

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| none — no constitution violation and no complexity deviation | — | — |

## Project Structure

### Documentation

```
specs/280-edit-fill-in-prefill/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  contracts/README.md  contracts/slot-form.md  checklists/requirements.md  preview/
```

### Source

```
multimedia/web/reading/views.py                 _settled_slot_form guard + Edit heading for bound slot forms
multimedia/web/templates/reading/_entry_form.html  media current-file strip for a settled slot form
static/web/generate.js                          Edit passes the slot's settled data to openSlotForm
static/web/entries.js                           openSlotForm initial POST; slot mark before wiring; edit mode
static/web/editors.js                           form loader accepts a POST body (slot reopen only)
static/web/media-entry.js                       preseeded library selection; unchanged re-save skips upload/register
multimedia/web/test_tatib_templates.py          server bound-rendering + guard tests
tests/e2e/test_generate_fill_in_edit_prefill.py browser acceptance per kind
```

### Structure Decision

The dialog already holds everything the form needs (D001): `generate.js` hands the slot's
settled data to `entries.js`, which POSTs it as `initial__*` with the existing load path; the
server binds the kind's form to it (guarded to the slot's own fill-in, D004) and renders the
fragment exactly as an Edit or 400 form renders. The pickers then wire a form that already holds
its values — no client-side replication of song labels, verse tiles, scripture edition or media
state (media's selection seeding is the one picker-side piece, D003). The loader's POST support
is additive and used only here; every other form load stays a GET.

## Exit Gate

| Check | Result |
| --- | --- |
| Requirement coverage | 6/6 FR, 6/6 SC (SC-001–SC-006), US1–US3 and their scenarios in the traceability table |
| Entity coverage | settled slot data, slot-form initial data, settled media selection — all in `data-model.md`; no database entity |
| Interface coverage | `contracts/slot-form.md` defines the additive parameters; Create/validate shapes unchanged |
| Decision provenance | `research.md` D001–D005; media scope and heading are owner decisions (Clarify, 2026-12-12) |
| Constitution conformance | no `CONSTITUTION.md`; n/a by SDD-01, no violation |
| Zero unknowns | `research.md` reports 0 |
| Verification declared | every traceability row names a method; 14 test · 3 inspection · 0 manual |

**Quickstart runnability**: the commands in `quickstart.md` run (SQLite lane); the new tests
must be shown red on the unmodified base worktree and green on the slice before Gate 2 closes
(Converge carries that evidence).
