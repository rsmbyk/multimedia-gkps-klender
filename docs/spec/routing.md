# routing

**capability**: `routing`
**last folded**: 2026-12-16
**slices**: `301-error-page-centering`, `298-app-settings`, `297-core-public-endpoints`, `294-custom-error-pages`, `194-legacy-route-retirement`

Which addresses the site answers and where an address that no longer exists sends the request. The
capability was created by spec 194, the release that retired the old OBS docks and sources and the
last `/manage/` addresses; before it, the only routing behaviour written down was each surface's own
page.

### R1 — A retired address answers 302 to its successor

An address this release retires SHALL answer exactly one 302 to its live successor, with or without a
trailing slash and with the request's query string kept: the old OBS docks send `/obs/dock`, the old
OBS sources send `/obs/blank`, and `/home/` and every `/manage/…` path send `/`. No retired address
SHALL answer a 301, because the release claims nothing permanent; `/songs/` and `/tatib/` SHALL keep
answering as they do. The three `/songs/books*` moves predate this release: they SHALL keep their 301
and SHALL name the reading pages (`/songs/`, `/songs/book/<id>/`, `/songs/<id>/`), never a retired
`/manage/` address. (spec 194)

**Scenarios**

- **Given** an OBS scene that still holds an old dock source, **When** that source is opened, **Then**
  the request lands on `/obs/dock` in one 302 and the operator sees the live dock.
- **Given** a bookmark to `/home/` or to `/manage/songs/12/`, **When** it is opened, **Then** the
  request lands on `/` in one 302, query string kept.
- **Given** an address opened without its trailing slash, **When** it is retired, **Then** the slash
  form answers the 302 itself rather than a 301 from the slash-adding middleware.
- **Given** `/songs/books`, **When** it is opened, **Then** it answers 301 to `/songs/`, and the song
  list is still live after the redirect.
- **Given** `MAINTENANCE_MODE` is on, **When** `/home/` is opened, **Then** it still answers 302 to
  `/`, which serves the maintenance notice.

### R2 — The old version is reachable for one release at `/archive/…`

`/archive/<old path>` SHALL answer 302 to the live successor of that path, computed from the same
table the direct retirements are built from, so the answer is one hop: an archived `/manage/…`
address SHALL NOT pass through `/manage/…`, and an archived `/songs/books` SHALL NOT chain through
its 301. An archived path with no successor SHALL answer the path itself, which then behaves exactly
as it would unarchived. The namespace is temporary: the release after this one removes it and decides
per address between a 301 and reuse. A path a browser would read as another host — a leading `//` or
a backslash — SHALL answer `/` or a same-host path, never a protocol-relative address. (spec 194)

**Scenarios**

- **Given** `/archive/manage/songs/12/`, **When** it is opened, **Then** it answers 302 to `/` in one
  hop, and its `Location` never names `/manage/`.
- **Given** `/archive/songs/books`, **When** it is opened, **Then** it answers 302 to `/songs/`, not
  to the 301 at `/songs/books`.
- **Given** `/archive/nowhere/`, **When** it is opened, **Then** it answers 302 to `/nowhere/`, which
  answers 404 exactly as it would outside the archive.
- **Given** `/archive//evil.example`, **When** it is opened, **Then** the answer stays on this host.

### R3 — An old OBS source lands on a transparent watermark page

`/obs/blank` SHALL answer 200 with `Cache-Control: no-store` and a transparent document carrying one
corner note and nothing else: `Old OBS source` at 20% white with a soft shadow at rest, and the live
overlay's address revealed on hover. The document SHALL carry no script, image or stylesheet link, so
a browser source that cannot load an asset still paints the note. The page belongs to the live OBS
surface and outlives the retirement it was written for. (spec 194)

**Scenarios**

- **Given** an old overlay source left in a scene, **When** it is opened on air, **Then** the viewer
  sees an empty frame and the operator sees a faint corner note.
- **Given** the note over a bright slide, **When** nobody interacts, **Then** it is swallowed by the
  picture.
- **Given** the note over any picture, **When** the operator hovers it in OBS's *Interact* window,
  **Then** it turns legible and names `/obs/source/overlay`.
- **Given** a browser source that cannot reach the project's stylesheets, **When** the page loads,
  **Then** the note is still painted, because its style travels in the document.

### R4 — An error no view answers meets the custom error page

