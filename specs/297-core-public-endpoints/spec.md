# Feature Specification: Core public operational and discovery endpoints

**Slice**: `specs/297-core-public-endpoints`
**Branch**: `feat/297-core-public-endpoints`
**Created**: 2026-12-15
**Status**: Accepted (Gate 1, 2026-12-15)
**Input**: "i want to add some core public endpoints such as healthz, status, sitemap, robots, etc." (settled with owner: six endpoints — `/healthz`, `/status`, `/robots.txt`, `/sitemap.xml`, `/favicon.ico`, `/.well-known/security.txt`; only Bible, songs and songbooks public; direct-serve `static/assets/favicon.ico`; email contact in `security.txt`.)

## User Scenarios & Testing

### US1 — Infrastructure and operators can verify liveness and readiness (P1)

**Why this priority**: Production and staging run on Railway against Neon PostgreSQL. Without a lightweight liveness probe and a database-backed readiness/version endpoint, platform health checks either hit full HTML views (wasting DB connections and risking false restarts during transient DB hiccups) or cannot distinguish a running process from a broken database connection or stale deploy.

**Independent Test**: Request `GET /healthz` and `GET /status` against a running server; confirm `/healthz` returns `200 OK` JSON with zero database queries (including under `MAINTENANCE_MODE=true` and `Host: healthcheck.railway.app`), and `/status` reflects `VERSION`, `MAINTENANCE_MODE`, and live database connectivity (`200` when reachable, `503` when unreachable).

**Acceptance scenarios**

1. **Given** the Django WSGI process is running **When** Railway or Docker Compose requests `GET /healthz` (including with `Host: healthcheck.railway.app`) **Then** the response is `200 OK` with `Content-Type: application/json`, `Cache-Control: no-store`, body `{"status": "ok"}`, and zero database queries executed.
2. **Given** `MAINTENANCE_MODE` is `true` **When** `GET /healthz` is requested **Then** it still answers `200 OK` with `{"status": "ok"}`, while `/` continues serving the 503 maintenance notice.
3. **Given** PostgreSQL responds to `SELECT 1` **When** `GET /status` is requested **Then** the response is `200 OK` with `Content-Type: application/json`, `Cache-Control: no-store`, and body `{"status": "ok", "version": "<VERSION>", "maintenance": <bool>, "checks": {"database": "ok"}}` matching the repo-root `VERSION` file.
4. **Given** the database connection fails **When** `GET /status` is requested **Then** the response is `503 Service Unavailable` with `Cache-Control: no-store` and body `{"status": "degraded", "version": "<VERSION>", "maintenance": <bool>, "checks": {"database": "error"}}`, leaking no connection strings, hostnames, exception text, stack traces, record counts, or framework versions.

### US2 — Search engines crawl only public Bible and song pages on production (P1)

**Why this priority**: Production is intended for everyday congregation Bible and song reading, while staging (`multimedia-gkps-klender-staging.up.railway.app`) and local environments must never be indexed, and internal/operator surfaces (Tata Ibadah service orders, editors, OBS sources, projector, API, admin, media library, freshness polls, archives, search) must stay out of search results.

**Independent Test**: Toggle `SITE_INDEXABLE` (`False` by default, `True` for production); verify `/robots.txt` switches between full disallow and scoped public allow/disallow + `Sitemap:` directive, and `/sitemap.xml` dynamically lists only active Bible books/chapters, active songbooks, and active songs.

**Acceptance scenarios**

1. **Given** `SITE_INDEXABLE` is `False` (the default for staging and local environments) **When** `GET /robots.txt` is requested **Then** the response is `200 OK` with `Content-Type: text/plain; charset=utf-8`, `Cache-Control: public, max-age=3600`, and body `User-agent: *\nDisallow: /`.
2. **Given** `SITE_INDEXABLE` is `True` (production) **When** `GET /robots.txt` is requested **Then** the response is `200 OK` with `Content-Type: text/plain; charset=utf-8`, `Cache-Control: public, max-age=3600`, allowing `/`, `/bible/`, and `/songs/`, disallowing `/tatib/`, `/admin/`, `/api/`, `/editor/`, `/obs/`, `/projector`, `/media-library/`, `/freshness/`, `/archive/`, and `/search`, and declaring `Sitemap: <origin>/sitemap.xml` using the request's scheme and host.
3. **Given** `SITE_INDEXABLE` is `True` **When** `GET /sitemap.xml` is requested **Then** the response is `200 OK` with `Content-Type: application/xml; charset=utf-8`, `Cache-Control: public, max-age=3600`, listing canonical URLs for `/`, `/bible/`, each `bible.Book` (`/bible/<book_id>/`) and chapter `1..number_of_chapters` (`/bible/<book_id>/<chapter>/`), `/songs/`, each active `songs.Book` (`/songs/book/<book_id>/`), and each active `songs.Song` belonging to an active songbook (`/songs/<song_id>/` with `<lastmod>` from `Song.modified` when present) — and never listing `/tatib/` or soft-deleted songbooks/songs.
4. **Given** `SITE_INDEXABLE` is `False` **When** `GET /sitemap.xml` is requested **Then** it returns `404 Not Found` (cleanly signaling that non-indexable environments expose no sitemap).

