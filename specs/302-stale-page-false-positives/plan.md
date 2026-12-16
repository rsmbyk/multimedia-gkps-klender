# Implementation Plan: Prevent false-positive stale-page invalidation

**Spec**: [spec.md](spec.md) · **Branch**: `fix/302-stale-page-false-positives` · **Card**: [ITEM-324](../../backlog/items/ITEM-324-stale-page-false-positives.md)
**Created**: 2026-12-16
**Bump**: patch
**Preview**: n/a — behaviour-only fix to freshness polling, stale-state reset, reorder version baselines, and cache directives; visual badge layout, styling, typography, copy, and animations are unchanged (`spec.md` §UI/UX).

## Technical Context

- **Language / Runtime**: Python 3.11 + Django 4.0 (views, templates, middleware), browser JavaScript IIFE modules (`static/web/freshness.js`, `static/web/reading.js`, `static/web/reorder.js`, `static/web/songs_verse.js`) compatible with existing ES5/IIFE repo style (`var`, Promises).
- **Storage / Models**: Existing `TataIbadah` (`kind` `SERVICE` vs `TEMPLATE`, `version`), `ServiceEntry`, `Song`, `Verse` — zero schema or migration changes.
- **Testing**:
  - Django `TestCase`: `multimedia/web/tests.py` (`FreshnessEndpointTests`, `ServiceEntryReorderTests`, `ReadingViewTests`), `multimedia/web/reading/test_verses.py` (`VerseVerbTests`), `multimedia/web/test_reading_position.py` (`ReadingPositionTests`).
  - Client JS unit suite: `tests/test_freshness_js.py` (`SimpleTestCase` running the real production scripts in Node.js v24 `vm` contexts with deterministic DOM/fetch/timer harness).
  - Browser E2E suite: `tests/e2e/test_live_reading_freshness.py` (`LiveReadingFreshnessE2ETests`, `@tag('e2e')`, `@unittest.skipUnless(HAS_PLAYWRIGHT, 'playwright is not installed')`).
- **Constraints**:
  - Preserve `reading/R72` (10 s poll invalidation for external edits) and `reading/R74` (list-only swaps keep stage badge intact; navigation resets it).
  - Preserve `PrivateHtmlCacheMiddleware` behaviour on HTML pages (`reading/R73`, `ReadingPositionTests`).
  - Keep `#read[data-kind="tatib"]` untouched on service and template pages while separating `data-page-kind` (`service` vs `template`).
  - Windows dev host runs Django + Node tests locally; Playwright E2E tests are guarded by `HAS_PLAYWRIGHT` and `@tag('e2e')` for Playwright CI.

## Constitution Check

- **Single source of truth / shared helpers**: Centralize `Cache-Control: no-store` response headers across all four freshness views (`multimedia/web/reading/views.py`) in one `_freshness_json(payload, status=200)` helper; centralize stage-reset kind lookup, finite numeric validation, and target resolution (`liveTarget()`) in `static/web/freshness.js`; share the write-fence + baseline-sync event protocol (`freshness:write`, `freshness:baseline`) across `reorder.js` and `songs_verse.js`.
- **Simplicity & scope**: No new dependencies, no migrations, no UI redesign, no changes to `watchList` sidebar list reconciliation.
- **Classicist TDD & Verification**: Every production behaviour has failing red tests written before implementation across Django endpoints/views, Node-executed JS state machine tests, and Playwright E2E scenarios.
- **Git & Board discipline**: Work isolated in `fix/302-stale-page-false-positives` worktree; single Fold commit; never touch `main` repo checkout or push before owner Fold approval.

## Phase 0 — Research

All nine design questions (`D001`–`D009`) are resolved with `0` remaining unknowns in [research.md](research.md):

- `D001`–`D005` eliminate all five single-operator false-positive mechanisms identified in root-cause analysis (`liveRead()` + unconditional 10 s timer, `STAGE_KINDS` stale reset matrix, generation + `editor:saved` fence + finite numeric validation, reorder version return + `freshness:write`/`freshness:baseline` events, and `fromServer()` + `_freshness_json()` `no-store` directives).
- `D006`–`D008` encode the three Clarification decisions (bfcache `pageshow` quiet refresh via `window.gkpsNavigate(..., { kind: 'refresh', quiet: true })`, `data-page-kind="template"` + `freshness_page(kind='template')`, and `refreshStageOnly(targetUrl)` when `editor:saved` fires with `kind === 'song'` over an open service/template stage).
- `D009` pairs local Django + Node.js (`tests/test_freshness_js.py`) TDD verification with CI-tagged Playwright E2E coverage (`tests/e2e/test_live_reading_freshness.py`).

## Phase 1 — Design

- State machine, target validation, generation fence, and invariants: [data-model.md](data-model.md).
- Internal HTTP JSON responses, `#read` data attributes, and DOM CustomEvent contracts: [contracts/README.md](contracts/README.md).
- Developer setup, runnable test commands, and E2E environment notes: [quickstart.md](quickstart.md).

### Component Changes