With DEBUG off, the five statuses Django's handler surface routes — 400, 403, 404, 410, 500, the
403 including a CSRF refusal — SHALL answer the site's own error card (the maintenance card at the
status's own copy, status code shown, a link back to `/` unless the errored request is for `/` itself,
`noindex`, centred in the viewport on both axes) when the request asked for HTML
(`Accept` includes `text/html`), and SHALL answer a JSON `{"detail": …}` at the same status when it
did not: an unmatched `/api/…` address and the shell's fetch endpoints keep machine-readable errors,
never HTML. The card is centred in the viewport at every width — the standalone maintenance shell
spans the full width it centres within, at the card's unchanged size, padding and copy — and when
the request path is `/` itself the card carries no way-home link, which would only reload the
current page; the CSRF refusal, answered by a template that receives no path, keeps the link at
every path. With DEBUG on, Django's technical pages SHALL answer exactly as before. The card SHALL
depend only on static assets — no shell, session or query — so the 500 answer renders when the site
itself failed, and SHALL leak no traceback, exception text or settings. There is no generic 4xx/5xx
catch-all: view-constructed error responses (the fetch endpoints' JSON 400/403/404/405/409, plain-405
method guards, DRF's answers, the maintenance 503) are returned exactly as before, and no matched
route's status changes. (specs 294, 301)

**Scenarios**

- **Given** DEBUG is off, **When** a browser opens an address that does not exist, **Then** the
  answer is 404 carrying the error card — heading, lead and a way home — and no Django technical text.
- **Given** DEBUG is off, **When** a view raises an unhandled exception, **Then** the answer is 500
  carrying the card at its own copy, with no traceback or settings in the body.
- **Given** DEBUG is off, **When** a write arrives without a valid CSRF token, **Then** the answer
  is the card at 403 with the access-denied copy.
- **Given** DEBUG is off, **When** an unmatched `/api/…` address is requested as JSON, **Then** the
  answer is 404 with a JSON `detail`, never HTML.
- **Given** DEBUG is on, **When** an unknown address is opened, **Then** Django's technical 404
  answers, exactly as before this requirement.
- **Given** DEBUG is off, **When** an error is answered for `/` itself, **Then** the card carries
  no way-home link and is still centred; **when** the same error is answered off-home, **then**
  the link renders as before (spec 301).

### R5 — Core public operational and discovery endpoints

Six canonical no-slash routes SHALL be served at the site root (`GET` and `HEAD` with identical status and headers and an empty `HEAD` body; `405` on other methods; `404` on trailing-slash forms; absolute URLs honouring `SECURE_PROXY_SSL_HEADER`): `/healthz` SHALL answer `200` `application/json` `{"status": "ok"}` with `Cache-Control: no-store`, zero database queries, `MAINTENANCE_MODE` bypass, and acceptance of Railway's `Host: healthcheck.railway.app` without opening `ALLOWED_HOSTS` elsewhere; `/status` SHALL check database connectivity via `SELECT 1` and answer `{"status": "ok"|"degraded", "version": "<VERSION>", "maintenance": <bool>, "checks": {"database": "ok"|"error"}}` with `Cache-Control: no-store` at `200` or `503` without leaking internals; `/robots.txt` (`200`, `text/plain; charset=utf-8`, `public, max-age=3600`) SHALL read `SITE_INDEXABLE` (default `False`), returning `Disallow: /` when `False` and allowing `/`, `/bible/`, `/songs/` while disallowing `/tatib/` and internal/operator paths plus declaring `Sitemap: <origin>/sitemap.xml` when `True`; `/sitemap.xml` (`public, max-age=3600`) SHALL answer `404` when `SITE_INDEXABLE` is `False` and dynamically emit `application/xml; charset=utf-8` listing active public home, Bible book/chapter, songbook, and song URLs (excluding `/tatib/` and soft-deleted songbooks/songs) when `True`; `/favicon.ico` SHALL directly serve the multi-size `static/assets/favicon.ico` bytes at `200` `image/x-icon` (`public, max-age=86400`, zero queries, no redirect); and `/.well-known/security.txt` SHALL answer `200` `text/plain; charset=utf-8` (`public, max-age=86400`) with RFC 9116 `Contact`, `Expires`, `Preferred-Languages: id, en`, and dynamic `Canonical`. (spec 297)

**Scenarios**

- **Given** Railway sends `GET /healthz` with `Host: healthcheck.railway.app` (or `MAINTENANCE_MODE` is on), **When** the server responds, **Then** it answers `200` `{"status": "ok"}` with zero queries while `/` keeps `ALLOWED_HOSTS` and maintenance 503 enforcement.
- **Given** `GET /status`, **When** PostgreSQL responds to `SELECT 1`, **Then** it answers `200` with `VERSION` and `"database": "ok"`; **When** PostgreSQL fails, **Then** it answers `503` with `"status": "degraded"` and `"database": "error"` without leaking credentials, hostnames, or exception text.
- **Given** `SITE_INDEXABLE` is `False` (staging/local default), **When** `/robots.txt` and `/sitemap.xml` are requested, **Then** `/robots.txt` answers `Disallow: /` and `/sitemap.xml` answers `404`.
- **Given** `SITE_INDEXABLE` is `True` (production), **When** `/robots.txt` and `/sitemap.xml` are requested, **Then** `/robots.txt` allows public reading paths and disallows `/tatib/` and internal surfaces, and `/sitemap.xml` lists only active Bible books/chapters, active songbooks, and active songs in active songbooks.
- **Given** `GET /favicon.ico` or `GET /.well-known/security.txt`, **When** requested, **Then** `/favicon.ico` directly serves the committed ICO bytes (`image/x-icon`) and `/.well-known/security.txt` serves the RFC 9116 contact document.

### R6 — Django's built-in `/admin/` is disabled

Django's built-in `/admin/` interface and URL patterns SHALL NOT be mounted in `multimedia/urls.py`; every `/admin/` and `/admin/<sub-path>` request SHALL fall through to `404 Not Found` (`routing/R4` custom error card or JSON when `DEBUG=False`), while `/robots.txt` (`routing/R5`) MAY retain `Disallow: /admin/` under `SITE_INDEXABLE=True`. Operator and audit access is provided exclusively by `app-settings/R1`–`R5`. (spec 298)

**Scenarios**

- **Given** `DEBUG` is off and an anonymous visitor or superuser requests `/admin/` or `/admin/login/`, **When** routed, **Then** the server answers `404 Not Found` (HTML error card for browsers, JSON `{"detail": "Not found."}` otherwise).
- **Given** `SITE_INDEXABLE` is `True`, **When** `/robots.txt` is requested, **Then** `Disallow: /admin/` remains present while `/settings/` is omitted.
