# Feature Specification: one placeholder per destination, however it is requested

**Slice**: `specs/295-consistent-placeholders`
**Branch**: `feat/295-consistent-placeholders`
**Created**: 2026-12-14
**Status**: Draft
**Input**: ITEM-317 — each view/page/list shows a different placeholder when it is loaded through different methods (refresh, sidebar, list reload, search-result click, direct load).
**Demand**: ITEM-317 (card opened 2026-12-14)
**Capability**: `reading/R61` (modified), `reading/R62` (modified); `new: reading/R86` — one placeholder per destination, independent of the request method.

**Clarification (owner, 2026-12-14)**: “refreshing the page” means the same list/page reloaded in place, not a full browser reload; save-triggered updates stay placeholder-free (spec 293).

## Scope

### In scope

- The reading stage placeholder for a chapter, song, service, search-result set and the Media Library, when the same destination is requested by a sidebar/rail click, an in-place refresh, or a search-result click.
- The Media Library file list on a direct open versus the rail placeholder, so both show the same file-row skeleton.
- The rule that a destination’s placeholder is chosen from the destination and its known seed — never from the request method.

### Out of scope

- A full browser reload (F5) or any first-document load: the server-rendered page is the real page and is not given an app placeholder.
- A save-triggered refresh (spec 293): it stays quiet — no lock, bar, `aria-busy`, placeholder or announcement — because the row updates in place.
- The sidebar list bars themselves: their 3px top-edge bar is the list’s existing pending state and stays; this slice changes the stage placeholder and the Media Library file list, and makes the rule explicit so no method can bypass it.
- Endpoints, schemas, permissions, navigation destinations, and the save/update behaviour from spec 293.

## User Scenarios & Testing

### US1 — A chapter page shows the same placeholder from a sidebar click and an in-place refresh (P1)

**Why this priority**: the owner sees “Kejadian 1” when clicking a chapter, then a generic “Loading…” five-verse skeleton when refreshing the same page; the page is identical, the feedback is not.

**Independent Test**: open `/bible/1/1/`, click a different chapter, then refresh the original chapter in place; compare the two pending states.

**Acceptance scenarios**

1. **Given** `/bible/1/1/` is open **When** the operator clicks `/bible/1/2/` from the sidebar **Then** the stage placeholder is the chapter anatomy, seeded “Kejadian 2”.
2. **Given** `/bible/1/2/` is open **When** the operator refreshes it in place **Then** the stage placeholder is the same chapter anatomy, seeded “Kejadian 2”, not “Loading…” with no title.
3. **Given** either pending state **When** the page arrives **Then** the placeholder is replaced by the real chapter and no lock, bar or `aria-busy` remains.

### US2 — A song or service opened from search results uses its own placeholder (P1)

**Why this priority**: a song from search results currently shows a Bible five-verse skeleton; a service shows the same, so the operator cannot tell what is loading until it arrives.

**Independent Test**: search for a song and a service, click each result with a delayed response, and read the pending placeholder.

**Acceptance scenarios**

1. **Given** a search result row for a song **When** it is clicked **Then** the stage placeholder is the song anatomy, seeded with the song title and its book/eyebrow, not a Bible skeleton.
2. **Given** a search result row for a service **When** it is clicked **Then** the stage placeholder is the Tata Ibadah entry anatomy, seeded with the service name, not a Bible skeleton.
3. **Given** a search result row for a passage **When** it is clicked **Then** the stage placeholder is the chapter/passage anatomy, seeded with the reference, and is not changed by the fact that it came from search.
4. **Given** the same song opened from the song list **When** its placeholder is compared with the search-result placeholder **Then** the anatomy, seed and offsets are identical.

### US3 — An in-place refresh of a list page shows the same placeholder as the click that opened it (P1)

**Why this priority**: a refresh is a request method like a click; it must not fall back to a generic placeholder.

**Independent Test**: open `/bible/`, `/songs/`, `/tatib/` or `/media-library/`, then refresh the same page in place with a delayed response.

**Acceptance scenarios**

1. **Given** a list page is open **When** it is refreshed in place **Then** every region that refreshes shows its own placeholder — the list bar plus the stage placeholder if the stage is included — using the same anatomy and seed as the original click.
2. **Given** a refresh that writes both the stage and a list **When** it is pending **Then** both placeholders are visible and clear together on arrival.
3. **Given** a refresh of a list-only page **When** it is pending **Then** the stage is untouched and the list shows the same placeholder as the sidebar/rail click that opened it.

### US4 — The Media Library file list has one loading shape on open and from the rail (P1)

**Why this priority**: a direct open shows an empty-state spinner and “Loading files on this computer…”, while the rail placeholder shows three file-row skeletons; the same list looks different.

**Independent Test**: open `/media-library/` directly and click the Media Library rail tile with delayed responses; compare the file list.

