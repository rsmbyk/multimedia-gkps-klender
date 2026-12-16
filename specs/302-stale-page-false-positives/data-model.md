# Data Model: Prevent false-positive stale-page invalidation

**Spec**: [spec.md](spec.md)

No Django database schema or migrations change; existing `TataIbadah.version` and `Song.version` fields remain unchanged. This model defines the client state machine and HTTP/DOM representation contracts introduced or clarified by this slice.

## Entities

### LivePageTarget

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `pageKind` | string | `'service' \| 'template' \| 'song' \| 'bible' \| 'media-library' \| ''` (`data-page-kind`) | `TatibView`, `SongView`, `base.html` |
| `shellKind` | string | `'tatib' \| 'song' \| 'bible' \| 'media-library' \| ''` (`data-kind` or `'empty'`) | `base.html` |
| `id` | string (positive integer) | Non-empty numeric PK when trackable (`service`, `template`, `song`) | `#read[data-page-id]` |
| `version` | integer | Finite number (`Number.isFinite(Number(...))`) parsed from `#read[data-page-version]` | `#read[data-page-version]` |
| `isConnected` | boolean | Must be `true` on `document.getElementById('read')` on every check | DOM `#read` |

**Relationships**: Maps 1:1 to a `TataIbadah` (`SERVICE` or `TEMPLATE`) or `Song` row on the server when `pageKind` is `'service'`, `'template'`, or `'song'`.

**Validation**: Non-trackable pages (`bible`, `media-library`, empty home) or missing/non-finite numeric `id`/`version` produce a `null` polling target and no-op safely without HTTP requests or invalidation. Legacy `data-page-kind="tatib"` normalizes to `'service'`.

### PollFenceState

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `pageGeneration` | integer | Starts at `0`; strictly monotonic increment on stage swap, save refresh finish, baseline sync, and `pageshow` restore | `static/web/freshness.js` |
| `pendingRefreshes` | integer | `>= 0`; incremented around `event.detail.viewUpdate` and bfcache quiet reload | `static/web/freshness.js` |
| `pendingWrites` | integer | `>= 0`; incremented between `freshness:write` `{pending: true}` and `{pending: false}` | `static/web/freshness.js` |
| `pollInFlight` | boolean | True while `/freshness/page/` request is open; always reset in `finally` | `static/web/freshness.js` |

**Relationships**: Governs all `/freshness/page/` intervals executing against the current `LivePageTarget`.

**State transitions**:

```
Active (baseline = V, gen = G)
  |--[stage-swapping shell:page]-------------------------> Active (re-read live #read, gen = G + 1, clear stale)
  |--[list-only shell:page]------------------------------> Preserved (keep current stale flag & badge)
  |--[editor:saved viewUpdate / quiet pageshow]----------> RefreshGate (pendingRefreshes > 0, polls suppressed)
  |     \--[settles]-------------------------------------> Active (re-read live #read, gen = G + 1)
  |--[freshness:write {pending:true} -> reorder POST]----> WriteGate (pendingWrites > 0, polls suppressed)
  |     \--[freshness:baseline {kind, id, version} + end]-> Active (#read.pageVersion = version, gen = G + 1)
  |--[poll returns finite number V' != V, same tuple & gen = G] --> Stale (pageStale='true', #freshnessBadge shown)
  \--[Stale -> Reload / stage-swapping shell:page / pageshow]    --> Active (clear pageStale & badge)
```

### FreshnessPageResponse

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `version` | integer | Finite number (`typeof v === 'number' && Number.isFinite(v)`); missing/null/non-numeric responses are ignored client-side | `GET /freshness/page/` |
| `Cache-Control` | header | Exact value `no-store` on both 200 and 404 responses | `_freshness_json()` |

### ReorderResponse

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `ok` | boolean | `true` on committed reorder | `entry_reorder`, `verse_reorder` |
| `version` | integer | Authoritative `locked_service.version` or `song.version` after transaction commits | `entry_reorder`, `verse_reorder` |

## Invariants

1. Single-operator in-place edits (`editor:saved`), entry reorders, verse reorders, and cross-section song edits advance `pageGeneration` and keep `#read.dataset.pageVersion` equal to the database `version`.
2. Any response to `/freshness/page/` captured before a navigation or write bumps `pageGeneration` cannot transition `Active -> Stale`.
3. `PrivateHtmlCacheMiddleware` behaviour on `/` and HTML views stays unchanged; only freshness JSON endpoints add `Cache-Control: no-store`.
4. `#freshnessBadge` and `document.documentElement.dataset.pageStale = 'true'` trigger only for verified `(kind, id, finite version != baseline)` matching the live target and generation (`reading/R72`, `reading/R74`).

## Not modelled

- Sidebar list reconciliation across sections (`watchList` polling intervals for book/song/service sidebars).
- Real-time push transport (WebSockets/SSE); polling interval remains 10 s per `reading/R72`.
