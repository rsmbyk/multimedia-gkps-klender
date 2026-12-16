# Feature Specification: Prevent false-positive stale-page invalidation

**Slice**: `specs/302-stale-page-false-positives`
**Branch**: `fix/302-stale-page-false-positives`
**Created**: 2026-12-16
**Status**: Accepted
**Input**: Owner report — "can you fix why sometimes the page says that it was edited somewhere else despite it was only opened by me and i didnt even make any changes?"

## User Scenarios & Testing

### US1 — Live stage tracking and stale-state reset across in-page navigation (P1)

**Why this priority**: In-page navigation replaces `#read` when moving across sections or stage kinds (for example `/` → service/song, Bible → service, service → song, or service → `/`), yet `freshness.js` currently caches `#read` once at initial page boot and clears `data-page-stale` only when `shell:page` fires with `kind === 'refresh'`. A detached `#read` freezes the polled baseline and re-triggers the badge even after clicking Reload, while navigating away from an invalidated page leaves the badge and disabled controls stuck on the destination page.
**Independent Test**: Boot on `/` (or a Bible chapter), navigate in-page to a service, verify polling runs against the live service, simulate invalidation or switch to another song/service/search page, click Reload, and verify no detached baseline causes subsequent false invalidations and stale state resets on every stage swap while persisting on list-only swaps.

**Acceptance scenarios**

1. **Given** the shell boots on `/`, `/tatib/`, `/songs/`, or `/bible/<book>/<chapter>/` (where `#read` initially has no `data-page-version`) **When** the operator navigates in-page to a service or song page **Then** the 10 s page-version poll reads the live connected `#read` element and detects genuine external edits on that opened page.
2. **Given** a service page is open and invalidated (`data-page-stale="true"`, `#freshnessBadge` visible, buttons disabled) **When** the operator navigates in-page to another service, a song, a Bible chapter, search, or Media Library **Then** `data-page-stale` is cleared, `#freshnessBadge` is hidden, and the destination stage's controls are enabled.
3. **Given** a service page is invalidated **When** the operator switches only a sidebar list (`rail`, `mode`, `sync`, `bible-book`, or `lists`) without swapping the reading stage **Then** the invalidated state and `#freshnessBadge` remain intact on the unchanged stage.
4. **Given** a page was opened from `/` and later invalidated after an external edit **When** the operator clicks Reload on `#freshnessBadge` and the server returns the updated version **Then** the live `#read` baseline updates to the new version and subsequent 10 s polls do not re-show `"This page was edited elsewhere."`.

### US2 — In-flight poll races and malformed payloads never falsely invalidate the active page (P1)

**Why this priority**: A `/freshness/page/` request started just before an in-page navigation or own-save refresh can resolve after the stage updates and compare the old server version against the new baseline (or vice versa), falsely flagging the operator's own save or new destination as `"This page was edited elsewhere."`. In addition, non-numeric or missing `version` fields in a non-error JSON body currently fail `data.version !== baseline` and lock the page.
**Independent Test**: Delay a `/freshness/page/` response in Playwright while triggering either an in-page navigation or a same-page save refresh, or return `{}` / `{version: null}` from `/freshness/page/`, and assert the active page never becomes stale.

**Acceptance scenarios**

1. **Given** a `/freshness/page/` request is in flight for page A (or version 1) **When** the operator navigates in-page to page B (or completes an own-save `editor:saved` refresh to version 2) before that response returns **Then** the stale in-flight response is discarded and does not invalidate the current page.
2. **Given** an own-save `editor:saved` stage refresh is in flight **When** the 10 s poll interval ticks **Then** page polling is suppressed/deferred until the refresh settles so the server's incremented version cannot race the client's pre-refresh baseline.
3. **Given** `/freshness/page/` returns HTTP 200 with a missing or non-numeric `version` (for example `{}` or `{"version": null}`) **When** the poll handles the response **Then** the page ignores it and remains active without showing `#freshnessBadge`.

