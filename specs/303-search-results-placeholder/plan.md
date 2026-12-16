# Implementation Plan: Search results layout, right-side corpus filter, and top-bar placeholder

**Slice**: `specs/303-search-results-placeholder`
**Branch**: `feat/303-search-results-placeholder`
**Spec**: [`spec.md`](spec.md) (Approved)
**Demand**: `ITEM-325`

## Technical Context

- **Backend**: Python 3.12, Django 4.0, `multimedia/web/reading/views.py` (`SearchView`, `SEARCH_GROUP_LABELS = (('bible', 'Alkitab'), ('songs', 'Kidung'), ('tatib', 'Tata Ibadah'))`, `_shown_counts`, `_search_groups`) and `multimedia/web/reading/search.py` (`search_page()`).
- **Templates**: `multimedia/web/templates/reading/base.html` (`#stage`, `#searchHome`, `#globalSearch`, `#searchQuery`, `#searchResults`) and `multimedia/web/templates/reading/search.html`.
- **Styles**: `static/styles/design/components.css` (`.stage`, `.search-home`, `.search-results`, `.result-group`, `.pv-placeholder`, `.pv-stagebar`, `.result-more`).
- **Client navigation**: `static/web/reading.js` (`saveSearchSnapshot`, `restoreSearchSnapshot`, `STAGE_KINDS`, `seedFrom`, `refreshSeed`, `placeholderFor`, `navigate`, `applyPage`, `bindStageExtras`, `openSearch`, `historyKind`).
- **Tests**: Django view tests (`pytest` / `manage.py test`) + Playwright Python E2E (`tests/e2e/test_home_search_center.py`, `tests/e2e/test_navigation_pending.py`, `tests/e2e/test_pending_consistency.py`, and new E2E specs for slice 303).

## Architecture & Design

### 1. URL & Backend Corpus Filter Contract (`SearchView`)
- Accept optional query parameter `type` in `SearchView`: valid values `all` (default / omitted), `bible`, `songs`, `tatib`. Unknown/invalid values fall back to `all`.
- Always compute full per-corpus counts (`total_all`, and counts for `bible`, `songs`, `tatib`) from the matched search results so the right-side filter card (and Option 3 `<dialog>` sheet) can show accurate counts for all four options regardless of which filter is active.
- Filter rendered `groups` to `[g for g in groups if active_type in ('all', g['kind'])]`. When `active_type != 'all'` and the selected corpus has 0 matches (while `total_all > 0` or `0`), render a clear scoped empty-filter message in `#searchResults` (with a reset link/action to `All`) and no stale groups from other corpora.
- Expose `active_type` (`all|bible|songs|tatib`), `filter_options` (`[{kind, label, count, active}]`), and `active_filter_label` (`All|Alkitab|Kidung|Tata Ibadah`) in template context and `data-active-type` on `#searchResults` / `#searchAside` for client snapshot/navigation sync.

### 2. Two-Region Layout, Sticky Scroll Pinning & Option 3 Narrow Collapse
- **DOM wrapper in `base.html`**: Wrap `#searchHome`, `#searchResults`, and new `#searchAside` inside `<div class="search-region"><div class="search-layout" id="searchLayout"><div class="search-main">...</div><aside class="search-aside" id="searchAside">...</aside></div></div>`, plus `<dialog class="search-sheet" id="searchFilterSheet">` outside `.stage` (sibling of other shell dialogs).
- **Landing / reading preservation (`reading/R15`)**: By default (`.search-region, .search-layout, .search-main { display: contents; }` and `.search-aside { display: none; }`), landing (`/`, `data-home="landing"`) and reading (`data-read="on"`) layouts see zero extra boxes, preserving `reading/R15` centring and offsets.
- **Results two-region grid (`:root[data-home="results"][data-read="off"]`)**:
  - `.search-region { display: block; width: 100%; container-type: inline-size; }`
  - `.search-layout { display: grid; grid-template-columns: minmax(0, 1fr) 240px; gap: 32px; align-items: start; width: 100%; }`
  - `.search-main { display: block; grid-column: 1; min-width: 0; }` — `.search-home` (`max-width: 610px`) and `.search-results` (`max-width: 690px`) centre horizontally within `.search-main`.
  - `.search-aside { display: block; grid-column: 2; padding-top: 6px; position: sticky; top: 24px; }`