**Acceptance scenarios**

1. **Given** `/media-library/` opens directly **When** the companion status/files and references are pending **Then** the file list shows three skeleton file rows with the same icon, title, meta, unused and action anatomy as the rail placeholder, and the count reads “Loading files…”.
2. **Given** the Media Library rail tile is clicked **When** it is pending **Then** the stage placeholder and the file list use the same three-row skeleton anatomy.
3. **Given** either state arrives **Then** the real rows replace the skeletons and the spinner/loading text is gone.

### US5 — The rule holds across methods, failures and supersede (P2)

**Why this priority**: the fix must not become a new set of exceptions.

**Independent Test**: replay each destination through sidebar, rail, refresh and search-result clicks; fail and supersede one fetch.

**Acceptance scenarios**

1. **Given** a fetch fails and falls back to a full page **When** it returns **Then** the pending state remains until unload, as today.
2. **Given** a second fetch starts while one is pending **Then** the first is cancelled and unlocked unless it writes the stage and the new one does not; the pending state retargets to the new destination with the new seed.
3. **Given** a response that arrives in the same frame **Then** the pending state may be skipped without leaving residue.
4. **Given** reduced motion **Then** the bar does not sweep while the lock, `aria-busy`, skeleton and seed text remain.

### Edge Cases

- **When** the open page is a search-result set **When** it is refreshed **Then** the placeholder is the results anatomy with the same query, not a Bible skeleton.
- **When** the open page is the Media Library **When** it is refreshed **Then** the file list and the stage placeholder use the same skeleton rows.
- **When** a result row has no seedable title/number **Then** the placeholder uses the destination anatomy and “Loading…” only for the unknown part, never the wrong anatomy.
- **When** a list-only fetch is superseded by a stage fetch **Then** the list bar clears and the stage placeholder appears; the reverse leaves the stage untouched.
- **When** the viewport is ≤720px **Then** the placeholder keeps the real page’s own offsets and row heights.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | A destination’s pending placeholder SHALL be selected from the destination kind and its known seed, never from the request method. | `new: reading/R86` |
| FR-002 | A chapter page SHALL use the chapter anatomy and seed the book name and chapter number from the destination/sidebar; a song page the song anatomy with title and eyebrow; a service page the Tata Ibadah anatomy with the service name. | `reading/R61` (modified) |
| FR-003 | An in-place refresh of an open chapter/song/service page SHALL resolve that page’s kind and seed from the current `#read` content and URL, so its placeholder matches the click that opened it. | `new: reading/R86` |
| FR-004 | An in-place refresh of an open search-result set SHALL use the results anatomy with the same query; a refresh of the Media Library SHALL use the Media Library anatomy. | `new: reading/R86` |
| FR-005 | A search-result click SHALL pass the row’s own kind and seed: a song row → song anatomy/seed, a service row → Tata Ibadah anatomy/seed, a passage row → chapter/passage anatomy/seed. | `reading/R61` (modified) |
| FR-006 | A list-only fetch SHALL leave the stage untouched and show its existing list bar; a fetch that writes the stage SHALL show the stage placeholder. A refresh that writes both SHALL show both. | `reading/R61` (modified) |
| FR-007 | A save-triggered refresh SHALL remain quiet: no lock, bar, `aria-busy`, placeholder or announcement. | `reading/R61` (modified; spec 293) |
| FR-008 | A direct Media Library open SHALL render three skeleton file rows with the real `.media-library__file` anatomy and “Loading files…” until status/files/references resolve, then render once with the skeletons replaced. | `reading/R62` (modified) |
| FR-009 | On settlement, failure and supersede the lock, bar, `aria-busy` and placeholder SHALL clear or retarget; a full-page fallback keeps the pending state until unload. | `reading/R61` (modified) |
| FR-010 | A polite status region SHALL announce opening and settlement once each without moving focus; reduced motion SHALL stop the bar sweep while keeping the pending state. | `reading/R61` (modified) |
| FR-011 | No endpoint, schema, permission, navigation-destination or save/update behaviour changes. | `new: reading/R86` |
| FR-012 | The same destination reached by any two user-initiated in-page methods SHALL produce the same placeholder classes, seed text and content offsets at a given viewport. | `new: reading/R86` |

### Key Entities

