# Implementation Plan: A text option previewed from the Generate chooser is read-only

**Spec**: `specs/279-chooser-preview-read-only/spec.md`
**Branch**: `feat/279-chooser-preview-read-only`
**Base**: `4532b0ce` (`origin/develop`), 2026-12-12
**Bump**: patch 1.41.2 → 1.41.3 (declared at Plan)
**Preview**: `specs/279-chooser-preview-read-only/preview/index.html` (static)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12, Django 4.0, Django REST Framework; browser JavaScript/jQuery |
| Primary dependencies | Django template includes, `static/web/preview.js`, Playwright (Python) E2E via Django `StaticLiveServerTestCase` |
| Storage | PostgreSQL; no schema, model or migration change |
| Testing | Django `manage.py test` on a throwaway database (`gkps139`); new E2E plus neighbouring E2E/app tests; full `test_tatib_templates` has pre-existing red on `develop` |
| Target platform | Vercel (`@vercel/python`) and the browser; no new deployment surface |
| Project type | Server-rendered Django app with template partials and vanilla JS |
| Performance goals | No new network/model/render path; the preview source is server-rendered as now; the JS guard adds no runtime cost; no p95 goal |
| Constraints | No route, server view, model field, payload key or colour literal; read-only via `data-can-edit="false"`; a read-only single-screen option has no gap rows; an ordinary single-screen entry is read-only; `saveBreaks` refuses a non-editable split; no `<dialog>` Escape swallowing |
| Scale / scope | One chooser text-option preview path: default multi-line, single-screen, custom `[1]`; plus viewer, ordinary multi-line and ordinary single-screen entry states |

## Constitution Check

`CONSTITUTION.md` is not present at the repo root (SDD-01: optional, never auto-created), so
there is no principle table to check. Re-checked after Phase 1: still absent; no check is owed.

## Phase 0 — Research

See `research.md`. **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — five render-time/DOM entities, no database entity; invariants and not-modelled.
- `contracts/README.md` — `none` — no external interface; no route/view/model/payload change.
- `quickstart.md` — how to run the new and neighbouring tests, the base comparison on a separate
  base worktree, and the static/live preview.

## Traceability

| Story / requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| US1/AC1 + FR-001/002 + SC-001 — default multi-line read-only | `_generate_modal.html` option include; `_preview_src.html`; `preview.js` | `test` → `tests/e2e/test_tatib_templates.py::TataIbadahTemplateE2ETests::test_a_chooser_text_preview_is_view_only` | Doa Damai: 2 gap rows, 1 set after line 2, footer 44.5px, generate modal open |
| US1/AC2 + FR-001/002 + SC-001 — single-screen option, no gaps | same | `test` → same e2e | Doa Singkat: 0 gap rows, footer `Single-screen` 44.5px |
| US1/AC3 + FR-001/002 + SC-001 — custom `[1]` read-only | same | `test` → same e2e | Doa Perubahan: 3 gap rows, 1 set after line 1, footer `Custom breaks` |
| US1/AC4 + FR-004 + SC-002 — Escape leaves chooser and generate modal open | template close wiring; `preview.js` | `test` → same e2e | per-option Escape; final Cancel/close returns to the template page |
| US2/AC1 + FR-003 + SC-003 — ordinary multi-line editable for an editor | `tatib.html` page-level source; `_preview_src.html`; `preview.js` | `test` → same e2e | Doa Penutup: 2 editable rows, control present, footer 67px |
| US2/AC2 + FR-003 + SC-003 — ordinary multi-line read-only for a viewer | `_preview_src.html` `editor_enabled` branch | `test` → `multimedia/web/tests.py::ServiceEntryViewTests::test_viewer_can_read_preview_but_cannot_change_breaks` | viewer `data-can-edit="false"`, 0 editable gaps |
| US3/AC1 + FR-001/002 + SC-001 — chooser single-screen option, no gaps | same as US1/AC2 | `test` → same e2e | 0 gap rows, `Single-screen` label |
| US4/AC1 + FR-004 + SC-002 — Escape leaves chooser and generate modal open | same as US1/AC4 | `test` → same e2e | per-option Escape; chooser and modal still open |
| US4/AC2 + FR-004 + SC-002 — chooser Cancel + generate close returns | template close wiring | `test` → same e2e | both close; template page visible |
| US5/AC1 + FR-003 + SC-003 — ordinary single-screen read-only for an editor | `tatib.html` page-level flag (`option_of` or single-screen); `_preview_src.html` single-screen suppression; `preview.js` | `test` → same e2e | Doa Lain: 0 gap rows, control hidden, footer 44.5px |
| US5/AC2 + FR-003 + SC-003 — ordinary single-screen read-only for a viewer | same + `editor_enabled` branch | `test` → app viewer test + same e2e | no editable gaps, no save |
| FR-005 + SC-005 — `saveBreaks` guard; no route/server/model/colour | `preview.js` guard; changed-file list | `inspection` — guard returns before the fetch; list the changed files and look for a route/view/model/payload/colour literal | no forbidden artifact |
| SC-006 — viewer chooser, two saved breaks, Escape with unsaved modal changes | templates and `preview.js` | `test` → same e2e/app tests where reachable | read-only/no save/modal stays open |
| SC-006 — non-text option has no text preview; long text/many gaps keeps 44.5px and no modal shift | templates and `preview.js` | `inspection` — inspect the chooser option kind and the split footer/scroll | no new path; no layout shift |
| SC-004 — neighbouring E2E/app tests stay green | same files | `test` → targeted run on a throwaway DB; base comparison on a separate base worktree | new test red on base, green on slice |

