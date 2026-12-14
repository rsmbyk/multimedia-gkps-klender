# Research — spec 295: one placeholder per destination

## D1 — One resolver, one choke point

- **Decision**: Add a single resolution step in `navigate()` (`static/web/reading.js` ~1866) that turns the request `kind` and `source` into the destination kind and seed before `sectionsFor()`, `seedFrom()` and `placeholderFor()` run. The resolver maps:
  - `kind === 'refresh'` → the current page’s kind and seed, read from the current `#read` content and the URL (bible chapter → `chapter`/book+number; song → `song`/title+eyebrow; service → `service`/name; search → `results`/query; media → `media-library`).
  - `kind === 'result'` → the result row’s own `data-kind`: `songs` → `song`, `tatib` → `service`, `bible`/`passage` → `chapter`, with the seed from `.result-row__title`/`.result-row__meta` and the URL when a part is unknown.
  - Existing kinds (`rail`, `chapter`, `song`, `service`, `results`, `search`, `more`, `media-library`) keep their current resolution.
- **Rationale**: `navigate()` is already the single choke point R61 mandates; `seedFrom()`/`placeholderFor()` already own the anatomy. The bug is not missing anatomy but the wrong kind/seed reaching it. A resolver at the choke point prevents a new per-call-site special case.
- **Alternatives considered**: (a) Patch each call site (refresh in `freshness.js`, result rows in `bindStageExtras`, media direct in `media-library.js`) — rejected: five places can drift and the same destination can still resolve differently. (b) Make `placeholderFor` guess from the URL — rejected: it would duplicate route logic and still need the seed; the resolver keeps kind and seed together.
- **Provenance**: research — `reading.js:1552-1626` (`STAGE_KINDS`, `seedFrom`), `reading.js:1627-1760` (`placeholderFor`), `reading.js:1866-1885` (`navigate` choke point), `reading.js:2344-2376` (`.result-row` binding), `reading.js:2469-2493` (`openSearch`/rail media), `reading.js:2535-2584` (save refresh).

## D2 — Search results carry their own kind and seed

- **Decision**: The `.result-row` binding passes the row’s `data-kind` and a seed built from the row: `songs` → `song` with `.result-row__title` as name and `.result-row__meta` as the eyebrow fallback; `tatib` → `service` with the title as name and “Tata Ibadah” as eyebrow; `bible`/`passage` → `chapter` with the book/chapter parsed from the title/URL, falling back to the row title as the name and the verse as the eyebrow. The row’s `href` is unchanged.
- **Rationale**: The search endpoint already returns the kind and the display title/meta; the page can use them without a new endpoint. A song row’s meta is the songbook/number (“Buku Ende HKBP”, “HAL 130”), which is the eyebrow; a bible row’s meta is the translation, so the chapter seed comes from the reference in the title/URL.
- **Alternatives considered**: (a) Always use the generic bible placeholder for search results — rejected: it is the reported bug. (b) Fetch the destination page before showing the placeholder — rejected: it delays the pending state and defeats the in-page navigation.
- **Provenance**: research — `reading.js:2344-2376`, `probe` of `/search?q=Jahowa` and `/search?q=Persembahan` (rows: `data-kind="songs"` title/meta, `data-kind="bible"` title/meta).

## D3 — In-place refresh resolves the open page, not a generic Bible page

- **Decision**: For `kind === 'refresh'`, read the current `#read` (`data-page-kind`, `readEyebrow`, `readName`, `readNo`, `#readEyebrow`) and the current URL. A song page resolves to `song` with the current name/eyebrow; a chapter page to `chapter` with the current book/number; a service page to `service`; a results page to `results` with the current query; the Media Library to `media-library`. The refresh keeps `sectionsFor('stage')` (and the page’s list regions if the arriving page includes them) and shows the matching placeholder.
- **Rationale**: The refresh is a re-read of the same destination; the current page is the only authoritative seed. `lastSearchSnapshot()` already supplies the search query; the `#read` elements supply the page title/number. No new endpoint.
- **Alternatives considered**: (a) Use the URL alone — rejected: `/bible/1/1/` does not carry the translation/book display name in a stable way, and `/songs/1823/` needs the song title; the `#read` DOM is the live seed. (b) Always show a bible placeholder for refresh — rejected: the bug.
- **Provenance**: research — `reading.js:2469-2493` (`lastSearchSnapshot`), `#read` attributes from the song page probe (`data-page-kind="song" data-page-id="1"`; bible page `data-page-kind="bible"`, `readName`/`readNo`), `freshness.js` badge reload path.

## D4 — Direct Media Library open uses the same file-row skeleton as the rail

- **Decision**: The `media_library.html` template renders three skeleton `.media-library__file` rows with `data-skeleton="true"` and no data/actions; `#mediaResultCount` reads “Loading files…” until `media-library.js` resolves. `render()` removes `[data-skeleton]` rows before reconciling, so the first real render is `firstPaint` for the new list and the skeletons never survive. The rail placeholder (`placeholderFor('media-library')`) already has three file rows; the direct page then matches its anatomy (icon/title/meta/unused/cloud), not the empty spinner.
- **Rationale**: The server renders the page before the companion’s status/files/references arrive; the template is the only place that can show the skeleton on the first paint. The reconciler must treat skeletons as transient, or it will leave them beside real rows (its cleanup keys by `data-sha`/bucket, not by unknown divs).
- **Alternatives considered**: (a) Seed skeletons in JS `init()` only — rejected: a first paint before the script shows the empty list; the template closes that gap. (b) Change the rail placeholder to the empty spinner — rejected: the rail is a user click with a known destination; three file rows is the agreed shape.
- **Provenance**: research — `media_library.html:17` (`#mediaFileList` empty), `media-library.js:532-542` (init empty state), `media-library.js:258-343` (`render()` reconciler and `firstPaint`), `reading.js:1673-1720` (media placeholder).

**Unknowns remaining: 0.** No question remains that research cannot decide; the two owner decisions are recorded in spec.md §Clarifications.