- **Sticky scroll pinning (`FR-001`, `FR-004`)**:
  - `.search-main .search-home { position: sticky; top: 0; z-index: 5; background: var(--canvas); }`
  - `.search-results__bar { position: sticky; top: 88px; z-index: 4; background: var(--canvas); padding-bottom: 12px; margin-bottom: 14px; }`
  - Works identically on desktop (`window` scroll) and phone (`390×844` `.stage` scroll below `.topbar` `58px`), pinning both the search bar and the `"Results for “<query>”"` + `"Filter: <active>"` row.
- **Narrow / phone collapse (`@container (max-width: 820px)` on `.search-region`)**:
  - `.search-layout` collapses to `minmax(0, 1fr)` (`gap: 0`), `.search-aside` hides (`display: none`), `.search-results__bar` becomes `display: flex; align-items: center; justify-content: space-between; gap: 12px;`, and `.search-filter__trigger` (`"Filter: <active>"`, `30px` pill) appears beside `.search-results__intro` while keeping `reading/R15` `results.top = 164px` on `390×844`.
  - Tapping `.search-filter__trigger` opens `dialog.search-sheet` (`max-width: min(420px, 100vw)`) with the 4 corpus options + counts; choosing an option closes the sheet and navigates to the filtered URL.

### 3. `#pvPh-results` Placeholder & Navigation Paths (`static/web/reading.js`)
- **`placeholderFor(url, kind, seed)`**:
  - On `kind === 'more'` (`"Show more"`): return `null` (no `#pvPh-results` / `#pvPh-bible`), keep settled `.search-results` and `.search-aside` visible, run the 3px `.pv-stagebar`, and lock `.result-more` (`aria-disabled="true"`, `.gkps-pending-item`, `opacity: 0.58`).
  - On any non-empty `/search/?q=...` transition (`kind === 'search'`, `'results'`, `'refresh'`, or `popstate` via `historyKind`): build `#pvPh-results` with the same `.search-region > .search-layout` structure:
    - Interactive `.search-home` (`pointer-events: auto`, no 96px logo, prefilled with `seed.q` via `input.value`, clearable via `.field-clear`, submittable mid-load to cancel/supersede and preserve active `type` filter).
    - Inert `.search-results` (`pointer-events: none`) with `Results for “<query>”` (via `.textContent`), inert `"Filter: <active>"` button, and pure skeleton groups (`pv-ph-bar--group-title`, `pv-ph-bar--group-count`, `pv-ph-bar--result-title`, `pv-ph-bar--sub`, `pv-ph-bar--verse`, `pv-ph-bar--line` — zero hardcoded `"Yohanes 3:16"`, `"Passage"`, `"Song"`, or `"Show more"` text).
    - Inert `.search-aside` (`pointer-events: none`) with `All`, `Alkitab`, `Kidung`, `Tata Ibadah`, active filter marked (`aria-pressed="true"`), and `24×12px` `.pv-ph-bar--aside-count` bars.
- **Filter persistence & `navigate` integration**:
  - `#globalSearch` submit preserves the active `type` query param when non-`all` (or reads it from current search URL / `#searchResults[data-active-type]`).
  - `saveSearchSnapshot` / `restoreSearchSnapshot` store and restore the full `/search/?q=...&type=...` URL so `#railSearch` restores both query and corpus filter.
  - Clicking a corpus filter option in `.search-aside` or `.search-sheet` calls `navigate(filteredUrl, { kind: 'results', seed: { q, type } })`, triggering `#pvPh-results` with the target `type` marked active.
  - Clicking `/` or `#railLogo` resets to landing (`data-home="landing"`), clearing the active corpus filter.
