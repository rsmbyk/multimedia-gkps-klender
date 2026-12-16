# Research: Prevent false-positive stale-page invalidation

**Spec**: [spec.md](spec.md)
**Unknowns remaining**: 0

## D001 — Live connected `#read` lookup and unconditional 10 s page interval

- **Decision**: Start the 10 s `pollPage` interval unconditionally at boot in `static/web/freshness.js` and resolve `#read` dynamically (`liveRead()` checking `document.getElementById('read')` with `.isConnected`) on every poll tick, on `shell:page`, on `editor:saved`, on `freshness:write`/`freshness:baseline`, and on `pageshow`.
- **Rationale**: Caching `#read` once at boot caused cross-kind in-page navigations (`/` -> service, Bible -> song, service -> song, or `#freshnessBadge` Reload) to leave `freshness.js` holding a detached DOM node (`!read.isConnected`) with a frozen `data-page-version` baseline, while booting on a page without `data-page-version` prevented `setInterval(pollPage, POLL_MS)` from starting at all. Resolving the connected `#read` live eliminates stale DOM closures across every navigation transition.
- **Alternatives considered**: Re-binding listeners on `shell:page` inside `applyPage()` or mutating the existing `#read` element in place across all stage kinds. Rejected because cross-kind swaps intentionally replace `#read`, and live lookup in `freshness.js` requires zero coupling to `applyPage()` DOM replacement mechanics.
- **Provenance**: research (`static/web/freshness.js`, `static/web/reading.js`)

## D002 — Stage-swap stale reset matrix on `shell:page`

- **Decision**: Clear `document.documentElement.dataset.pageStale` and hide `#freshnessBadge` on any stage-swapping `shell:page` navigation (`refresh`, `service`, `song`, `chapter`, `result`, `more`, `search`, `results`, `media-library`, and defensively `tatib`/`template`), while keeping invalidated state intact on list-only swaps (`rail`, `mode`, `sync`, `bible-book`, `lists`).
- **Rationale**: `freshness.js` previously cleared `data-page-stale` only when `event.detail.kind === 'refresh'`, leaving an invalidated badge and `[data-page-stale="true"] #read button` disabled styling stuck when navigating to another page in the shell, whereas list-only sidebar refreshes do not replace `#read` and must continue warning the operator (`reading/R74`).
- **Alternatives considered**: Clearing stale state on all `shell:page` events regardless of `kind`. Rejected because clicking another rail section or reloading sidebar lists keeps the invalidated service/song open on stage and would hide the warning prematurely.
- **Provenance**: research (`static/web/reading.js` `STAGE_KINDS`, `static/web/freshness.js`)

## D003 — Monotonic generation fence, `editor:saved` refresh gate, and finite-version validation

- **Decision**: Track a monotonically increasing `pageGeneration` counter and in-flight refresh/write counters (`pendingRefreshes`, `pendingWrites`) in `static/web/freshness.js`. Advance `pageGeneration` on every stage-swapping `shell:page`, every same-page `editor:saved` completion, and every `freshness:baseline` update; track `event.detail.viewUpdate` via `trackRefresh(promise)` so polls pause while a save refresh is in flight; record `pollGeneration` + polled `(kind, id, baseline)` at request start and reject responses whose `kind`/`id`/`baseline`/`generation` no longer match the live `#read` and current `pageGeneration`, as well as any HTTP non-2xx error or payload without `typeof data.version === 'number' && Number.isFinite(data.version)`. Guard `pollInFlight` with a `finally` release so overlapping slow ticks do not stack.
- **Rationale**: Slow `/freshness/page/` requests overlapping navigation or own-save refreshes otherwise compare yesterday's response against today's baseline (or vice versa), and missing/null `version` fields previously failed `data.version !== baseline` and falsely locked the page. `reading.js` registers its `editor:saved` listener before `freshness.js` per `base.html` script order and attaches `event.detail.viewUpdate` synchronously, allowing `freshness.js` to await that exact promise without altering editor save flows.
- **Alternatives considered**: `AbortController` alone without a generation token. Rejected because abort timing relative to microtask resolution cannot prevent responses resolved right as navigation commits, and combining finite-number validation + tuple match + generation fencing handles both races and malformed JSON uniformly.
- **Provenance**: research (`static/web/freshness.js`, `static/web/reading.js`, `multimedia/web/templates/reading/base.html`)

## D004 — Server version return and client baseline sync for entry and verse reorders