### US3 — Own in-place entry and verse reorders keep the page version baseline current (P1)

**Why this priority**: Entry reordering (`POST /editor/entry/reorder/`) and song verse reordering (`POST /editor/verse/reorder/`) persist changes in place without triggering a full stage swap, and both endpoints increment the parent service or song `version` in the database while leaving `#read.dataset.pageVersion` untouched — causing the very next 10 s poll to falsely tell the single operator `"This page was edited elsewhere."`.
**Independent Test**: Open a service (or song) in Playwright with no other client open, reorder two entries (or verses) via drag or keyboard, wait past the next poll interval, and verify `#freshnessBadge` stays hidden and controls stay enabled.

**Acceptance scenarios**

1. **Given** a dated service is open with two or more entries **When** the operator reorders entries in place (`POST /editor/entry/reorder/` succeeds) and multiple 10 s poll intervals pass **Then** `#read`'s baseline matches the server's new version and `#freshnessBadge` does not appear.
2. **Given** an ordinary song is open with two or more verses **When** the operator reorders verses in place (`POST /editor/verse/reorder/` succeeds) and multiple 10 s poll intervals pass **Then** `#read`'s baseline matches the server's new version and `#freshnessBadge` does not appear.

### US4 — Freshness comparisons never read stale HTTP cache or bfcache snapshots (P1)

**Why this priority**: In-page navigation (`fromServer()` in `static/web/reading.js`) omits `cache: 'no-store'` (unlike `freshness.js`, `projector.js`, and `obs-dock.js`), and the `/freshness/*` endpoints omit explicit `Cache-Control: no-store` headers; if the browser serves an older cached HTML document or JSON response on navigation or Reload, the loaded `data-page-version` lags behind `/freshness/page/` and immediately flags an unedited page as `"edited elsewhere"`.
**Independent Test**: Inspect fetch options in `reading.js`, verify `Cache-Control: no-store` on all four `/freshness/*` endpoints in Django tests while preserving `PrivateHtmlCacheMiddleware` on `/`, and verify bfcache restoration handling per Clarify.

**Acceptance scenarios**

1. **Given** the shell fetches a reading page via in-page navigation or `#freshnessBadge` Reload **When** `fromServer()` calls `fetch()` **Then** it passes `cache: 'no-store'` so browser HTTP cache cannot supply an outdated `data-page-version`.
2. **Given** any client requests `/freshness/page/`, `/freshness/songbooks/`, `/freshness/songs/`, or `/freshness/services/` **When** Django answers **Then** the HTTP response carries `Cache-Control: no-store`, while HTML reading responses continue using `PrivateHtmlCacheMiddleware` unchanged.
3. **Given** the browser restores a service or song page from back/forward cache (`pageshow` with `event.persisted === true`) **When** the restored page becomes active **Then** the shell silently refreshes the open page in place via quiet navigation so the operator lands on current content and version with no false `"This page was edited elsewhere."` badge.

### Edge Cases

