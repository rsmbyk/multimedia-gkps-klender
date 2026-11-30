# Implementation Plan: Hide pending sidebar controls, keep the row content

**Spec**: `specs/262-pending-row-date-overlap/spec.md` — Accepted at gate 1, 2026-11-29.
**Branch**: `fix/262-pending-row-date-overlap` (cut from `develop` at `ca30079a`)
**Bump**: `patch` — declared here; `VERSION` reads `1.37.20` at Plan. Re-check immediately before
the pre-merge stamp, since a sibling slice may take the next patch first.
**Preview**: live at `http://127.0.0.1:8792/`; numbers frozen in the spec's `## UI/UX` before gate 1.

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12, Django 4.0.1; ES5-style vanilla JS |
| Primary dependencies | none added — existing stylesheet and `reading.js` |
| Change surface | `static/styles/design/components.css`, the spec 243 pending block only (one declaration) |
| Storage | no migration, no model field, no route, no API |
| Testing | one Playwright E2E module `tests/e2e/test_pending_sidebar_controls.py` with a held fetch; full suite deferred to push |
| Target platform | local Django dev server and Vercel `@vercel/python`; Chromium at 1440×900 |
| Performance goals | unchanged — same DOM, same request count, no new style recalc trigger |
| Constraints | rest/hover/focus behaviour and R61 lock semantics stay byte-identical; no commit before Fold; no push without a separate word |
| Scale / scope | every `li.gkps-pending-row` in `#panelBody` and `#chList`; the drag grip is out of scope |

## Constitution Check (before Phase 0)

No `CONSTITUTION.md` at the repo root — nothing to check. Complexity Tracking stays empty.

## Phase 0 — Research

See `research.md`: D001–D007, each with rationale, alternatives and provenance. **Unknowns remaining:
0.** The Clarify question about the drag grip timed out and stands as the recorded assumption in the
accepted spec; it is not carried as an open design question.

## Phase 1 — Design

- `data-model.md` — no entities; the state is an existing CSS class on an existing DOM node.
- `contracts/README.md` — `none`, with the reason written down.
- `quickstart.md` — worktree server, probe and targeted-test commands.
- `preview/README.md` — live shape, route, and every state reachable by hand.

The design follows the accepted live preview: no new component, no new CSS class, no new JS state.

## Constitution Check (after Phase 1)

Unchanged: still no constitution; no Complexity Tracking entry added.

## Traceability

| Requirement / scenario | Component | Verified by |
| --- | --- | --- |
| US1/AC1+AC2 · FR-001 · SC-001 — no control paints on a pending service row | `components.css` pending block | `test` → `tests.e2e.test_pending_sidebar_controls.test_pending_service_row_hides_controls` |
| US1/AC4 · FR-002 · SC-002 — date, Today badge and name stay painted | templates + the same CSS block (no template change) | `test` → `…test_pending_service_row_keeps_its_marks` |
| US1/AC6 · FR-003 · SC-003 — control reveal returns after settlement | `components.css` pending block | `test` → `…test_controls_return_after_settlement` |
| US1/AC3 — pointer entering or leaving mid-fetch changes nothing | `components.css` pending block | `test` → `…test_pointer_does_not_change_pending_controls` |
| US1/AC5 — songbook and second-level song rows follow the same rule | generic `li.gkps-pending-row` selector | `test` → `…test_other_sidebars_hide_controls` |
| FR-004 — accessible label keeps name, date and Today wording | `multimedia/web/templates/reading/_tatib_panel.html` | `inspection` — aria-label expression unchanged; probe reports the same label at rest and pending |
| Edge — a superseding click unlocks the first row | `static/web/reading.js` `unlockItem` | `inspection` — JS untouched; existing R61 cancellation path |
| Edge — hymn rows and non-editable sessions have no controls to hide | templates' `editor_enabled` guards | `inspection` — guards untouched; probe on `/songs/` shows hymn rows unaffected |

**Verification split**: 5 test · 3 inspection · 0 manual

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| — | — | — |

## Project Structure

### Documentation

```
specs/262-pending-row-date-overlap/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  contracts/README.md  checklists/requirements.md  preview/
```

### Source

```
static/styles/design/components.css   one declaration in the spec 243 pending block
tests/e2e/test_pending_sidebar_controls.py   new, targeted module
```

### Structure Decision

The change sits in the existing stylesheet beside the rule it corrects; no new source directory,
no new module outside the E2E lane. The probe and screenshot stay in the slice's `preview/` folder as
the frozen gate-1 evidence, alongside the README that names every state.
