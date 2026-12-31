# Contracts: freshness updates the page in place (spec 324)

**Spec**: `specs/324-freshness-in-place/spec.md`

## Interfaces exposed by this slice

none — no endpoint, route, payload or header changes. The slice is browser-side only
(`static/web/freshness.js`, `static/web/editors.js`; the reading page's own in-place refresh
`gkpsNavigate`/`applyPage` is reused unchanged).

## Existing interfaces the slice relies on (unchanged)

| Interface | Kind | Defined in | Used for |
| --- | --- | --- | --- |
| `GET /freshness/page/?kind=&id=` → `{version: int}` | HTTP endpoint (existing) | `multimedia/web/reading/views.py` `freshness_page` | the 10 s poll (unchanged) |
| the reading page's own URL (`/tatib/<id>/`, template, song) fetched `no-store` | HTTP page (existing) | reading views | the in-place update fetch (`gkpsNavigate` `kind: 'refresh'`, `forceServer: true`) |
| `POST` entry / editor save with `expected_version` / `expected_parent_version` → 200 or **409** `{'error': 'conflict', 'message': 'This record changed. Reopen it and try again.', 'current_version': N}` | HTTP endpoint (existing) | `views.py` entry save, `versions.py` `conflict_response` | the conflict re-open (FR-012); the server's answer is unchanged, the client now handles the 409 |
| `window.gkpsNavigate(url, opts)` → `Promise<boolean>` | JS API (existing) | `static/web/reading.js` | the quiet in-place refresh and the Reload button |
| `shell:page` (`detail.kind === 'refresh'`), `editor:saved`, `freshness:write`, `freshness:baseline` | DOM events (existing) | reading.js / editors.js / reorder.js / songs_verse.js | the fences and the badge-hide on a landed swap |
