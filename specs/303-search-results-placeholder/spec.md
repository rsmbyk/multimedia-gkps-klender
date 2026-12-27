# Feature Specification: Search results layout, right-side corpus filter, and top-bar placeholder

**Slice**: `specs/303-search-results-placeholder`
**Branch**: `feat/303-search-results-placeholder`
**Created**: 2026-12-16
**Status**: Approved
**Input**: Owner requests — (1) "can you revamp the search result placeholder to display the search bar/field at the top with the search query and the placeholder below it. you know, just like google search"; (2) revised at Gate 1 (2026-12-16): "can you shift the search bar and the result a bit to the left, make one part of some-ish to be the right side control where for starter i want it to be able to filter to only show result from either bible, songs, or services. and center the search bar and search result on the rest part of the page"
**Demand**: ITEM-325
**Capability**: `reading/R62` (modified), `reading/R86` (modified), `reading/R15` (preserved / extended for horizontal two-region results layout)

## Scope

### In scope

- **Revamped search results layout (`[data-home="results"]`)**: shifting the search bar (`.search-home`) and search results (`.search-results`) left to reserve a right-side control column inside `.stage`, centring `.search-home` and `.search-results` horizontally within the remaining main region of `.stage`.
- **Right-side corpus filter control**: filtering search results to show all corpora or only one corpus — Bible (`Alkitab`), Songs (`Kidung`), or Services (`Tata Ibadah`) — across `SearchView`, templates, in-place navigation/snapshots, and responsive layouts.
- **Revamped search results placeholder (`#pvPh-results`)**: rendering the compact `.search-home` bar at the top prefilled with the active query, the pure skeleton `.search-results` beneath it, and the matching right-side control area, aligned to the revamped results layout across desktop and phone viewports regardless of origin (`data-home="landing"`, `data-home="results"`, or `data-read="on"`).
- **Consistent search-results transitions**: fixing `#globalSearch` submit (`kind: 'search'`), `#railSearch` saved snapshot (`kind: 'results'`), in-place refresh (`kind: 'refresh'`), and browser Back/Forward (`historyKind`) so every full search-results load renders `#pvPh-results` seeded with the target query (never `#pvPh-bible`), while `"Show more"` (`kind: 'more'`) keeps results visible with the 3px `.pv-stagebar` and locked control.

### Out of scope

- Empty search landing (`/` and `#pvPh-search-home` with centred 96px logo and empty input — no right-side control column on landing).
- Search matching algorithms, token grammar, or ranking order (`specs/104`, `specs/105`).
- Bible chapter, song, service (Tata Ibadah), or Media Library placeholders.
- Save-triggered quiet refreshes on an open results page (`reading/R85`).
- Future controls beyond the starter corpus filter inside the right-side control panel (the panel reserves space for future controls, with corpus filtering as the starter control).

## User Scenarios & Testing

### US1 — Search results and search bar shift left and centre beside a right-side control column (P1)

**Why this priority**: The search bar and results currently centre across the entire `.stage` width with no dedicated space for results-side controls; splitting `.stage` on `[data-home="results"]` creates room on the right for filters while keeping the search bar and results centred in the remaining main space.

**Independent Test**: Open `/search/?q=kasih` on desktop (`1440×900`) and inspect the horizontal centres of `.search-home__form` and `.search-results` relative to the main left region of `.stage` versus the right-side control column, then compare with the empty landing page (`/`).

**Acceptance scenarios**

