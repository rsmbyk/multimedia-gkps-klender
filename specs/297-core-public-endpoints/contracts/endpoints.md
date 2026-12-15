# Contract: core public operational and discovery endpoints

HTTP contract established by slice 297. All six routes accept only `GET` and `HEAD` (`405 Method Not Allowed` with `Allow: GET, HEAD` otherwise), return empty bodies on `HEAD` with identical status and headers, are registered without trailing slashes (trailing-slash forms return `404 Not Found`), and derive `<origin>` as `f'{request.scheme}://{request.get_host()}'` (honouring `SECURE_PROXY_SSL_HEADER`).

## 1. `GET /healthz`

- **Purpose**: Process liveness (Railway `healthcheckPath` and Docker Compose).
- **Database**: 0 queries.
- **Maintenance mode**: Always active (`200 OK` even when `MAINTENANCE_MODE=true`).
- **Host handling**: Accepts `Host: healthcheck.railway.app` (via `RailwayHealthcheckMiddleware`) even when not listed in `ALLOWED_HOSTS`.
- **Response (`200 OK`)**:
  - `Content-Type: application/json`
  - `Cache-Control: no-store`
  - Body: `{"status": "ok"}`

## 2. `GET /status`

- **Purpose**: Database readiness and live version check.
- **Database**: Executes `SELECT 1`.
- **Maintenance mode**: Reachable (`200` if DB healthy, `503` if DB fails); reports `"maintenance": true|false`.
- **Healthy (`200 OK`)**:
  - `Content-Type: application/json`
  - `Cache-Control: no-store`
  - Body: `{"status": "ok", "version": "<VERSION>", "maintenance": <bool>, "checks": {"database": "ok"}}`
- **Degraded (`503 Service Unavailable`)**:
  - `Content-Type: application/json`
  - `Cache-Control: no-store`
  - Body: `{"status": "degraded", "version": "<VERSION>", "maintenance": <bool>, "checks": {"database": "error"}}`
  - No exception text, stack trace, DB URL, hostname, record count, or framework version is included.

## 3. `GET /robots.txt`

- **Status**: `200 OK`
- **Headers**: `Content-Type: text/plain; charset=utf-8`, `Cache-Control: public, max-age=3600`
- **When `SITE_INDEXABLE=False` (default)**:
  ```text
  User-agent: *
  Disallow: /
  ```
- **When `SITE_INDEXABLE=True` (production)**:
  ```text
  User-agent: *
  Allow: /
  Allow: /bible/
  Allow: /songs/
  Disallow: /tatib/
  Disallow: /admin/
  Disallow: /api/
  Disallow: /editor/
  Disallow: /obs/
  Disallow: /projector
  Disallow: /media-library/
  Disallow: /freshness/
  Disallow: /archive/
  Disallow: /search

  Sitemap: <origin>/sitemap.xml
  ```

## 4. `GET /sitemap.xml`

- **Headers (when `200 OK`)**: `Content-Type: application/xml; charset=utf-8`, `Cache-Control: public, max-age=3600`
- **When `SITE_INDEXABLE=False`**: `404 Not Found`.
- **When `SITE_INDEXABLE=True` (`200 OK`)**:
  - UTF-8 XML `<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">` containing `<url><loc>...</loc></url>` for:
    - `<origin>/`
    - `<origin>/bible/`
    - `<origin>/bible/<book_id>/` and `<origin>/bible/<book_id>/<chapter>/` (`1..number_of_chapters`) for each `bible.Book`
    - `<origin>/songs/`
    - `<origin>/songs/book/<book_id>/` for each active `songs.Book` (`is_deleted=False`)
    - `<origin>/songs/<song_id>/` (with `<lastmod>` ISO 8601 UTC from `Song.modified` when present) for each active `songs.Song` (`is_deleted=False`) whose `book.is_deleted=False`
  - Never includes `/tatib/` or soft-deleted songbooks/songs.

## 5. `GET /favicon.ico`

- **Database**: 0 queries.
- **Response (`200 OK`)**:
  - `Content-Type: image/x-icon`
  - `Cache-Control: public, max-age=86400`
  - Body: exact bytes of `static/assets/favicon.ico` (ICO header `\x00\x00\x01\x00`, multi-size 16×16, 32×32, 48×48 frames derived from `static/assets/gkps.png`, no redirect).

## 6. `GET /.well-known/security.txt`

- **Status**: `200 OK`
- **Headers**: `Content-Type: text/plain; charset=utf-8`, `Cache-Control: public, max-age=86400`
- **Body (RFC 9116)**:
  ```text
  Contact: mailto:ronaldsumbayak611@gmail.com
  Contact: https://github.com/rsmbyk/multimedia-gkps-klender/security/advisories/new
  Expires: 2027-12-31T23:59:59.000Z
  Preferred-Languages: id, en
  Canonical: <origin>/.well-known/security.txt
  ```