- **When** `/freshness/page/` fails with a network error, HTTP 404/5xx, or non-numeric JSON **Then** the open page keeps its active state, shows no badge, and tries again on the next 10 s interval.
- **When** a genuinely separate session/tab writes to the currently open service or song **Then** the open page still closes any open `<dialog>`, disables `#read` controls in place, and reveals `#freshnessBadge` within 10 s (`reading/R72`, `reading/R74`).
- **When** the operator opens a service template (`/tatib/<template_id>/`) **Then** the page polls `/freshness/page/` with a template freshness kind (`kind=template`, served by `freshness_page()` for active `TataIbadahKind.TEMPLATE` rows) so template pages never 404-poll `kind=service` and invalidate within 10 s only on genuine external template edits.
- **When** a service or template is open on stage, the operator switches the rail to Kidung, and saves a same-tab edit to a song used by that service/template **Then** the open stage quietly refreshes in place (updating its displayed song content and `#read.dataset.pageVersion` baseline while preserving the open Kidung sidebar) so no `"This page was edited elsewhere."` badge appears.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | `static/web/freshness.js` SHALL resolve the live connected `#read` element on every poll tick and start the 10 s page-version interval unconditionally on boot (no-oping whenever the active `#read` has no valid `data-page-kind`, `data-page-id`, or positive finite `data-page-version`). | `reading/R72` |
| FR-002 | `static/web/freshness.js` SHALL clear `document.documentElement.dataset.pageStale` and hide `#freshnessBadge` on any stage-swapping `shell:page` navigation (`refresh`, `service`, `song`, `chapter`, `result`, `more`, `search`, `results`, `media-library`), and SHALL keep stale state untouched on list-only swaps (`rail`, `mode`, `sync`, `bible-book`, `lists`). | `reading/R74` |
| FR-003 | `static/web/freshness.js` SHALL fence page-version polls with a monotonically increasing generation token (advanced on every stage-swapping `shell:page` and on same-page `editor:saved` refreshes), suppress/defer page polls while a same-page `editor:saved` refresh is in flight, and verify the response still matches the live `#read`'s `(kind, id, baseline)` and current generation before invalidating. | `reading/R72` |
| FR-004 | `static/web/freshness.js` SHALL invalidate only when `/freshness/page/` returns a finite numeric `version` (`typeof data.version === 'number' && Number.isFinite(data.version)`) that differs from the live numeric baseline; malformed payloads, non-2xx responses, and network failures SHALL leave page state unchanged. | `reading/R72` |
| FR-005 | In-place entry reordering (`POST /editor/entry/reorder/`) and verse reordering (`POST /editor/verse/reorder/`) SHALL synchronize `#read.dataset.pageVersion` with the server's new parent version (when changed) and advance the page-poll generation so the operator's own reorder never triggers invalidation on subsequent polls. | `reading/R72` |
| FR-006 | Shell in-page navigation (`fromServer()` in `static/web/reading.js`, including `#freshnessBadge` Reload) SHALL send `cache: 'no-store'` on its `fetch()` request. | `reading/R72` |
| FR-007 | All four freshness endpoints (`/freshness/page/`, `/freshness/songbooks/`, `/freshness/songs/`, `/freshness/services/`) SHALL emit `Cache-Control: no-store` while leaving `PrivateHtmlCacheMiddleware` on HTML reading responses unchanged. | `reading/R72`, `reading/R73` |
| FR-008 | When a service or song page is restored from browser back/forward cache (`pageshow` with `event.persisted === true`), the shell SHALL silently refresh the open page in place via quiet navigation (advancing the poll generation and syncing `#read.dataset.pageVersion`) so returning via Back/Forward lands on current content with no false invalidation. | `reading/R72`, `reading/R74` |
| FR-009 | Service template pages (`/tatib/<template_id>/`) SHALL declare a distinct template page kind (e.g. `data-page-kind="template"`) and `/freshness/page/` SHALL support `kind=template` for active `TataIbadahKind.TEMPLATE` rows so template pages avoid 404 polling and detect genuine external template edits accurately. | `reading/R72` |
| FR-010 | When a service or template is open on stage while another section's sidebar (such as Kidung) is active, saving a same-tab song edit (`editor:saved` with `kind === 'song'`) SHALL quietly refresh the open stage in place (updating stage content and `#read.dataset.pageVersion` while preserving the active sidebar and advancing the poll generation) so the updated song and version appear without raising `#freshnessBadge`. | `reading/R72`, `reading/R74` |

### Key Entities