- **Decision**: Return `'version': locked_service.version` from `POST /editor/entry/reorder/` (`entry_reorder` in `multimedia/web/reading/views.py`) and `'version': song.version` from `POST /editor/verse/reorder/` (`verse_reorder` in `multimedia/web/reading/verses.py`). Wrap both client reorder POSTs (`static/web/reorder.js`, `static/web/songs_verse.js`) in a shared write-fence pattern dispatching `freshness:write` (`{pending: true}` before fetch, `{pending: false}` in `finally`) and `freshness:baseline` (`{kind, id, version}`) on success so `freshness.js` updates the matching live `#read.dataset.pageVersion` and advances `pageGeneration`.
- **Rationale**: Both reorder endpoints mutate row order and increment parent `version` in place without triggering a full `shell:page` swap (`entry_reorder` bumps `locked_service` via `bumps_parent` when order changes; `verse_reorder` bumps `song` and referencing services via `version_guard`). Without syncing `#read.dataset.pageVersion` and fencing in-flight writes, the next poll (or a tick firing mid-POST) compares the new server version against the pre-reorder client baseline and triggers false invalidation. Using `freshness:write`/`freshness:baseline` DOM events keeps `reorder.js` and `songs_verse.js` loosely coupled to `freshness.js`.
- **Alternatives considered**: Firing `editor:saved` after every reorder to force a full stage reload. Rejected because dragging/keyboard reordering deliberately preserves row focus and drag-drop DOM stability without stage replacement.
- **Provenance**: research (`multimedia/web/reading/views.py`, `multimedia/web/reading/verses.py`, `static/web/reorder.js`, `static/web/songs_verse.js`)

## D005 — HTTP cache directives (`no-store`) without altering `PrivateHtmlCacheMiddleware`

- **Decision**: Add `cache: 'no-store'` to the `fetch()` options inside `fromServer()` in `static/web/reading.js`, and return `Cache-Control: no-store` from all four freshness views (`freshness_page`, `freshness_songbooks`, `freshness_songs`, `freshness_services`) in `multimedia/web/reading/views.py` via a shared `_freshness_json(payload, status=200)` helper. Keep `PrivateHtmlCacheMiddleware` unchanged.
- **Rationale**: `fromServer()` handles in-page reading navigations, save refreshes, and `#freshnessBadge` Reloads; omitting `cache: 'no-store'` allows the browser HTTP cache to serve stale HTML carrying an older `data-page-version` while `/freshness/page/` (which already fetches with `cache: 'no-store'`) returns the newer version. Explicit `Cache-Control: no-store` on freshness endpoints guarantees proxies and browsers never cache `{version}` or `{fingerprint}` responses (or transient 404s) without changing HTML caching tested by `ReadingPositionTests`.
- **Alternatives considered**: Modifying `PrivateHtmlCacheMiddleware` to set `no-store` globally on HTML responses. Rejected because `ReadingPositionTests` and `reading/R73` rely on its existing `private, max-age=0, must-revalidate` Vercel header behaviour.
- **Provenance**: research (`static/web/reading.js`, `multimedia/web/reading/views.py`, `multimedia/web/reading/middleware.py`)

## D006 — Silent in-place refresh on `pageshow` bfcache restoration

- **Decision**: Listen for `window.addEventListener('pageshow', ...)` in `static/web/freshness.js`; when `event.persisted === true` and the live connected `#read` represents a version-tracked page (`service`, `template`, or `song`), clear any visible stale state, advance `pageGeneration`, and trigger an in-place quiet refresh via `window.gkpsNavigate(window.location.pathname + window.location.search, { kind: 'refresh', quiet: true })` (wrapped in `trackRefresh(...)`, falling back to `window.location.reload()` if `window.gkpsNavigate` is absent) so no pre-restore version mismatch raises `#freshnessBadge`.
- **Rationale**: Browsers restoring a page from back/forward cache resurrect stale DOM (`data-page-version`) and paused JS timers from when the operator left; comparing that snapshot against `/freshness/page/` immediately pops `"This page was edited elsewhere."` even if the page was only reopened via Back/Forward by the same operator. A silent in-place refresh lands directly on current server content and version.
- **Alternatives considered**: Running `pollPage()` immediately on `pageshow` and showing `"This page was edited elsewhere."` if edited while away. Rejected by Clarification Q1 in favour of seamless quiet refresh to current content.
- **Provenance**: owner decision; research inconclusive (`spec.md` §Clarifications Q1)

## D007 — Distinct `template` freshness kind for service template pages

