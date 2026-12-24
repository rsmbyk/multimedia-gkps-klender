# Tasks: Site-wide custom error pages

**Spec**: `specs/294-custom-error-pages/spec.md`
**Plan**: `specs/294-custom-error-pages/plan.md`
**Verification split**: 9 test · 2 inspection · 0 manual

Run order is sequential in one thread ([P] = order-independent, not
concurrent). Test tasks come first per TDD and are run red before the
implementation task that greens them; handlers land per story so every
test is watched failing for the right reason.

## Phase 1 — Setup

- [x] T001 Move `ITEM-316` to In progress: `backlog/items/ITEM-316-custom-error-pages.md` (`status: in-progress`) and its row in `backlog/board.md` (Ready promotion stays the owner's, BRD-04)

## Phase 2 — Foundational

- [x] T002 Add the error rules to `static/styles/design/components.css` beside the maintenance block: `.error__code` (`.9375rem`, `letter-spacing: .08em`, `--head-ink`, `16px` above), `.error__title` (`margin-top: 8px`), `.error__home` (`44px` min-height, `--active-bg`/`--active-ink`, `--r-btn`, `--p-hover`/`--p-press` states, `--focus` outline) and its `prefers-reduced-motion` transition removal — the preview's inline numbers, verbatim

## Phase 3 — US1 (P1) 🎯 MVP

**Goal**: A wrong browser address answers the custom 404 card.
**Independent test**: DEBUG-off client, `Accept: text/html`, unknown address → 404, card copy + home link, no technical text.

- [x] T003 [P] [US1] Write failing tests in `multimedia/web/tests.py` (`ErrorPageTests`, beside `MaintenanceModeTests`): `test_unknown_address_answers_custom_404_to_a_browser_navigation`, `test_page_not_found_handler_answers_custom_404_for_a_view_raised_404`; run red
- [x] T004 [US1] `multimedia/web/errors.py`: copy pack + `_respond` (HTML branch only for now) + `page_not_found`; `multimedia/web/templates/reading/error.html` (standalone maintenance card, `error_*` context with the 404 pack as defaults, literal `/` home link, `noindex`); register `handler404` in `multimedia/urls.py`; run T003 green

## Phase 4 — US2 (P1)

**Goal**: A crash answers the calm 500 card and leaks nothing.
**Independent test**: The 500 handler, called with a real request, renders the card; the body holds no traceback/exception/settings text.

- [x] T005 [P] [US2] Write failing test `ErrorPageTests.test_server_error_handler_answers_custom_500_without_leaking`; run red
- [x] T006 [US2] `multimedia/web/errors.py`: `server_error` (renders without a request, per research D2); register `handler500`; run T005 green

## Phase 5 — US3 (P2)

**Goal**: Refusals (400/403/410/CSRF) answer the same card, own copy.
**Independent test**: Enforced-CSRF POST → custom 403 through the real middleware; the three handlers answer their packs directly.

- [x] T007 [P] [US3] Write failing tests: `test_csrf_refusal_answers_custom_403`, `test_permission_denied_handler_answers_custom_403`, `test_bad_request_handler_answers_custom_400`, `test_gone_handler_answers_custom_410`; run red
- [x] T008 [US3] `multimedia/web/errors.py`: `permission_denied`, `bad_request`, `gone`; register `handler403`/`handler400`/`handler410`; `multimedia/web/templates/403_csrf.html` (one include pinned to the 403 pack); run T007 green

## Phase 6 — US4 (P2)

**Goal**: Machine requests keep JSON `detail` at the same status.
**Independent test**: Unmatched `/api/` and non-HTML requests → JSON detail; HTML requests still get the card.

- [x] T009 [P] [US4] Write failing tests: `test_unmatched_api_address_answers_json_detail_not_html`, `test_non_browser_request_answers_json_detail`; run red
- [x] T010 [US4] `multimedia/web/errors.py`: complete `_respond` with the `Accept` negotiation (research D3); run T009 green with T003–T008 still green

## Phase 7 — Polish

- [x] T011 [US4] Write the FR-005 guard `test_debug_on_still_answers_djangos_technical_404`; run green (behaviour this slice must not alter — watched able to fail at Converge by mutation)
- [x] T012 Docs: error-surface paragraph in `docs/ARCHITECTURE.md`; "Error page" term in `docs/GLOSSARY.md`
- [x] T013 Run the sibling modules named in `quickstart.md` (`multimedia.api`, the `multimedia.web.tests` retirement/maintenance classes) and record the targeted result for Converge (FR-006/SC-004/SC-005, inspection)

## Phase N+1 — Convergence

<!-- written by Converge only; absent until it runs -->
