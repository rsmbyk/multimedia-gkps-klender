# Tasks: Search results layout, right-side corpus filter, and top-bar placeholder

**Slice**: `specs/303-search-results-placeholder`
**Branch**: `feat/303-search-results-placeholder`
**Plan**: [`plan.md`](plan.md)
**Spec**: [`spec.md`](spec.md)

> **TDD rule (`docs/PROCESS.md`)**: Write failing tests first for each task group, confirm they fail against the current code, then implement until green.

## Phase 1 — Failing Tests First (Backend + E2E)

- [ ] **T001 [P]** Write Django view unit tests for `SearchView` corpus filtering (`?type=all|bible|songs|tatib`, invalid `type` fallback to `all`, full per-corpus count retention when filtered, and zero-match empty-filter state) and confirm red.
- [ ] **T002 [P]** Extend Playwright E2E tests (`tests/e2e/test_navigation_pending.py` / `tests/e2e/test_pending_consistency.py` / new `tests/e2e/test_search_results_layout.py`) covering:
  - Two-region desktop layout (`1440×900` left-shifted centred `.search-home` + `.search-results` beside `240px` `.search-aside`) and `reading/R15` landing preservation;
  - Corpus filter selection (`All`, `Alkitab`, `Kidung`, `Tata Ibadah`), URL persistence (`?q=...&type=...`), reload, Back/Forward, `#railSearch` restore, and new-query filter preservation;
  - Narrow/phone (`390×844` & `≤820px` container) Option 3 `"Filter: <active>"` trigger + `<dialog class="search-sheet">`;
  - Sticky scroll pinning of `.search-home` and `.search-results__bar` (including `"Filter: <active>"` on phone) on scroll;
  - `#pvPh-results` across `landing`, `results`, `reading` origins, interactive mid-load top bar + supersede, Q1/Q4 pure skeleton + aside count bars, `"Show more"` inline pending, HTML escaping, and reduced motion.
  Confirm new E2E assertions fail against current `develop`.

## Phase 2 — Backend & Templates

- [ ] **T003** Update `multimedia/web/reading/views.py` (`SearchView`) to parse `type` (`all|bible|songs|tatib`), compute all-corpus counts before filtering `groups`, expose `active_type`, `filter_options`, and `active_filter_label`, and handle empty-filter state. Verify T001 turns green.
- [ ] **T004** Update `multimedia/web/templates/reading/base.html` and `multimedia/web/templates/reading/search.html` to wrap `#searchHome`, `#searchResults`, and `#searchAside` in `.search-region > .search-layout > .search-main`, add `.search-results__bar` + `.search-filter__trigger`, `.search-aside` filter card, and `<dialog class="search-sheet">`.

## Phase 3 — Styles & Client Navigation

- [ ] **T005** Update `static/styles/design/components.css` with `.search-region` (`display: contents` on landing/reading; `container-type: inline-size` on results/`#pvPh-results`), `.search-layout` two-column grid, `.search-aside` card/options, sticky `.search-home` + `.search-results__bar` pinning, `@container (max-width: 820px)` Option 3 collapse + `dialog.search-sheet`, `.result-more.gkps-pending-item` opacity, and `#pvPh-results` pure skeleton bar rules (`--aside-count` etc.).
- [ ] **T006** Update `static/web/reading.js`:
  - Fix `placeholderFor` / `seedFrom` / `refreshSeed` / `historyKind` so `#globalSearch`, `#railSearch`, refresh, and `popstate` to `/search/?q=...` render `#pvPh-results` with the revamped two-region layout, interactive top bar, pure skeleton, and inert filter card/trigger;
  - Keep `"Show more"` (`kind: 'more'`) inline with 3px `.pv-stagebar` and locked `.result-more`;
  - Bind `.search-aside` and `.search-sheet` filter clicks to `navigate` with `?q=...&type=...`, preserve active `type` on `#globalSearch` submit and `saveSearchSnapshot` / `restoreSearchSnapshot`, and clear `type` on landing (`/` / `#railLogo`).

## Phase 4 — Verification & Regression Gate

- [ ] **T007** Run Django unit suite + Playwright E2E suite (including `tests/e2e/test_home_search_center.py` for `reading/R15`, `test_navigation_pending.py`, `test_pending_consistency.py`, and `test_search_results_layout.py`) across desktop (`1440×900`), narrow desktop (`960×900`), and phone (`390×844`).
- [ ] **T008** Check `specs/303-search-results-placeholder/checklists/requirements.md` (`CHK001`–`CHK006`) against observed code and test runs, and prepare Gate 3 Audit.