- **Decision**: Extend `TatibView.get_context_data` in `multimedia/web/reading/views.py` to emit `'read_page_kind': 'template' if service.kind == TataIbadahKind.TEMPLATE else 'service'` (leaving `'read_kind': 'tatib'` untouched), render `data-page-kind="{{ read_page_kind|default:read_kind }}"` on `#read` in `multimedia/web/templates/reading/base.html`, and accept `kind == 'template'` (`TataIbadahKind.TEMPLATE`) alongside `kind == 'service'` (`TataIbadahKind.SERVICE`) and `kind == 'song'` (`Song`) in `freshness_page()`.
- **Rationale**: Template detail routes (`/tatib/<template_id>/`) render through `TatibView` and previously emitted `data-page-kind="tatib"`, which `freshness.js` mapped to `kind=service` and polled into HTTP 404 every 10 s. Separating `data-page-kind` (`service` vs `template`) from visual/shell `data-kind="tatib"` preserves all existing CSS and shell navigation selectors while eliminating 404 noise and enabling accurate external-edit detection on templates (`test_pending_consistency.py` already expects `bible` on Bible pages and no test asserts `data-page-kind="tatib"`).
- **Alternatives considered**: Suppressing polling on templates (`data-page-version=""`). Rejected by Clarification Q2 because multi-session template edits should still detect staleness cleanly.
- **Provenance**: owner decision; research inconclusive (`spec.md` §Clarifications Q2, `multimedia/web/reading/views.py`, `multimedia/web/templates/reading/base.html`)

## D008 — Cross-section same-tab song-edit stage synchronization

- **Decision**: In `static/web/reading.js`, when `editor:saved` fires with `kind === 'song'` while a service or template (`read.dataset.pageKind === 'service' || 'template' || 'tatib'`) is open on stage and the active sidebar is another section (e.g. `songs`), include a `refreshStageOnly(targetUrl)` call in the `event.detail.viewUpdate` promise chain alongside the sidebar list refresh. `refreshStageOnly(targetUrl)` fetches `fromServer(targetUrl)` (`cache: 'no-store'`), reconciles/replaces only the reading stage (`#read` and stage header) without touching the active Kidung sidebar lists (`#panelBody`, `#chList`) or rail selection, and dispatches `shell:page` with `{url: targetUrl, kind: 'refresh', preserveSidebar: true}`.
- **Rationale**: Editing or deleting a song from the Kidung sidebar bumps `version` on both `Song` and every referencing `TataIbadah`, yet `reading.js` previously refreshed only the sidebar list when `stageSection() !== activeSection`. Without `refreshStageOnly()`, the open service stage stays on old song lyrics and triggers `"This page was edited elsewhere."` on the next poll; combining `refreshStageOnly()` into `event.detail.viewUpdate` also engages `freshness.js`'s poll gate (`trackRefresh`) automatically.
- **Alternatives considered**: Leaving the service stage untouched and patching `#read.dataset.pageVersion` silently, or navigating the sidebar back to Tata Ibadah. Rejected by Clarification Q3 because visible song content on stage would go stale while disrupting the Kidung sidebar would lose the user's browsing context.
- **Alternatives note**: Reusing `fromServer()` + focused stage replacement avoids duplicating fetch/HTML parsing logic while leaving sidebar-only listeners (`list-nav.js`, rail indicators) stable (`preserveSidebar: true`).
- **Provenance**: owner decision; research inconclusive (`spec.md` §Clarifications Q3, `static/web/reading.js`)

## D009 — Verification strategy (Django + Node JS unit suite + Playwright E2E)

- **Decision**: Verify server endpoints, version returns, `Cache-Control: no-store`, `template` polling, and `PrivateHtmlCacheMiddleware` parity in Django `TestCase` (`multimedia/web/tests.py`, `multimedia/web/reading/test_verses.py`, `multimedia/web/test_reading_position.py`); verify client state machine logic (`freshness.js`, `reading.js` `fromServer`/cross-section save, `reorder.js`, `songs_verse.js`) via a deterministic Node.js (`vm`) harness wrapped in a Django `SimpleTestCase` (`tests/test_freshness_js.py`); and cover full browser workflows in `tests/e2e/test_live_reading_freshness.py` guarded with `@tag('e2e')` and `@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')` matching `tests/e2e/test_sidebar_save_freshness.py`.
- **Rationale**: The Windows development host has Python 3.11 and Node.js v24.18.0 available for immediate TDD execution, whereas Python `playwright` is not installed locally and runs in Playwright CI (`@tag('e2e')`). Running real production JS modules inside Node's `vm` gives genuine fast red-green execution of race timing, `pageshow`, `shell:page`, `editor:saved`, and reorder baseline sync alongside full E2E scenarios for CI.
- **Alternatives considered**: Leaving JS behaviour unexecuted until CI Playwright runs. Rejected under classicist TDD (`C-SDD-TDD`) because unit-level race conditions, finite-number checks, and generation fencing must be executed locally before Claiming Done.
- **Provenance**: research (`tests/e2e/test_sidebar_save_freshness.py`, `tests/test_ci_test_selection.py`, local environment check)

## Open

None — all design unknowns resolved.
