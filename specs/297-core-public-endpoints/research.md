# Research: core public operational and discovery endpoints

Phase 0 for spec 297. Each decision: Decision / Rationale / Alternatives considered / Provenance. Unknowns after this file: **0**.

## D1 — Module & URL registration

**Decision**: Implement all six views in a new project-level module `multimedia/public_endpoints.py` (mirroring `multimedia/retirement.py`) and register their six root routes without trailing slashes (`healthz`, `status`, `robots.txt`, `sitemap.xml`, `favicon.ico`, `.well-known/security.txt`) in `multimedia/urls.py` above `path('', include('multimedia.web.urls'))`. Build `/sitemap.xml` directly using Python's stdlib `xml.etree.ElementTree` rather than `django.contrib.sitemaps`.

**Rationale**: These endpoints span the whole site (operational liveness/readiness, crawler discovery, root favicon, security contact) rather than belonging to the reading shell alone. Placing them in `multimedia/public_endpoints.py` mirrors `multimedia/retirement.py` and keeps `multimedia/urls.py` declarative. Registering them without trailing slashes matches `/projector`, `/search`, and `/obs/dock` and ensures trailing-slash variants naturally fall through to `404` under Django's `APPEND_SLASH=True` (which only appends slashes, never strips them). Stdlib `xml.etree.ElementTree` avoids adding `django.contrib.sites` / `django.contrib.sitemaps` to `INSTALLED_APPS`.

**Alternatives rejected**: Putting views inside `multimedia/web/views.py` (that file is only the `IndexView` maintenance shim) or `multimedia/web/urls.py` (would couple root operational probes to the web surface); adding `django.contrib.sitemaps` (heavier framework setup with `Sites` dependency or extra abstraction for ~3,100 flat URLs).

**Provenance**: Repo inspection (`multimedia/urls.py`, `multimedia/retirement.py`, `multimedia/settings.py`); Django 4.0 `CommonMiddleware` behaviour.

## D2 — Railway `Host: healthcheck.railway.app` on `/healthz`

**Decision**: Add a tiny `RailwayHealthcheckMiddleware` in `multimedia/public_endpoints.py`, registered first in `MIDDLEWARE` (`multimedia/settings.py`), that intercepts **only** `request.path == '/healthz'` when the stripped `HTTP_HOST` (port removed, case-insensitive) equals `healthcheck.railway.app`, and delegates directly to `healthz(request)`.

**Rationale**: Railway's health check probe sends `Host: healthcheck.railway.app` before or alongside the public domain. Django's `SecurityMiddleware` / `request.get_host()` validates `ALLOWED_HOSTS` when `DEBUG=False`, which would otherwise reject `/healthz` with `400 Bad Request` unless `healthcheck.railway.app` is added to every deploy's `DJANGO_ALLOWED_HOSTS` env var. Handling it in a dedicated first-position middleware ONLY for `/healthz` keeps `ALLOWED_HOSTS` strict for every other route and host, avoids mutating `ALLOWED_HOSTS`, and still preserves `healthz`'s `GET`/`HEAD` (`405` otherwise) and `Cache-Control: no-store` contract.

**Alternatives rejected**: Adding `'healthcheck.railway.app'` globally into `ALLOWED_HOSTS` in `settings.py` (opens every route in the app to that `Host` header and mixes platform probe config with app hosts); relying on operators to remember adding it to `DJANGO_ALLOWED_HOSTS` in Railway env vars (fragile across environments).

**Provenance**: Spec FR-001; Railway healthcheck behaviour + Django 4.0 `CommonMiddleware` / `HttpRequest.get_host()` `DisallowedHost` flow (`multimedia/settings.py`).

## D3 — `/status` database check & `VERSION`

**Decision**: In `status(request)`, run a single `SELECT 1` via `django.db.connection.cursor()`, read repo-root `settings.BASE_DIR / 'VERSION'` (stripped), and read `settings.MAINTENANCE_MODE`. Catch `Exception` around the DB query (log server-side via `logging.getLogger(__name__).warning(...)`, never include exception text in the response), returning `200 OK` (`"status": "ok"`, `"checks": {"database": "ok"}`) or `503 Service Unavailable` (`"status": "degraded"`, `"checks": {"database": "error"}`) with `Cache-Control: no-store`.

**Rationale**: `SELECT 1` is the minimal round-trip proof that the Neon PostgreSQL connection/pooler is alive. Reading `VERSION` directly honours `VER-01` (single authority at repo root). Catching exceptions without serializing them guarantees zero credential, hostname, or traceback leakage.

**Alternatives rejected**: Querying ORM tables or returning row counts (leaks corpus size and slows down readiness); caching `/status` (would mask a live database outage).

**Provenance**: Spec FR-002; `VER-01` (`docs/PROCESS.md`); `VERSION` at repo root.

## D4 — `SITE_INDEXABLE`, `/robots.txt`, and `/sitemap.xml`

**Decision**: Add `SITE_INDEXABLE = config('SITE_INDEXABLE', default=False, cast=bool)` to `multimedia/settings.py` and document it as a comment in `.env.example`. Derive request origin via `_origin(request) -> f'{request.scheme}://{request.get_host()}'` (honouring `SECURE_PROXY_SSL_HEADER`, already set in `settings.py`).
- When `SITE_INDEXABLE` is `False`: `/robots.txt` returns `User-agent: *\nDisallow: /\n` (`200 OK`, `text/plain; charset=utf-8`); `/sitemap.xml` raises `Http404` (`404 Not Found`, clarified in Session 2026-12-15).
- When `SITE_INDEXABLE` is `True`: `/robots.txt` allows `/`, `/bible/`, `/songs/`, disallows `/tatib/`, `/admin/`, `/api/`, `/editor/`, `/obs/`, `/projector`, `/media-library/`, `/freshness/`, `/archive/`, `/search`, and appends `Sitemap: <origin>/sitemap.xml`; `/sitemap.xml` executes three lightweight `values_list` queries (`bible.Book` ordered by `id`, `songs.Book.objects.active()` ordered by `id`, `songs.Song.objects.active().filter(book__is_deleted=False)` ordered by `id`) and emits `<urlset>` with `<lastmod>` formatted as ISO 8601 UTC from `Song.modified` when present.