### US3 — Non-HTML routes serve the site icon directly at `/favicon.ico` (P2)

**Why this priority**: HTML reading pages link `static/assets/gkps.png` via `<link rel="shortcut icon">`, but browsers opening `/api/`, `/admin/`, `/obs/`, `/healthz`, or `/status` automatically request `/favicon.ico`, generating avoidable 404 responses in logs and triggering the custom 404 handler.

**Independent Test**: Request `GET /favicon.ico`; confirm `200 OK` with `Content-Type: image/x-icon`, `Cache-Control: public, max-age=86400`, and response bytes identical to `static/assets/favicon.ico` (multi-size 16×16, 32×32, 48×48 ICO generated from `static/assets/gkps.png`) with no redirect.

**Acceptance scenarios**

1. **Given** any browser or client requests `GET /favicon.ico` **When** the view responds **Then** it returns `200 OK` (no 301/302 redirect) with `Content-Type: image/x-icon`, `Cache-Control: public, max-age=86400`, zero database queries, and the exact bytes of `static/assets/favicon.ico`.

### US4 — Security researchers find a standard disclosure contact (P2)

**Why this priority**: Publishing `/.well-known/security.txt` per RFC 9116 gives researchers a clear, standard channel to report vulnerabilities without guessing an address or opening public issues for sensitive findings.

**Independent Test**: Request `GET /.well-known/security.txt`; confirm `200 OK` `text/plain; charset=utf-8` containing valid RFC 9116 `Contact`, `Expires`, `Preferred-Languages`, and `Canonical` fields.

**Acceptance scenarios**

1. **Given** a client requests `GET /.well-known/security.txt` **When** the view responds **Then** it returns `200 OK` with `Content-Type: text/plain; charset=utf-8`, `Cache-Control: public, max-age=86400`, and an RFC 9116 document containing:
   - `Contact: mailto:ronaldsumbayak611@gmail.com`
   - `Contact: https://github.com/rsmbyk/multimedia-gkps-klender/security/advisories/new`
   - `Preferred-Languages: id, en`
   - `Canonical: <origin>/.well-known/security.txt` derived from the request origin
   - `Expires: 2027-12-31T23:59:59.000Z` (fixed UTC timestamp in source, renewed roughly yearly).

### Edge Cases