1. **Server templates & reading views** (`multimedia/web/reading/views.py`, `multimedia/web/reading/verses.py`, `multimedia/web/templates/reading/base.html`):
   - Add `_freshness_json(payload, status=200)` in `views.py` returning `JsonResponse` with `response['Cache-Control'] = 'no-store'` on `freshness_page`, `freshness_songbooks`, `freshness_songs`, and `freshness_services`.
   - Extend `freshness_page` to handle `kind == 'template'` (`TataIbadah.objects.filter(kind=TataIbadahKind.TEMPLATE, is_active=True)`), alongside `kind == 'service'` (`TataIbadahKind.SERVICE`) and `kind == 'song'` (`Song`), returning 404 via `_freshness_json({'error': 'not found'}, status=404)` on missing/kind-mismatched rows.
   - Update `TatibView.get_context_data` to emit `'read_page_kind': ('template' if service.kind == TataIbadahKind.TEMPLATE else 'service') if service else ''` while keeping `'read_kind': 'tatib' if service else ''`, and update `#read` in `base.html` to render `data-page-kind="{{ read_page_kind|default:read_kind }}"` with `data-kind="{{ read_kind }}"` unchanged.
   - Return `'version': locked_service.version` from `entry_reorder` (`views.py`) and `'version': song.version` from `verse_reorder` (`verses.py`).
2. **Client freshness monitor** (`static/web/freshness.js`):
   - Always start `setInterval(pollPage, INTERVAL)`; resolve connected `#read` live on every check; map `'tatib'` -> `'service'` and allow only `'service' | 'template' | 'song'` with non-empty numeric `id` and finite non-negative `version`.
   - Reset `data-page-stale` and hide `#freshnessBadge` + increment `pageGeneration` on stage-swapping `shell:page` (`refresh`, `service`, `song`, `chapter`, `result`, `more`, `search`, `results`, `media-library`, `tatib`, `template`), preserving state on list-only swaps (`rail`, `mode`, `sync`, `bible-book`, `lists`).
   - Fence `pollPage` with `pollInFlight`, `pendingRefreshes`, `pendingWrites`, `pageGeneration`, and pre-request `(kind, id, version)` match; require `response.ok` and `typeof data.version === 'number' && Number.isFinite(data.version)`.
   - Listen to `editor:saved` (`event.detail.viewUpdate` tracked via `trackRefresh`), `freshness:write`, `freshness:baseline`, and `window` `pageshow` (`event.persisted === true` triggers `trackRefresh` quiet navigation via `window.gkpsNavigate`).
3. **Client shell & reorder callers** (`static/web/reading.js`, `static/web/reorder.js`, `static/web/songs_verse.js`):
   - Pass `cache: 'no-store'` in `fromServer()` (`reading.js`).
   - Add `refreshStageOnly(targetUrl)` in `reading.js` and wire it into `editor:saved` (`event.detail.viewUpdate`) when `kind === 'song'`, `stageSection() === 'tatib'`, and live `#read` is a `service` or `template`, replacing `#read` cleanly without disturbing the active Kidung sidebar and dispatching `shell:page` `{url: targetUrl, kind: 'refresh', preserveSidebar: true}`.
   - Wrap entry reorder (`reorder.js`) and verse reorder (`songs_verse.js`) POSTs with `freshness:write` (`{pending: true/false}`) and dispatch `freshness:baseline` (`{kind, id, version}`) with the returned server `version`.

## Traceability

