# Contracts: Prevent false-positive stale-page invalidation

**Spec**: [spec.md](spec.md)

## Interfaces exposed by this slice

| Interface | Kind | Defined in | Consumed by |
| --- | --- | --- | --- |
| `GET /freshness/page/?kind=<service\|template\|song>&id=<int>` | HTTP JSON (`Cache-Control: no-store`, `{version: int}` / 404) | `multimedia/web/reading/views.py` (`freshness_page`, `_freshness_json`) | `static/web/freshness.js`, `multimedia/web/tests.py`, `tests/e2e/test_live_reading_freshness.py` |
| `GET /freshness/songbooks/`, `/freshness/songs/`, `/freshness/services/` | HTTP JSON (`Cache-Control: no-store`, `{fingerprint: str}`) | `multimedia/web/reading/views.py` (`_freshness_json`) | `static/web/freshness.js`, `multimedia/web/tests.py` |
| `POST /editor/entry/reorder/` | HTTP JSON (`{ok: true, entries: [...], version: int}`) | `multimedia/web/reading/views.py` (`entry_reorder`) | `static/web/reorder.js`, `multimedia/web/tests.py`, `tests/e2e/test_live_reading_freshness.py` |
| `POST /editor/verse/reorder/` | HTTP JSON (`{ok: true, order: [...], version: int}`) | `multimedia/web/reading/verses.py` (`verse_reorder`) | `static/web/songs_verse.js`, `multimedia/web/reading/test_verses.py`, `tests/e2e/test_live_reading_freshness.py` |
| `#read[data-kind][data-page-kind][data-page-id][data-page-version]` | HTML template attributes (`service` / `template` / `song`, `data-kind` unchanged) | `multimedia/web/reading/views.py` (`TatibView.get_context_data`), `multimedia/web/templates/reading/base.html` | `static/web/freshness.js`, `static/web/reading.js`, `tests/e2e/test_live_reading_freshness.py` |
| `document` event `freshness:write` | CustomEvent (`detail: {pending: boolean}`) | `static/web/reorder.js`, `static/web/songs_verse.js` | `static/web/freshness.js`, `tests/test_freshness_js.py` |
| `document` event `freshness:baseline` | CustomEvent (`detail: {kind: string, id: string\|number, version: number}`) | `static/web/reorder.js`, `static/web/songs_verse.js` | `static/web/freshness.js`, `tests/test_freshness_js.py` |
| `document` event `editor:saved` (`detail.viewUpdate`) | CustomEvent Promise contract extended for `kind === 'song'` on open `service`/`template` stage | `static/web/reading.js` (`refreshStageOnly`) | `static/web/freshness.js`, `static/web/editors.js`, `static/web/entries.js`, `tests/test_freshness_js.py`, `tests/e2e/test_live_reading_freshness.py` |
| `document` event `shell:page` | CustomEvent (`detail: {url, kind, preserveSidebar?}`) | `static/web/reading.js` (`applyPage`, `refreshStageOnly`) | `static/web/freshness.js`, `tests/test_freshness_js.py` |

## Not exposed

- No changes to public REST API endpoints (`/api/v1/*`) or projector/overlay WebSocket payloads.
- No changes to `PrivateHtmlCacheMiddleware` headers on HTML pages (`web-index` and `/tatib/` / `/songs/` HTML responses).