- **Destination** — the URL/page being requested: chapter, song, service, search results, or Media Library.
- **Seed** — the title, number and eyebrow already known from the sidebar, the result row or the current `#read`.
- **Stage placeholder** — a temporary `.pv-placeholder` in the reading stage carrying the destination’s own `read__head`/`read__body` or search/media-library anatomy, with bars only where content is unknown.
- **List placeholder** — the existing 3px bar at the top of the list region that a list-only fetch updates; unchanged by this slice except for the explicit rule.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | For `/bible/1/1/ → /bible/1/2/`, sidebar click and in-place refresh produce the same chapter placeholder classes, seed “Kejadian 2”, and offsets (0px difference). | Playwright probe: compare `outerHTML` classes, `.pv-ph-name/.pv-ph-no` text, and `.read` box at 1440×900 dark. |
| SC-002 | A song search-result click produces a song placeholder with the song title/eyebrow, not a Bible one; a service result produces a Tata Ibadah placeholder. | Probe: `placeholder[data-kind]` and title text; assert `articleKind` is `song`/`tatib`. |
| SC-003 | An in-place refresh of an open search-result set uses the results anatomy and the same query; a refresh of the Media Library uses the Media Library anatomy. | Probe: placeholder id/classes and query text. |
| SC-004 | A direct Media Library open and the rail click show the same three-row file skeleton anatomy; the count reads “Loading files…” until arrival. | Probe: count `.media-library__file` skeleton rows and compare row classes/box heights. |
| SC-005 | A save-triggered refresh shows no lock, bar, `aria-busy` or placeholder. | Probe after a create/edit/delete save: `aria-busy` absent, no `.pv-placeholder`, bar absent. |
| SC-006 | No pending-state residue after settlement, failure and supersede. | Probe: `aria-busy` absent, placeholder removed, bar removed, source unlocked after each replay. |
| SC-007 | The same destination through two methods has 0px offset difference at 1440×900 and ≤720px. | Probe: `.read`/placeholder box and list row heights at both widths. |
| SC-008 | Reduced motion keeps the pending state without the bar sweep. | Playwright `reduced_motion='reduce'`; sample computed animation/transform. |

## UI/UX

Preview: `specs/295-consistent-placeholders/preview/index.html` (static, built from the real reading shell and components). Measurements from `preview/probe.py` at 1440×900, dark mode, 1×; the preview control bar is preview chrome only.

- **Layout / position**: the stage placeholder `.read` starts at the same x/y as the real `.read` — x=520, y=218 at 1440×900 in the app (spec 243 v14). The 245 preview shell reduces that to x=440/y=192; every placeholder in the preview shares that box, so the method does not shift it.
- **Measured preview sizes** (1440×900, dark, 1×): chapter 449×288; song 449×325; service 449×355; Media Library 449×528; generic bible 449×279; Media Library empty state 449×605. These are the preview shell’s boxes; the app’s `.read` boxes are measured after Plan.
- **Size / spacing**: the bar is 3px high at the region’s top edge (0px offset); the placeholder is hidden behind the real page on arrival. Chapter skeleton 5 verse rows, song 3, service 3 entry rows; Media Library skeleton 3 file rows at the real row height (97px at 1440×900); search-result skeleton rows at the real row height (118.59px).
- **Colour / typography**: seed text uses the real `--head-ink`/`--ink`; bars use `--divider`/`--active-bg` at the app’s existing opacities; no new palette entry.
- **States**: idle · loading (locked source, bar, seeded or skeleton placeholder) · settled (real page) · failure (full-page fallback) · superseded (retarget) · quick response (no visible pending state) · reduced motion (no sweep).
- **Motion**: the existing 1.05s indeterminate bar sweep with `--ease-timing`; no fade or delay added, so seed/bar/placeholder start together.
- **Responsive**: at ≤720px the placeholder keeps the real page’s horizontal padding and row heights; the list bar stays at the region’s top edge.

## Assumptions

- A full browser reload is out of scope; the server-rendered first document is the real page.
- A save-triggered refresh is out of scope for pending state by spec 293’s explicit rule.
- The sidebar list bar is the list’s pending state and is not changed; the same list loaded from a sidebar, rail or refresh must show that same bar.
- The Media Library’s three skeleton rows are the agreed file-list shape, matching the rail placeholder.
- A search result row’s seed is available from its title/meta and data attributes; where a part is unknown, only that part is “Loading…”, never the wrong anatomy.
- The preview is static because the change is placeholder selection/markup; the fetch behaviour itself is verified by probes and E2E after gate 1.

## Clarifications

### Session 2026-12-14

- Q: Does “refreshing the page” include a full browser reload (F5), or only the app’s in-place refresh of the open page? → A: in-place refresh only; a full reload shows the real page immediately.
- Q: Does “reloading the list” include the automatic refresh after creating/editing/deleting an item (spec 293), or only a user-initiated refresh/reload? → A: user-initiated refresh/reload only; save-triggered updates stay placeholder-free.

## Traceability

- **Preview**: `specs/295-consistent-placeholders/preview/index.html`
- **Measurements**: `specs/295-consistent-placeholders/preview/probe.py`
- **App tests**: to be written in Plan/Checklist; none authorized by gate 1.
- **Capability**: `reading/R86` (new), `reading/R61` and `reading/R62` (modified by Fold).