| Requirement | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| `FR-001` | `static/web/freshness.js` (`liveRead`, unconditional interval) | `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | Covers `/` -> service/song & post-Reload live baseline |
| `FR-002` | `static/web/freshness.js` (`STAGE_RESET_KINDS`, `shell:page`) | `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | Resets on 9 stage kinds; keeps list-only kinds |
| `FR-003` | `static/web/freshness.js` (`pageGeneration`, `trackRefresh`, tuple match) | `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | Fences overlapping polls & `editor:saved` refreshes |
| `FR-004` | `static/web/freshness.js` (`Number.isFinite`, non-2xx guard) | `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | Rejects `{}` / `{version: null}` / strings / errors |
| `FR-005` | `views.py` (`entry_reorder`), `verses.py` (`verse_reorder`), `reorder.js`, `songs_verse.js`, `freshness.js` | `multimedia/web/tests.py`, `multimedia/web/reading/test_verses.py`, `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | Returns parent `version` + write/baseline events |
| `FR-006` | `static/web/reading.js` (`fromServer`) | `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | Passes `cache: 'no-store'` on shell fetches |
| `FR-007` | `multimedia/web/reading/views.py` (`_freshness_json`, 4 endpoints) | `multimedia/web/tests.py`, `multimedia/web/test_reading_position.py` | `Cache-Control: no-store`; middleware untouched |
| `FR-008` | `static/web/freshness.js` (`pageshow` persisted listener) | `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | Quietly refreshes active service/template/song on bfcache restore |
| `FR-009` | `views.py` (`TatibView`, `freshness_page`), `base.html`, `freshness.js` | `multimedia/web/tests.py`, `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | `data-page-kind="template"` + `kind=template` 200 |
| `FR-010` | `static/web/reading.js` (`refreshStageOnly`, `editor:saved`) | `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | Refreshes open service/template stage while keeping Kidung sidebar |
| `SC-001` | `static/web/freshness.js` | `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | Cross-section navigation + Reload live tracking |
| `SC-002` | `static/web/freshness.js` | `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | Delayed/race/malformed poll rejection |
| `SC-003` | `views.py`, `verses.py`, `reorder.js`, `songs_verse.js`, `freshness.js` | `multimedia/web/tests.py`, `multimedia/web/reading/test_verses.py`, `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | Entry & verse reorders keep baseline across ticks |
| `SC-004` | `views.py`, `reading.js`, `freshness.js` | `multimedia/web/tests.py`, `multimedia/web/test_reading_position.py`, `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | `no-store` fetch/headers + `ReadingPositionTests` + bfcache restore |
| `SC-005` | `static/web/freshness.js`, `views.py` | `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | Genuine external edits still invalidate within 10 s |
| `SC-006` | `views.py`, `base.html`, `freshness.js` | `multimedia/web/tests.py`, `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | Template polling HTTP 200 & external template invalidation |
| `SC-007` | `static/web/reading.js`, `static/web/freshness.js` | `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | Same-tab Kidung song edit syncs open stage without stale badge |
| `US1/AC1` | `static/web/freshness.js` | `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | Boot on non-versioned page -> navigate to service/song -> polls live `#read` |
| `US1/AC2` | `static/web/freshness.js` | `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | Invalidate -> navigate to another service/song/chapter/search/media-library -> resets |
| `US1/AC3` | `static/web/freshness.js` | `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | Invalidate -> list-only swap (`rail`, `mode`, `sync`, `bible-book`, `lists`) -> keeps badge |
| `US1/AC4` | `static/web/freshness.js` | `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | Opened from `/` -> invalidated -> Reload -> new live baseline stops badge recurrence |
| `US2/AC1` | `static/web/freshness.js` | `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | Delayed poll across nav/save discarded by generation + tuple guard |
| `US2/AC2` | `static/web/freshness.js`, `static/web/reading.js` | `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | In-flight `editor:saved` suppresses/defers poll tick until settled |
| `US2/AC3` | `static/web/freshness.js` | `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | HTTP 200 `{}` / `{version: null}` ignored |
| `US3/AC1` | `views.py`, `reorder.js`, `freshness.js` | `multimedia/web/tests.py`, `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | Service entry reorder syncs baseline & survives polls |
| `US3/AC2` | `verses.py`, `songs_verse.js`, `freshness.js` | `multimedia/web/reading/test_verses.py`, `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | Song verse reorder syncs baseline & survives polls |
| `US4/AC1` | `static/web/reading.js` | `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | `fromServer()` sends `cache: 'no-store'` |
| `US4/AC2` | `multimedia/web/reading/views.py` | `multimedia/web/tests.py`, `multimedia/web/test_reading_position.py` | All 4 `/freshness/*` endpoints emit `Cache-Control: no-store` |
| `US4/AC3` | `static/web/freshness.js` | `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` | `pageshow` `event.persisted === true` triggers quiet in-place refresh |

**Verification split**: 29 test · 0 inspection · 0 manual

## Complexity Tracking

None — zero Constitution exceptions or complexity waivers required.

## Project Structure

### Documentation

```text
specs/302-stale-page-false-positives/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── tasks.md
├── analysis.md
├── contracts/
│   └── README.md
└── checklists/
    └── requirements.md
```

### Source

```text
multimedia/web/reading/
├── views.py                         # _freshness_json no-store, template kind, TatibView read_page_kind, entry_reorder version
├── verses.py                        # verse_reorder version
└── test_verses.py                   # VerseVerbTests reorder version assertion

multimedia/web/templates/reading/
└── base.html                        # #read data-page-kind="{{ read_page_kind|default:read_kind }}"

multimedia/web/
└── tests.py                         # FreshnessEndpointTests, ServiceEntryReorderTests, ReadingViewTests

static/web/
├── freshness.js                     # live #read, unconditional interval, STAGE_RESET_KINDS, fences, finite check, pageshow
├── reading.js                       # fromServer cache: 'no-store', refreshStageOnly on cross-section song edit
├── reorder.js                       # freshness:write + freshness:baseline on entry reorder
└── songs_verse.js                   # freshness:write + freshness:baseline on verse reorder

tests/
├── test_freshness_js.py             # Node.js VM unit suite for JS freshness/race/bfcache/reorder/sync
└── e2e/
    └── test_live_reading_freshness.py  # @tag('e2e') + HAS_PLAYWRIGHT guard + US1-US4 & Clarify scenarios
```

### Structure Decision

All changes extend the existing server reading views, `#read` template attributes, vanilla JS modules, and repo test suites (`multimedia/web/tests.py`, `multimedia/web/reading/test_verses.py`, `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py`) with zero new runtime abstractions or standalone directories.
