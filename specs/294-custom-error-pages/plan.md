# Implementation Plan: Site-wide custom error pages

**Spec**: `specs/294-custom-error-pages/spec.md`
**Branch**: `feat/294-custom-error-pages`
**Bump**: `minor` — a new user-visible capability (the site's error
answers gain their own pages) under VER-10; `VERSION` is `1.45.6` at
Plan, unchanged in this slice's Fold commit and applied with the
changelog line in the pre-merge delivery commit (C-SDD-VER), as in
spec 293's PR.
**Preview**: `specs/294-custom-error-pages/preview/index.html` (static
preview, gate 1 accepted 2026-12-14)

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12, Django 4.0.1 (pinned in `requirements.txt`); no JS change |
| Primary dependencies | None added. Django's handler surface (`handler400/403/404/410/500` in the root URLconf, the `403_csrf.html` template hook); existing `tokens.css`/`components.css` design language |
| Storage | None touched (no models, migrations, endpoints) |
| Testing | Django test runner (`manage.py test`), new `ErrorPageTests` in `multimedia/web/tests.py` beside `MaintenanceModeTests`; targeted runs during the slice, full matrix deferred to push (repo convention) |
| Target platform | Every browser surface (reading, editor, admin, OBS, projector) plus `curl`/fetch callers |
| Project type | Server-rendered Django app; error answers are root-URLconf handlers over one standalone template |
| Performance goals | One template render per error answer, no query: handlers render without a request context (research D2), so the 500 answer cannot fail on session/auth/DB machinery |
| Constraints | Routing R1/R2/R3 answers unchanged (FR-006); DEBUG-on technical pages unchanged (FR-005); DRF's matched-view answers unchanged and the shell's JSON fetch contracts (400/403/404/405/409) untouched (FR-004, Edge Cases); spec 003's maintenance 503 untouched |
| Scale / scope | 1 new Python module, 2 templates, 5 handler registrations, 1 CSS block, 1 test class, 2 doc touches; no generic 4xx/5xx catch-all (spec Edge Cases) |

## Constitution Check

No `CONSTITUTION.md` exists in this repo (SDD-01: optional, never
auto-created), so there is no principle table to check against.

Re-checked after Phase 1: pass — no constitution to violate; the binding
constraints are the folded requirements routing R1/R2/R3 (unchanged) and
the new R4 this slice creates, each traced below.

## Phase 0 — Research

See `research.md`. **Unknowns remaining: 0.**

## Phase 1 — Design

- `data-model.md` — `none` (no entity or persistence change)
- `contracts/errors.md` — the handler statuses, audience rule and JSON
  `detail` shape this slice establishes
- `quickstart.md` — targeted test commands + manual smoke

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 | `multimedia/web/errors.py` (`page_not_found`), `multimedia/web/templates/reading/error.html`, `multimedia/urls.py` (`handler404`), `static/styles/design/components.css` (`.error__code`/`.error__home`/`.error__title`) | `test` → `multimedia/web/tests.py::ErrorPageTests.test_unknown_address_answers_custom_404_to_a_browser_navigation` + `test_page_not_found_handler_answers_custom_404_for_a_view_raised_404` | Integration through the real URLconf (DEBUG off, `Accept: text/html`) plus the handler a view-raised `Http404` reaches |
| FR-002 | `multimedia/web/errors.py` (`server_error`), `multimedia/urls.py` (`handler500`) | `test` → `ErrorPageTests.test_server_error_handler_answers_custom_500_without_leaking` | Handler called with a real request; rendered body asserted free of traceback/exception/settings text. No route raises on demand, so no client-level 500 test is claimed |
| FR-003 | `multimedia/web/errors.py` (`bad_request`, `permission_denied`, `gone`), `multimedia/urls.py` (`handler400/403/410`), `multimedia/web/templates/403_csrf.html` | `test` → `ErrorPageTests.test_csrf_refusal_answers_custom_403` (enforced-checks client through the real middleware) + `test_bad_request_handler_answers_custom_400`, `test_permission_denied_handler_answers_custom_403`, `test_gone_handler_answers_custom_410` | The CSRF row is the one refusal a browser actually meets unaided |
| FR-004 | `multimedia/web/errors.py` (`_respond` Accept negotiation) | `test` → `ErrorPageTests.test_unmatched_api_address_answers_json_detail_not_html` + `test_non_browser_request_answers_json_detail` | Matched API answers are DRF's; `multimedia.api` suite is the sibling evidence (SC-004) |
| FR-005 | (Django's own DEBUG gate; no code) | `test` → `ErrorPageTests.test_debug_on_still_answers_djangos_technical_404` | Guard row: behaviour this slice must not alter |
| FR-006 | (no route touched) | `inspection` — run the retirement/maintenance suites named in quickstart.md (`MaintenanceModeTests`, routing retirement tests in `multimedia/web/tests.py`); confirm their status assertions stay green unchanged | No new row's evidence; the existing suites are |
| SC-001 | FR-001 tests | `test` | Same rows as FR-001 |
| SC-002 | FR-002 test | `test` | Same row as FR-002 |
| SC-003 | FR-003 tests | `test` | Same rows as FR-003 |
| SC-004 | FR-004 tests + `multimedia.api` targeted run | `test` | Same rows as FR-004; sibling module run recorded at Polish |
| SC-005 | quickstart.md targeted runs | `inspection` — run the named modules; confirm green, and confirm no full-suite claim is made from them | Full matrix deferred to push per repo convention |

**Verification split**: 9 test · 2 inspection · 0 manual

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| (none) | — | — |

No constitution exists to violate, and no folded requirement is
contradicted: routing R1/R2/R3 are untouched, and R4 is created by this
slice through the gates, not silently.

## Project Structure

### Documentation

```
specs/294-custom-error-pages/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  contracts/  checklists/  preview/  analysis.md  converge.md  fold.md
```

### Source

```
multimedia/web/errors.py                          the five handlers + negotiation
multimedia/web/templates/reading/error.html       the one standalone card template
multimedia/web/templates/403_csrf.html            Django's CSRF hook, same card
multimedia/urls.py                                handler400/403/404/410/500
static/styles/design/components.css               .error__code/.error__home/.error__title (+reduced motion)
multimedia/web/tests.py                           ErrorPageTests beside MaintenanceModeTests
backlog/items/ITEM-316-custom-error-pages.md      (Speccing → In progress → Done; Ready promotion is the owner's, BRD-04)
docs/ARCHITECTURE.md                              one paragraph: the error surface
docs/GLOSSARY.md                                  "Error page" term
docs/spec/routing.md                              Fold: new R4
CHANGELOG.md                                      Fold: one Unreleased line (VERSION: delivery commit)
```

### Structure Decision

The handlers live in `multimedia/web/errors.py` beside the app that owns
the design language, registered from the root URLconf — the only place
Django reads `handlerFourOhFour`-style attributes — mirroring how
`multimedia/retirement.py` already puts cross-surface routing behaviour
in a project-level module imported by `urls.py`. One parameterized
template (`reading/error.html`) serves all five statuses and the CSRF
hook, so the copy pack has a single home and the card can never drift
between statuses; per-status `404.html`/`500.html` files were rejected
for exactly that drift (research D2).