**Rationale**: Defaulting `SITE_INDEXABLE` to `False` makes staging (`multimedia-gkps-klender-staging.up.railway.app`) and local checkouts safe by default. Three `values_list` queries avoid instantiating ~1,900 full ORM model objects while capturing all ~3,100 public Bible and song URLs cleanly and filtering out soft-deleted songbooks and songs.

**Alternatives rejected**: Defaulting `SITE_INDEXABLE` to `not DEBUG` (staging runs with `DEBUG=False` too, so staging would become indexable); returning an empty `200 <urlset>` when `SITE_INDEXABLE=False` (rejected by owner in Clarify Q1).

**Provenance**: Spec FR-003, FR-004, Clarify Session 2026-12-15; `multimedia/bible/models.py`, `multimedia/songs/models.py`, `multimedia/settings.py`.

## D5 — Direct-serve `/favicon.ico`

**Decision**: Generate and commit a multi-size `static/assets/favicon.ico` (16×16, 32×32, 48×48 PNG-in-ICO frames resized via `HighQualityBicubic` from `static/assets/gkps.png` using host `.NET System.Drawing` — zero runtime dependencies), cache its bytes in-process via `@functools.lru_cache(maxsize=1)` reading `(settings.BASE_DIR / 'static' / 'assets' / 'favicon.ico').read_bytes()`, and serve those bytes directly from `favicon(request)` at `200 OK` with `Content-Type: image/x-icon` and `Cache-Control: public, max-age=86400` (zero DB queries).

**Rationale**: Owner chose converting `gkps.png` (512×512, 114 KB) into a proper multi-size `.ico` and serving it directly at `/favicon.ico`. A committed multi-size `.ico` drops payload size roughly 10×, gives strict ICO clients real `.ico` bytes (`image/x-icon`), adds zero Python package dependencies to `requirements.txt`, and avoids WhiteNoise static-manifest lookups or `STATIC_ROOT` assumptions in local/test runs.

**Alternatives rejected**: `HttpResponseRedirect` to `static('assets/gkps.png')` (rejected by owner); serving raw 114 KB `static/assets/gkps.png` with `Content-Type: image/png` (rejected in Gate 2 revision: 10× larger and non-ICO bytes); adding `Pillow` to `requirements.txt` to generate `.ico` at runtime (unnecessary runtime dependency).

**Provenance**: Owner ruling (2026-12-15, Gate 2 revision); verified `static/assets/gkps.png` (512×512, `Format32bppArgb`, 114,159 bytes) and host `.NET System.Drawing` availability.

## D6 — `/.well-known/security.txt`

**Decision**: Serve an RFC 9116 `text/plain; charset=utf-8` document with `Cache-Control: public, max-age=86400` containing:
- `Contact: mailto:ronaldsumbayak611@gmail.com`
- `Contact: https://github.com/rsmbyk/multimedia-gkps-klender/security/advisories/new`
- `Expires: 2027-12-31T23:59:59.000Z`
- `Preferred-Languages: id, en`
- `Canonical: <origin>/.well-known/security.txt` (via `_origin(request)`).

**Rationale**: Owner confirmed putting `mailto:ronaldsumbayak611@gmail.com` directly in source and settled in Clarify Q2 on a fixed UTC `Expires` timestamp in source rather than an environment variable.

**Alternatives rejected**: Environment-variable-driven `SECURITY_TXT_EXPIRES` or `SECURITY_CONTACT_EMAIL` (unnecessary configuration surface per owner and Clarify Q2).

**Provenance**: Owner ruling (2026-12-15); Clarify Session 2026-12-15; RFC 9116.

## D7 — Method guards, `HEAD` handling, and local test runner

**Decision**: Decorate all six views with `@require_http_methods(['GET', 'HEAD'])` and wrap response generation with a shared helper (or decorator) that clears `response.content = b''` when `request.method == 'HEAD'` while keeping `Content-Type`, `Cache-Control`, and `Content-Length` headers intact (`405` on other methods). Run local verification using `py -3.11` with `DJANGO_DEVELOPMENT_MODE=True` (`py -3.11 manage.py test ...`) because Python 3.14 on this host lacks `cgi` (required by Django 4.0.1); Docker Compose remains the Postgres lane where Docker is available.

**Rationale**: Django's `django.test.Client` does not pass through WSGI's automatic `HEAD` body stripping (`django.http.HttpResponse` retains body bytes in `client.head(...)` unless cleared or handled by middleware), so clearing `response.content = b''` explicitly (after computing headers) guarantees consistent `HEAD` empty-body semantics in both test client and WSGI.

**Alternatives rejected**: Relying solely on WSGI server `HEAD` stripping (would leave `client.head()` returning body bytes in tests); writing per-view `if request.method == 'HEAD'` branches (duplicated logic).

**Provenance**: Observed during environment probe (`Python 3.14.6` fails on `import cgi`; `py -3.11` passes 13/13 baseline `ErrorPageTests` + `MaintenanceModeTests`); Django 4.0 `require_http_methods`.

## Unknowns

None. Every route, middleware interaction, data query, header, and test environment detail is verified against the repository and host toolchain.