- **When** a client sends a method other than `GET` or `HEAD` (`POST`, `PUT`, `PATCH`, `DELETE`) to any of the six endpoints **Then** the response is `405 Method Not Allowed` with an `Allow` header naming `GET, HEAD` (plus `OPTIONS` if Django/decorator includes it, or `GET, HEAD`).
- **When** a client sends `HEAD` to any of the six endpoints **Then** status and headers match `GET` and the body is empty.
- **When** a client requests a trailing-slash variant of one of these routes (e.g. `/healthz/`, `/status/`, `/robots.txt/`, `/sitemap.xml/`, `/favicon.ico/`, `/.well-known/security.txt/`) **Then** the response is `404 Not Found` (strict canonical no-slash routes, matching `/projector`).
- **When** `MAINTENANCE_MODE` is `true` **Then** `/` continues answering 503 (`reading/maintenance.html`); all six new endpoints remain reachable, and `/status` sets `"maintenance": true` while returning `200` if the database is healthy (`503` if the database fails).
- **When** a `songs.Book` is soft-deleted (`is_deleted=True`) while one of its `songs.Song` rows still has `is_deleted=False` **Then** neither the deleted songbook nor any song belonging to it appears in `/sitemap.xml`.
- **When** the app sits behind Railway's reverse proxy (`X-Forwarded-Proto: https`) **Then** `Sitemap:`, `<loc>`, and `Canonical:` URLs use `https://` and the forwarded host.
- **When** any existing route from `routing/R1`–`R4` or any unmatched URL is requested **Then** existing redirect, watermark, and error-page behaviours remain untouched.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | `GET /healthz` (and `HEAD /healthz`) SHALL answer `200 OK` with `Content-Type: application/json`, `Cache-Control: no-store`, and body `{"status": "ok"}`, executing zero database queries, staying reachable when `MAINTENANCE_MODE` is `true`, and accepting Railway's `Host: healthcheck.railway.app` without returning `400`. | new: `routing/R5` |
| FR-002 | `GET /status` (and `HEAD /status`) SHALL execute a minimal database check (`SELECT 1`) and answer with `Content-Type: application/json`, `Cache-Control: no-store`, and body `{"status": "ok" \| "degraded", "version": "<VERSION>", "maintenance": <bool>, "checks": {"database": "ok" \| "error"}}` at `200 OK` when healthy or `503 Service Unavailable` when the database check fails, leaking no secrets, hostnames, exception text, stack traces, record counts, or framework versions. | new: `routing/R5` |
| FR-003 | `GET /robots.txt` (and `HEAD /robots.txt`) SHALL read a `SITE_INDEXABLE` boolean configuration defaulting to `False` and answer `200 OK` with `Content-Type: text/plain; charset=utf-8` and `Cache-Control: public, max-age=3600`: `Disallow: /` for `User-agent: *` when `False`; when `True`, allowing `/`, `/bible/`, `/songs/`, disallowing `/tatib/`, `/admin/`, `/api/`, `/editor/`, `/obs/`, `/projector`, `/media-library/`, `/freshness/`, `/archive/`, `/search`, and declaring `Sitemap: <origin>/sitemap.xml`. | new: `routing/R5` |
| FR-004 | `GET /sitemap.xml` (and `HEAD /sitemap.xml`) SHALL generate dynamic XML from PostgreSQL (`Content-Type: application/xml; charset=utf-8`, `Cache-Control: public, max-age=3600`) when `SITE_INDEXABLE` is `True`, listing canonical URLs for `/`, `/bible/`, `/bible/<book_id>/`, `/bible/<book_id>/<chapter>/`, `/songs/`, active `songs.Book` pages (`/songs/book/<book_id>/`), and active `songs.Song` pages in active songbooks (`/songs/<song_id>/`, with `<lastmod>` from `Song.modified` when present), excluding `/tatib/` and soft-deleted rows; and SHALL answer `404 Not Found` when `SITE_INDEXABLE` is `False`. | new: `routing/R5` |
| FR-005 | `GET /favicon.ico` (and `HEAD /favicon.ico`) SHALL directly serve the bytes of `static/assets/favicon.ico` (multi-size 16×16, 32×32, 48×48 ICO derived from `static/assets/gkps.png`) at `200 OK` with `Content-Type: image/x-icon`, `Cache-Control: public, max-age=86400`, no redirect, and zero database queries. | new: `routing/R5` |
| FR-006 | `GET /.well-known/security.txt` (and `HEAD /.well-known/security.txt`) SHALL answer `200 OK` with `Content-Type: text/plain; charset=utf-8`, `Cache-Control: public, max-age=86400`, and an RFC 9116 body declaring `Contact: mailto:ronaldsumbayak611@gmail.com`, `Contact: https://github.com/rsmbyk/multimedia-gkps-klender/security/advisories/new`, `Preferred-Languages: id, en`, dynamic `Canonical: <origin>/.well-known/security.txt`, and `Expires: 2027-12-31T23:59:59.000Z` (fixed UTC timestamp in source). | new: `routing/R5` |
| FR-007 | All six endpoints SHALL be registered without trailing slashes (trailing-slash variants SHALL answer `404 Not Found`), accept only `GET` and `HEAD` (answering `405` on other HTTP methods), and honour `SECURE_PROXY_SSL_HEADER` when building absolute URLs. | new: `routing/R5` |
| FR-008 | Existing routes and handlers (`routing/R1`–`R4`, maintenance gating on `/`, API/OBS/reading routes) SHALL remain unchanged. | `routing/R1`, `routing/R2`, `routing/R3`, `routing/R4` (unchanged) |

### Key Entities

