# Implementation Plan: Centre the custom error card on the page

**Spec**: `specs/301-error-page-centering/spec.md`
**Branch**: `fix/301-error-page-centering`
**Bump**: `patch` — fixes the centred-card layout and the at-home home link in an existing capability (`routing/R4`) with no new capability or breaking change (`1.48.2` → `1.48.3`, applied immediately before merge per `VER-04` / `C-SDD-VER`).
**Preview**: live preview at `http://127.0.0.1:8767/no-such-page-300` (DEBUG-off server from the slice worktree; see `preview/README.md`). The centring and home-link preview edits are already in the worktree, uncommitted — chronology recorded in the spec's Assumptions.

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12, Django 4.0.1 (project venv) |
| Primary dependencies | Zero new dependencies; one CSS declaration, one template conditional, one context value |
| Storage | None — no models, migrations or queries touched; the error card still depends only on static assets (routing/R4) |
| Testing | Django `TestCase` (`multimedia.web.tests.ErrorPageTests`, `MaintenanceModeTests`) for the home-link behaviour + JSON/routing regressions; Playwright geometry probe against the live DEBUG-off server for centring (CSS geometry has no unit-test surface) |
| Target platform | Server-rendered Django app; standalone templates (`reading/error.html`, `reading/maintenance.html`, `app_settings/signin.html`) |
| Project type | Server-rendered Django application, vanilla CSS/JS |
| Performance goals | Negligible (one `request.path` comparison per error response) |
| Constraints | Keep `body { display: flex }` shell rule, card size/padding/tokens/copy (other than FR-004's conditional link), status routing, JSON branch and the no-request-context render (spec 294 D2) intact |
| Scale / scope | Three source files (`static/styles/design/components.css`, `multimedia/web/errors.py`, `multimedia/web/templates/reading/error.html`) plus tests and `docs/spec/routing.md` at Fold |

## Constitution Check

No `CONSTITUTION.md` exists in this repository (`SDD-01`), so there are no constitution principles to satisfy. Repository conventions (`AGENTS.md`, `docs/PROCESS.md`: `sdd`, `tdd`, `git-flow`, `semver`, `kanban`) apply cleanly with zero violations.

Re-checked after Phase 1: pass — no new interface, dependency or schema; the two preview edits trace to FR-001/FR-002 and FR-004 respectively, and every row below names its verification.

## Phase 0 — Research

See [`research.md`](research.md). **Unknowns remaining: 0.**

## Phase 1 — Design

- [`data-model.md`](data-model.md) — the `.maintenance` shell's flex sizing and the `error_home` context flag (no DB models).
- [`contracts/README.md`](contracts/README.md) — `none` (error responses keep their statuses and JSON shape; only the at-home HTML link rendering changes, per FR-004).
- [`quickstart.md`](quickstart.md) — test lane and live-preview commands.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| `FR-001` | `static/styles/design/components.css` (`.maintenance { flex: 1 }`) | `inspection` — Playwright probe of the live served 404 page at 1440×900 and 390×844 | Card centre offset 0px on both axes (SC-001) |
| `FR-002` | `static/styles/design/components.css` (`.maintenance`) | `inspection` — same probe on `/settings/`; maintenance notice shares the identical markup/rule | Sign-in dx 0px, dy −28px unchanged (SC-003) |
| `FR-003` | `multimedia/web/errors.py`, shell `body` rule untouched | `test` → `multimedia.web.tests.ErrorPageTests` (whole class incl. JSON, DEBUG-on and unmatched-API tests) + `MaintenanceModeTests` | Status routing and JSON branch green as-is |
| `FR-004` | `multimedia/web/errors.py` (`error_home` context), `multimedia/web/templates/reading/error.html` | `test` → new `ErrorPageTests` cases: handler at `/` omits the link, handler off-home keeps it | Names settled at Implement (T002) |
| `US1/AC1` | `components.css` (`.maintenance`) | `inspection` — live probe at 1440×900 | dx/dy 0px (SC-001) |
| `US1/AC2` | `components.css` (`.maintenance`) | `inspection` — live probe at 390×844 | dx/dy 0px; card 358px wide (SC-001) |
| `US1/AC3` | `multimedia/web/errors.py` (JSON branch untouched) | `test` → `ErrorPageTests.test_non_browser_request_answers_json_detail`, `test_unmatched_api_address_answers_json_detail_not_html` | Existing tests, unchanged |
| `US1/AC4` | `errors.py` + `error.html` | `test` → new `ErrorPageTests` at-home case (T002) | Link absent at `/` (SC-004) |
| `SC-001` | live 404 page | `inspection` — probe at 1440×900 and 390×844 | 0px offsets (INSP in T005) |
| `SC-002` | `components.css` | `inspection` — probe boxes before/after | 473.75×361.59px unchanged; x 16px → 483.125px |
| `SC-003` | `/settings/` sign-in | `inspection` — live probe at 1440×900 | dx 0px, dy −28px (unchanged padding) |
| `SC-004` | `errors.py` + `error.html` | `test` → new `ErrorPageTests` cases (T002) + `inspection` probe of the link-less card | Absent at `/`, present off-home; height 293.59px |

**Verification split**: 5 test · 7 inspection · 0 manual

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| (none) | — | — |

## Project Structure

### Documentation

```text
specs/301-error-page-centering/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  analysis.md  converge.md  fold.md
  contracts/README.md
  checklists/requirements.md
  preview/README.md
```

### Source

```text
static/styles/design/components.css        # .maintenance gains flex: 1 (FR-001/FR-002)
multimedia/web/errors.py                   # error_home context from request.path (FR-004)
multimedia/web/templates/reading/error.html# link unless error_home is False (FR-004)
multimedia/web/tests.py                    # new ErrorPageTests at-home cases (FR-004)
docs/spec/routing.md                       # R4 modified block at Fold (FR-001/FR-004)
backlog/items/ITEM-323-*.md                # card at delivery (ID re-checked then)
```

### Structure Decision

Confine the change to the shared `.maintenance` rule and the error template/context pair; the shell `body` rule, templates of the sibling standalone pages, status routing and the JSON branch stay untouched.