**Verification split**: 13 test · 2 inspection · 0 manual.

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| none — no constitution violation and no complexity deviation | — | — |

## Project Structure

### Documentation

```
specs/279-chooser-preview-read-only/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  contracts/README.md  checklists/requirements.md  preview/index.html  preview/README.md
```

### Source

```
multimedia/web/templates/reading/_generate_modal.html   option includes pass preview_readonly=1
multimedia/web/templates/reading/_preview_src.html      data-can-edit / single-screen suppression / footer
multimedia/web/templates/reading/tatib.html             page-level option + ordinary single-screen flag
static/web/preview.js                                   saveBreaks guard; wireSplit already disables
tests/e2e/test_tatib_templates.py                       new read-only test + updated ordinary states
```

### Structure Decision

The read-only state is carried by the preview source's `data-can-edit`, which the dialog already
honours. A chooser option source passes `preview_readonly=1`; the view computes the page-level text
block's flag (`row.parent_id` or an ordinary single-screen text entry) and the template passes
it; an ordinary page-level entry is read-only when it is an option or its
`default_screen_mode` is `single_screen`, so a single-screen ordinary entry is read-only while
a multi-line ordinary entry stays editable. `_preview_src.html` renders
`data-can-edit="false"` for that flag or `editor_enabled` false, suppresses gap rows when the
read-only split is single-screen, and leaves an editable multi-line split alone. `preview.js`
disables gaps and hides the control from `data-can-edit="false"` and makes `saveBreaks` return
before a fetch unless the split is editable. No new model, route, payload key or colour literal.

## Exit Gate

| Check | Result |
| --- | --- |
| Requirement coverage | 5/5 FR, 6/6 SC (SC-001–SC-006), US1–US5 and their scenarios in the traceability table |
| Entity coverage | chooser option source, page-level option source, preview split, read-only footer, save guard — all represented in `data-model.md`; no database entity |
| Interface coverage | none; `contracts/README.md` states `none` with the reason |
| Decision provenance | `research.md` D001–D006; footer label and ordinary single-screen read-only are owner decisions; static-vs-live is a recorded skipped assumption |
| Constitution conformance | no `CONSTITUTION.md`; n/a by SDD-01, no violation |
| Zero unknowns | `research.md` reports 0 |
| Verification declared | every traceability row names a method; 13 test · 2 inspection · 0 manual |

**Quickstart runnability**: the commands in `quickstart.md` run; the full `test_tatib_templates`
module's pre-existing red on `develop` is named and is not a plan gap. The new test must be shown
red on the unmodified base worktree and green on the slice before Gate 2.