- **Operational probe** — `/healthz` (process liveness, no DB) and `/status` (DB readiness + `VERSION` + `MAINTENANCE_MODE` flag). Stateless HTTP responses; nothing persisted.
- **Indexing posture** — `SITE_INDEXABLE` environment flag (default `False`) controlling whether `/robots.txt` allows public reading crawls and whether `/sitemap.xml` serves the public URL index.
- **Public reading URL set** — Canonical read-only URLs derived dynamically from `bible.Book` and active `songs.Book` / `songs.Song` records (`is_deleted=False`).
- **Security disclosure document** — RFC 9116 plain-text contact record at `/.well-known/security.txt`.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | `/healthz` proves liveness without touching the DB | Django test client + `assertNumQueries(0)`: status `200`, `{"status": "ok"}`, `Cache-Control: no-store`, passes with `MAINTENANCE_MODE=True` and `HTTP_HOST="healthcheck.railway.app"` |
| SC-002 | `/status` accurately reports healthy and degraded states without leaks | Django test client: `200` JSON with exact `VERSION` and `"database": "ok"` when healthy; `503` with `"status": "degraded"` and `"database": "error"` when DB query fails, and no exception/credential/hostname string in body |
| SC-003 | `/robots.txt` blocks staging by default and scopes production | Django test client with `SITE_INDEXABLE=False` (`Disallow: /`) and `SITE_INDEXABLE=True` (allows `/`, `/bible/`, `/songs/`; disallows `/tatib/` and internal paths; includes `https://...` `Sitemap:` line) |
| SC-004 | `/sitemap.xml` includes only active public Bible and song URLs | Django test client: valid XML `<urlset>` containing Bible books/chapters and active songbooks/songs, omitting soft-deleted songbooks/songs and `/tatib/`; returns `404` when `SITE_INDEXABLE=False` |
| SC-005 | `/favicon.ico` serves `favicon.ico` bytes directly | Django test client: `200`, `Content-Type: image/x-icon`, `Cache-Control: public, max-age=86400`, body starts with ICO magic bytes (`\x00\x00\x01\x00`) and is byte-equal to `static/assets/favicon.ico`, `assertNumQueries(0)` |
| SC-006 | `/.well-known/security.txt` complies with RFC 9116 | Django test client: `200`, `text/plain; charset=utf-8`, contains both `Contact` lines, `Expires: 2027-12-31T23:59:59.000Z`, `Preferred-Languages: id, en`, and matching `Canonical` URL |
| SC-007 | Method guards, trailing slashes, and existing routes stay intact | Non-`GET`/`HEAD` requests return `405`; `HEAD` returns empty body with matching headers; trailing-slash variants (e.g. `/healthz/`, `/status/`) return `404`; existing `routing` tests pass with zero regressions |

## UI/UX

`n/a — no visible UI surface changes; all six endpoints return machine-readable JSON, plain text, XML, or the site favicon ICO bytes.`

## Assumptions

- **Direct-serve favicon**: Owner chose a committed multi-size `static/assets/favicon.ico` (16×16, 32×32, 48×48 derived from `static/assets/gkps.png`) served directly with `Content-Type: image/x-icon` instead of serving raw `gkps.png` (`image/png`) or redirecting to WhiteNoise's hashed path.
- **Email in repository**: Owner confirmed `mailto:ronaldsumbayak611@gmail.com` lives directly in source alongside `https://github.com/rsmbyk/multimedia-gkps-klender/security/advisories/new`.
- **Public reading scope**: Owner confirmed only Bible (`/bible/`), songbooks (`/songs/book/<id>/`), and songs (`/songs/<id>/`) are public; Tata Ibadah (`/tatib/`) is excluded from `sitemap.xml` and disallowed in `robots.txt`.
- **Versioning source**: `/status` reads the product version from repo-root `VERSION` (single authority per `VER-01`).
- **Indexing default**: `SITE_INDEXABLE` defaults to `False` so staging (`multimedia-gkps-klender-staging.up.railway.app`) and local checkouts never invite indexing by mistake; production explicitly enables `SITE_INDEXABLE=True`.
- **Methods and caching**: All six endpoints support `GET` and `HEAD` (`405` on other methods); operational probes (`/healthz`, `/status`) send `Cache-Control: no-store`, while discovery/static metadata endpoints (`/robots.txt`, `/sitemap.xml`, `/favicon.ico`, `/.well-known/security.txt`) send `public, max-age=3600` or `public, max-age=86400`.
- **Non-indexable sitemap & trailing slashes & security expiry**: Settled in Clarify (Session 2026-12-15) — `/sitemap.xml` returns `404` when `SITE_INDEXABLE=False`, `Expires` uses fixed `2027-12-31T23:59:59.000Z` in source, and trailing-slash variants return `404`.

## Clarifications

### Session 2026-12-15

- Q: When `SITE_INDEXABLE` is `False` (staging/local), what should `GET /sitemap.xml` return? → A: `404 Not Found`.
- Q: How should `Expires` in `/.well-known/security.txt` be set? → A: Fixed UTC timestamp in source (`2027-12-31T23:59:59.000Z`), renewed roughly yearly.
- Q: What should trailing-slash forms of the new routes (e.g. `/healthz/`, `/status/`) return? → A: `404 Not Found` (strict canonical no-slash routes, matching `/projector`).
- Q (2026-12-15, Gate 2 revision): Serve `gkps.png` directly as PNG or convert to `.ico` first? → A: Convert to committed multi-size `static/assets/favicon.ico` (16×16, 32×32, 48×48) and serve directly as `image/x-icon`; supersedes earlier `gkps.png`/`image/png` assumption.

Zero `[NEEDS CLARIFICATION]` markers remain after this session.