1. **Given** search results are displayed (`[data-home="results"]`) on a desktop viewport **When** the page renders **Then** `.stage` allocates a right-side control column and a main search column to its left, and both `.search-home__form` and `.search-results` are horizontally centred within that remaining main column (not over the full `.stage` width).
2. **Given** search results are displayed **When** inspecting vertical placement **Then** the compact `.search-home` bar stays at the top of `.stage` (`46px` from top at desktop; `82px` at `390×844` per `reading/R15`), and the empty landing page (`/`) remains unchanged (`data-home="landing"` stays full-stage centred with no right-side control column).
3. **Given** the viewport is too narrow for side-by-side columns (phone `≤720px` or narrow/sidebar-open desktop widths) **When** search results render **Then** the right-side column collapses and a compact `"Filter: <active>"` trigger button appears beside the `"Results for “<query>”"` intro line (`reading/R15`'s `results.top` stays unchanged at `164px` on `390×844`); activating it opens the filter sheet (`All`, `Alkitab`, `Kidung`, `Tata Ibadah` with counts).

### US2 — Right-side control filters search results to Bible, Songs, or Services (P1)

**Why this priority**: Operators searching a broad word (`kasih`, `Allah`) get results across Alkitab, Kidung, and Tata Ibadah; a starter filter in the right-side column lets them narrow immediately to only Bible, Songs, or Services.

**Independent Test**: Run a query matching all three corpora, activate each filter option in the right-side control (`All`, Bible, Songs, Services), reload or use Back/Forward, and verify only the chosen corpus renders (plus empty-state handling when a corpus has zero hits).

**Acceptance scenarios**

1. **Given** a search-results page is open **When** the operator selects a corpus filter in the right-side control **Then** only results from that selected corpus are displayed (or all matching corpora when `All` is active).
2. **Given** the right-side filter control renders **When** inspecting its options **Then** it shows a single-select list/pill group for `All`, `Alkitab`, `Kidung`, and `Tata Ibadah` (matching the existing group names), each displaying its match count for the active query (with zero-match corpora disabled or displaying `0`).
3. **Given** the operator switches corpus filters, reloads the page, uses browser Back/Forward, returns via `#railSearch`, or submits a new query **When** navigation runs **Then** the selected filter is stored in the URL query parameter (e.g. `?q=kasih&type=bible`) and fetched in-place via `navigate` so reload, Back/Forward, and `#railSearch` restore it, while submitting a new query from the top search bar preserves the currently active filter (`All` if none).
4. **Given** a query has matches in Bible and Songs but zero matches in Services **When** the operator selects Services **Then** the results column shows a clear empty-filter message naming the query/corpus (and no stale groups from other corpora).

### US3 — Search results placeholder matches the revamped layout and interactive top bar (P1)

**Why this priority**: With the real search results page shifted left beside the right-side control column, `#pvPh-results` must render the same two-region layout — interactive top search bar, pure results skeleton below, and right-side control region — so settlement produces zero layout jump.

**Independent Test**: Trigger slow search-results loads from landing (`/`), results (`/search?q=...`), and a reading page (`/bible/...`) at desktop and phone widths; verify `#pvPh-results` position parity, Q1 pure skeleton, Q2 interactive search bar, and right-side control placeholder alignment.

**Acceptance scenarios**

1. **Given** any reading-shell page is open **When** a slow search-results load begins **Then** `#pvPh-results` displays the compact `.search-home` bar (no 96px landing logo) populated with the active query, `.search-results` beneath it showing `Results for “<query>”` and pure skeleton result groups (grey bars for group headings, counts, and title/meta/excerpt rows — zero `"Yohanes 3:16"`, `"Passage"`, `"Song"`, or `"Show more"` strings), aligned to the exact same left-shifted main column as `[data-home="results"]`.
2. **Given** `#pvPh-results` is visible **When** inspecting the right-side control column (or the narrow/phone `"Filter: <active>"` button beside `"Results for “<query>”"`) while results are loading **Then** the filter card and option labels (`All`, `Alkitab`, `Kidung`, `Tata Ibadah`) render at the exact settled geometry with the active filter marked, grey skeleton bars replacing the unknown counts (`24×12px`), and the filter controls inert (`pointer-events: none`) until results arrive.
3. **Given** `#pvPh-results` is visible **When** the operator focuses, edits, clears, or submits the top `.search-home` search bar while results are loading **Then** the search bar remains interactive (`pointer-events: auto`, editable, clearable, and submittable) while `.search-results` stays inert; submitting a new query mid-load cancels the in-flight search fetch and retargets `#pvPh-results` to the new query.
4. **Given** the load started from `data-home="landing"` or `data-read="on"` **When** `#pvPh-results` paints **Then** it overrides landing's centring height/margin and `[data-read="on"]` hiding rules so the placeholder matches `[data-home="results"]` within `1px`.

### US4 — Every search-results request method and lifecycle edge stays consistent (P2)

**Why this priority**: Every entry path to `/search?q=...` must obey `reading/R86` and `reading/R61`/`R62` without regressing landing (`reading/R15`) or `"Show more"`.

**Independent Test**: Replay slow search navigation via `#globalSearch` submit, `#railSearch` saved snapshot, in-place refresh, browser Back/Forward, `"Show more"`, supersede, error fallback, reduced motion, and blank search submission.

**Acceptance scenarios**

1. **Given** the operator submits `#globalSearch` (`kind: 'search'`), clicks `#railSearch` with a saved query (`kind: 'results'`), refreshes `/search?q=...` (`kind: 'refresh'`), or uses Back/Forward to `/search?q=...` (`popstate`) **When** the fetch is pending **Then** `#pvPh-results` renders seeded with that target query (never `#pvPh-bible`).
2. **Given** a search-results page has a truncated group with a `"Show more"` link **When** the operator clicks `"Show more"` (`kind: 'more'`) **Then** the already-loaded results and right-side control stay visible (no `#pvPh-results` or `#pvPh-bible` replacement), the 3px `.pv-stagebar` runs at the top edge of `.stage`, and `.result-more` is locked until settlement, failure, or supersede.
3. **Given** no saved query exists or an empty/whitespace query is submitted **When** navigation runs **Then** `#pvPh-search-home` renders with centred logo and empty bar (`reading/R15` intact), and settlement, supersede, error fallback, polite status announcements, and reduced motion behave cleanly.

### Edge Cases

- **When** navigating from `html[data-home="landing"]` to results **Then** `#pvPh-results` must override landing's `min-height: calc(100svh - ...)` / `100dvh` and `[data-home="landing"] .search-home__inner` `margin-top` while adopting the results two-region grid/column layout.
- **When** navigating from `html[data-read="on"]` to results **Then** `#pvPh-results` must remain visible despite `[data-read="on"]` hiding rules on `.search-home` and `.search-results`.
- **When** sidebars (`#panel` and/or `#chapters`) are open on desktop alongside search results **Then** the main search column and right-side control column must fit or reflow cleanly without horizontal document overflow.
- **When** the query contains quotes, angle brackets, ampersands, or other HTML special characters (e.g. `Allah "Kasih" <script>`) **Then** query text is assigned via safe DOM properties/methods (`value` / `textContent` / template escaping), never raw `innerHTML` interpolation.
- **When** the query is very long (e.g. 120 characters) **Then** the top search input scrolls/clips horizontally inside its padded box without overlapping the clear or submit buttons.
- **When** an empty or whitespace-only query is submitted **Then** the shell navigates to `/` (`#pvPh-search-home` landing), with no right-side results control shown.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | On `[data-home="results"]`, `.stage` SHALL arrange the search content into a main search region on the left and a right-side control column (`search-aside` / right rail inside results), with both `.search-home` and `.search-results` horizontally centred within the remaining main region rather than the full stage width; when scrolling down, `.search-home` and `.search-results__bar` (`Results for “<query>”` row) SHALL remain pinned (`position: sticky`) at the top of the scroll viewport with opaque `--canvas` background. | `reading/R15` (extended), `reading/R62` (modified) |
| FR-002 | The right-side control column SHALL provide a starter single-select corpus filter (`All`, `Alkitab`, `Kidung`, `Tata Ibadah`) showing match counts per option, enabling the operator to view all matching corpora or filter results to only one corpus at a time. | `new: reading/R96` |
| FR-003 | The active corpus filter SHALL be persisted as a URL query parameter (`type=all\|bible\|songs\|tatib`, omitted or `all` for All) and switched via in-place `navigate` so reload, Back/Forward, and `#railSearch` restore the filter; submitting a new query from `#globalSearch` (or mid-load from `#pvPh-results`) SHALL keep the active `type` filter until changed or reset via `/` / `#railLogo`. | `new: reading/R96` |
| FR-004 | At narrow widths where side-by-side columns cannot fit (phone `≤720px` and narrow/sidebar-open desktop widths), the right-side column SHALL collapse and `.search-results` SHALL display a compact `"Filter: <active>"` button beside `"Results for “<query>”"` (keeping `reading/R15`'s `results.top` unchanged at `164px` on `390×844`, and remaining pinned together in `.search-results__bar` when scrolling) that opens the corpus filter sheet (`All`, `Alkitab`, `Kidung`, `Tata Ibadah` with counts). | `new: reading/R96`, `reading/R15` (preserved/extended) |
| FR-005 | When fetching search results (`?q=<non-empty>`), `#pvPh-results` SHALL render the revamped two-region results layout — the compact `.search-home` bar (with `.search-home__logo` omitted/hidden) prefilled with the target query, `.search-results` directly beneath it showing `Results for “<query>”` (plus the inert `"Filter: <active>"` button at narrow/phone widths) and pure skeleton result groups (no `"Yohanes 3:16"`, `"Passage"`, `"Song"`, or `"Show more"` text), and on two-column desktop widths the inert `.search-aside` filter card showing `All`, `Alkitab`, `Kidung`, `Tata Ibadah` with the active filter marked and grey skeleton bars in place of counts. | `reading/R62` (modified) |
| FR-006 | Inside `#pvPh-results`, the compact `.search-home`, `.search-results`, and right-side control boxes SHALL match the position, width (modulo `.stage`'s `3px` vertical scrollbar when overflowing at `≤720px`), padding, spacing, and typography of `[data-home="results"]` within `1px` (`0px` nominal offset) at both desktop (`>720px`) and phone (`≤720px`) viewports, regardless of origin (`data-home="landing"`, `data-home="results"`, or `data-read="on"`). | `reading/R62` (modified), `reading/R86` (modified) |
| FR-007 | Every in-page navigation to a non-empty `/search?q=...` route — `#globalSearch` form submission (`kind: 'search'`), `#railSearch` with a saved query (`kind: 'results'`), in-place refresh (`kind: 'refresh'`), and browser history traversal (`popstate` to `/search?q=...`) — SHALL resolve to `#pvPh-results` seeded with that target URL's non-empty `q` parameter (never `#pvPh-bible`). | `reading/R86` (modified) |
| FR-008 | While `#pvPh-results` is pending under `stage[aria-busy="true"]`, its top `.search-home` bar (`.search-home__input`, `.field-clear`, and `.search-home__submit`) SHALL remain interactive (`pointer-events: auto`, editable, clearable, and submittable) while `.search-results` stays inert; submitting a new query mid-load SHALL cancel and supersede the in-flight search fetch (`FR-011`). | `reading/R62` (modified), `reading/R61` (preserved) |
| FR-009 | Activating `.result-more` (`kind: 'more'`) on an open results page SHALL keep the already-loaded results and right-side control visible without inserting `#pvPh-results` or `#pvPh-bible`, SHALL run the 3px `.pv-stagebar` at the top of `.stage`, and SHALL lock `.result-more` until arrival, failure, or supersede. | `reading/R86` (modified) |
| FR-010 | Query text rendered into `#pvPh-results` SHALL be written via DOM properties/methods (`value`, `textContent`) without `innerHTML` interpolation, and empty search landing (`/` and `#pvPh-search-home`) SHALL remain unchanged (`reading/R15`). | `reading/R62` (modified), `reading/R15` (preserved) |
| FR-011 | The 3px `.pv-stagebar`, `aria-busy="true"`, polite status announcements (open and settle without moving focus), settlement cleanup, supersede cancellation/retargeting, full-page error fallback, and `prefers-reduced-motion` behaviour SHALL remain active across all search-results transitions. | `reading/R61` (preserved), `reading/R62` (modified), `reading/R86` (modified) |

### Key Entities

- **Results layout shell** — Two-region container on `[data-home="results"]` (and mirrored in `#pvPh-results`) pairing the centred left/main search column (`.search-home` + `.search-results`) with the right-side control column.
- **Corpus filter control** — Starter control in the right-side column filtering visible search results across `all`, `bible`, `songs`, and `tatib`.
- **Search results placeholder (`#pvPh-results`)** — Stage placeholder element rendered inside `.stage` during pending non-empty `/search?q=...` navigations, mirroring the two-region layout, interactive top bar, and pure results skeleton.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | On `[data-home="results"]` at desktop (`1440×900`), `.search-home__form` and `.search-results` shift left and centre within `1px` of the horizontal midpoint of the main region beside the right-side control column, while `.search-home__input` top stays `46px` (`82px` at `390×844`) and empty landing (`/`) stays full-stage centred within `1px` (`reading/R15`). | Playwright E2E bounding-box measurements on `/` and `/search?q=...`. |
| SC-002 | Selecting Bible, Songs, or Services in the right-side filter control shows only results from that corpus (and All restores all matching groups), with zero horizontal document overflow across desktop and phone viewports. | Playwright E2E + Django view tests across matching and zero-match corpora. |
| SC-003 | On pending `/search?q=<query>`, `#pvPh-results` matches settled `[data-home="results"]` (`.search-home__input`, `.search-results`, and right-side control column) within `1px` `x`/`y` offset (`width` modulo `3px` phone stage scrollbar) across `landing`, `results`, and `reading` origins, with `Results for “<query>”` and zero `"Yohanes 3:16"`, `"Passage"`, `"Song"`, or `"Show more"` text. | Playwright E2E bounding-box and DOM comparison before and after settlement. |
| SC-004 | All full search-results transitions (form submit, `#railSearch` saved query, in-place refresh, and Back/Forward history traversal) display `#pvPh-results` seeded with the target query (never `#pvPh-bible`); activating `.result-more` keeps results visible with the 3px `.pv-stagebar` and locked `.result-more`. | Playwright E2E across all search-results entry paths and `"Show more"`. |
| SC-005 | Queries with HTML characters (`< > " &`) are never parsed as HTML in `#pvPh-results`, mid-load search-bar edit/clear/resubmit supersedes cleanly, settlement/error/reduced-motion behave per `reading/R61`, and `reading/R15` landing tests remain green. | Playwright E2E pending-lifecycle, XSS, and `test_home_search_center` assertions. |

## UI/UX

Measured from the updated static preview (`specs/303-search-results-placeholder/preview/index.html`, verified across 50/50 headless Chrome assertions in `probe.mjs`):

- **Layout / position**: On `[data-home="results"][data-read="off"]` and inside `#pvPh-results`, `.search-region` (`display: block; width: 100%; container-type: inline-size`) wraps `.search-layout` (`display: grid; grid-template-columns: minmax(0, 1fr) 240px; gap: 32px; align-items: start`). At `1440×900` (`stageCw: 1357px`, `stageX: 80px`, `padding: 40px 64px`), `.search-layout` sits at `x=144px, y=40px, w=1229px`; `.search-main` (`w=957px`, horizontal midpoint `622.5px`) shifts the search bar and results `136px` left of stage centre (`758.5px`) beside sticky `.search-aside` (`x=1133px, y=40px, w=240px`, card top `y=46px`). Inside `.search-main`, `.search-home__input` sits at `x=317.5px, y=46px` (`w=610px, h=56px`, midpoint `622.5px`) and `.search-results` sits at `x=277.5px, y=128px` (`w=690px`, midpoint `622.5px`). When scrolling down (`scrollY=120px` desktop), `.search-home` pins at `top: 0` (`y=0, input.y=6px`) and `.search-results__bar` pins below it at `top: 88px` (`y=88px`) over `--canvas`. On `landing` and `reading` routes (including `#pvPh-search-home`, where logo + input remain centred at `y=450px` desktop / `y=422px` phone), `.search-region`, `.search-layout`, and `.search-main` resolve to `display: contents` and `.search-aside` is `display: none`.
- **Size / spacing**: `.search-home` `h=88px` (`padding: 6px 0 26px`), `.field-clear` `26×26px`, `.search-home__submit` `44×44px`, `.search-home__input` `padding: 0 92px 0 22px`; `.search-results` `max-width: 690px`, `padding-bottom: 48px`; `.search-aside` `padding-top: 6px`, `.search-aside__card` `240×220px` (`padding: 16px`, `border-radius: 12px`), `.search-aside__opt` `min-height: 36px`, `padding: 6px 10px`, `gap: 4px`. `#pvPh-results` pure skeleton bars (desktop): group heading `112×18px` (`80×18px` secondary), group count `58×12px`, aside option count `24×12px`, result title `331.19×16px` (`48%`, plus `60%`/`42%` variants), meta `193.19×10px`, excerpt lines `607.19×12px` and `510.59×11px`.
- **Colour / typography**: Resolved tokens (`tokens.css`) — dark: canvas `#14130F`, ink `#F5F3EE`, head-ink `#9C9A91`, divider `#3A362F`, active-bg `#7C9CF0`, active-ink `#0D1838`, focus `#7C9CF0`, selected-filter bg `#393F4F`, skeleton bar `#3A362F` at `opacity: 0.55`; light: canvas `#F7F5F1`, ink `#1F1F1D`, head-ink `#646357`, divider `#D9D6CD`, active-bg `#1C5C3C`, active-ink `#FFFFFF`, focus `#1C5C3C`, selected-filter bg `#B9D7C9`, skeleton bar `#D9D6CD` at `opacity: 0.55`. Intro `14px`, aside heading `12px / 650` uppercase (`0.07em` tracking), filter option `14px / 500` (`620` active, tabular-nums `12px` count), narrow trigger `12px / 600`.
- **States**: `hover` (`--icon-hover-bg` on unselected options, `--focus` border on narrow pill trigger) · `focus` (`2px solid var(--focus)`, `outline-offset: 2px` via `:focus-visible`) · `active` (`--row-press-wash` inset, `[aria-pressed="true"]` uses `--sidebar-selected-bg` in aside / `--active-bg` in sheet) · `disabled` (`#pvPh-results` sets `pointer-events: none` on `.search-results` and `.search-aside` / disabled filter buttons with `opacity: 0.52`; `"Show more"` pending keeps results + aside visible and sets `aria-disabled="true"`, `.gkps-pending-item`, `opacity: 0.58`) · `empty` (clearing query hides `.field-clear`; empty-match filter displays scoped empty message with reset) · `error` (full-page error fallback / inline retry preserve selected filter) · `loading` (`stage[aria-busy="true"]` with 3px `.pv-stagebar` at stage top + `#pvPh-results` interactive top search bar matching settled boxes within `1px` modulo 3px scrollbar delta across `landing`/`results`/`reading` origins) · `responsive` (bottom `<dialog class="search-sheet">` on container `≤820px`).
- **Motion**: Indeterminate `.pv-stagebar::before` sweeps across `.stage` in `1.05s cubic-bezier(.4, 0, .6, 1)`; `prefers-reduced-motion: reduce` stops the sweep animation while keeping the 3px bar, `#pvPh-results` skeleton, and filter controls visible.
- **Responsive**: Container query `@container (max-width: 820px)` on `.search-region` (verified at `960×900` laptop with `.search-region = 781px` and `390×844` phone with `.stage` `18px` padding) collapses `.search-layout` to `minmax(0, 1fr)`, hides `.search-aside` (`display: none`), and turns `.search-results__bar` into a flex row (`h=30px` on phone) pairing `.search-results__intro` (`x=18, y=168.5, w=110.25, h=21`) with Option 3 `.search-filter__trigger` (`"Filter: All"`, `x=276.61, y=164, w=92.39, h=30`). On `390×844`, `.search-home__input` stays at `x=18, y=82, w=351, h=56` and `.search-results` stays at `x=18, y=164, w=351` (`reading/R15` offsets preserved; `354px` when non-overflowing `#pvPh-results` omits the `3px` stage scrollbar), scrolling `.stage` (`scrollTop=200px`) keeps `.search-home` (`y=76px, input.y=82px`), `.search-results__bar` (`y=164px`), and `.search-filter__trigger` (`y=164px`) pinned below `.topbar` (`58px`), and tapping `.search-filter__trigger` opens `<dialog class="search-sheet">` (`max-width: min(420px, 100vw)`, options `min-height: 44px`).

## Assumptions

- Empty or whitespace-only queries submitted from `#globalSearch` continue navigating to `/` (search landing) with `#pvPh-search-home` and no right-side control column.
- Server-side `search_lib.search_page()` matching, token grammar, and ranking rules (`specs/104`, `specs/105`) are unchanged; filtering operates over those matched results.

## Clarifications

### Session 2026-12-16 (initial placeholder scope — preserved where non-conflicting)

- Q: What should the results area below the top search bar show while search results are loading? → A: Keep `"Results for “<query>”"` plus pure skeleton groups (grey bars for group headings, counts, and result title/meta/excerpt rows — drop the hardcoded `"Yohanes 3:16"` sample and `"Passage"`/`"Song"`/`"Show more"` labels).
- Q: While search results are loading, should the top search bar be an inert read-only placeholder or stay interactive? → A: Interactive while loading (keep the search field editable and submittable mid-load so submitting a new query cancels the in-flight search).
- Q: When clicking "Show more" on an open search-results page, what pending feedback should appear? → A: Keep the already-loaded results visible — show only the 3px stage top bar and lock the `"Show more"` link until the expanded list arrives.

### Session 2026-12-16 (Gate 1 re-entry — right-side filter & shifted layout)

- Q: How should the right-side corpus filter control be presented? → A: Single-select list/pills with counts: `All`, `Alkitab`, `Kidung`, `Tata Ibadah` (one at a time, matching existing search group names).
- Q: How should the active corpus filter persist across clicks, reloads, Back/Forward, and new searches? → A: URL query parameter (`?q=kasih&type=bible`) fetched in-place: Back/Forward, reload, and `#railSearch` restore the filter, and submitting a new query keeps the active filter.
- Q: When the viewport is too narrow for two side-by-side columns (phone `≤720px` or desktop with sidebars open), where should the corpus filter control appear? → A: Option 3 — compact `"Filter: <active>"` button beside `"Results for …"` that opens a bottom sheet with counts when tapped.
- Q: While search results are loading (`#pvPh-results`), what should the right-side filter control (and narrow Filter button) show? → A: Show the filter card and labels (`All`, `Alkitab`, `Kidung`, `Tata Ibadah`) with grey skeleton bars for the unknown counts, inert until results arrive.