- **Live page freshness target** — the currently connected `#read` element and its `data-page-kind` (`service` / `template` / `song`, with legacy `tatib` mapped to `service`), `data-page-id`, and `data-page-version` attributes identifying the active server record and version baseline (`data-kind` stays `'tatib'` on service and template pages).
- **Page poll generation token** — a client-side counter incremented whenever the stage swaps, an own-save refresh starts/settles, or an in-place reorder updates `#read.dataset.pageVersion`, preventing delayed poll responses from invalidating a newer page state.
- **Freshness JSON response** — `{version}` (for `/freshness/page/`) or `{fingerprint}` (for list endpoints), served with `Cache-Control: no-store`.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | Navigating across reading sections (`/` → service, Bible → song, service → search, stale service → song) and clicking Reload tracks the live `#read` baseline and clears stale state without re-invalidating | Playwright E2E scenarios in `tests/e2e/test_live_reading_freshness.py` |
| SC-002 | Delayed `/freshness/page/` responses overlapping navigation or `editor:saved` refreshes, as well as malformed/empty payloads, never show `#freshnessBadge` | Playwright E2E route-interception tests in `tests/e2e/test_live_reading_freshness.py` |
| SC-003 | Single-operator entry reorders and verse reorders keep `#read.dataset.pageVersion` current across subsequent 10 s poll ticks | Playwright E2E reorder + poll tests in `tests/e2e/test_live_reading_freshness.py` |
| SC-004 | Shell `fromServer()` fetches use `cache: 'no-store'`, all four `/freshness/*` endpoints return `Cache-Control: no-store` without altering `ReadingPositionTests`, and a `pageshow` restore with `event.persisted === true` triggers an in-place quiet refresh without flashing or falsely showing `#freshnessBadge` | Django endpoint tests in `multimedia/web/tests.py` + `ReadingPositionTests` + Playwright request/fetch and `pageshow` restore assertions |
| SC-005 | Genuine external edits from another client continue invalidating open service and song pages within 10 s with zero regressions in existing freshness E2E tests | Existing and new tests in `tests/e2e/test_live_reading_freshness.py` pass |
| SC-006 | Service template pages poll `/freshness/page/` with `kind=template` (HTTP 200, no 404s) and invalidate on external template edits without false invalidation in single-operator sessions | Django endpoint tests in `multimedia/web/tests.py` + Playwright E2E template freshness test in `tests/e2e/test_live_reading_freshness.py` |
| SC-007 | Editing a referenced song from the Kidung sidebar while a service stays open on stage quietly updates the service stage content and `#read.dataset.pageVersion` in place without switching sidebars or showing `#freshnessBadge` | Playwright E2E cross-section song-edit test in `tests/e2e/test_live_reading_freshness.py` |

## UI/UX

`n/a — behaviour-only fix to freshness polling, stale-state clearing, reorder version baselines, and cache directives; no changes to badge layout, sizing, colour, typography, copy, or animations.`

## Assumptions

- Real concurrent writes from another tab or browser still trigger stale-page invalidation within 10 s as specified in `reading/R72` and `reading/R74`.
- Existing `PrivateHtmlCacheMiddleware` behaviour on `/` (`web-index`) remains untouched (`multimedia/web/test_reading_position.py`).
- Sidebar list reconciliation (`watchList` cross-section lifecycle) is out of scope for this fix.

## Clarifications

### Session 2026-12-16

- Q: When the browser restores a service or song page from back/forward cache (`pageshow` with `event.persisted`), how should freshness handle it? → A: Silently refresh the open service/song page in place via quiet navigation so returning via Back/Forward lands on current content with no false "edited elsewhere" badge.
- Q: Service template pages (`/tatib/<template_id>/`) currently emit `data-page-version` and poll `/freshness/page/?kind=service` into HTTP 404 every 10 s. How should this fix handle template pages? → A: Track templates in `/freshness/page/` too (a template freshness kind) so template pages stop 404-polling and get accurate stale detection.
- Q: When a service is open on stage and you switch the rail to Kidung and edit a song used by that service in the same tab, how should the open service stage respond? → A: Quietly refresh the open service stage in place after a same-tab song edit so the updated song and version show immediately instead of raising "edited elsewhere".
