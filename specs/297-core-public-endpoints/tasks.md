# Tasks: Core public operational and discovery endpoints

**Spec**: `specs/297-core-public-endpoints/spec.md`
**Plan**: `specs/297-core-public-endpoints/plan.md`
**Verification split**: 16 test · 1 inspection · 0 manual

Run order is sequential in one thread (`[P]` = order-independent within its phase, not concurrent). Every `Verified by: test` group starts with a failing test task run red before the implementation task that turns it green.

## Phase 1 — Setup

- [X] T001 Move `ITEM-319` to `In progress` in `backlog/items/ITEM-319-core-public-endpoints.md` (`status: in-progress`) and its row in `backlog/board.md`

## Phase 2 — Foundational

- [X] T002 Add `SITE_INDEXABLE = config('SITE_INDEXABLE', default=False, cast=bool)` to `multimedia/settings.py` and document `# SITE_INDEXABLE=False` in `.env.example`; create `multimedia/public_endpoints.py` with shared `_origin(request)` and `_get_or_head` response helper (`GET`/`HEAD` guard returning `405`, empty body on `HEAD`)

## Phase 3 — US1: Liveness & readiness probes (P1) 🎯 MVP

**Goal**: Railway and operators can check process liveness (`/healthz`) without DB access and readiness/version (`/status`) against PostgreSQL.
**Independent test**: `/healthz` returns `200` JSON with 0 DB queries (even under `MAINTENANCE_MODE=True` and `Host: healthcheck.railway.app`); `/status` returns `200` with `VERSION` when DB succeeds and `503` degraded without leaks when DB fails.

- [X] T003 [P] [US1] Write failing `/healthz` tests in `multimedia/web/tests.py::PublicEndpointTests` (`test_healthz_answers_ok_without_db_queries`, `test_healthz_stays_ok_during_maintenance_mode`, `test_healthz_accepts_railway_healthcheck_host_when_allowed_hosts_restricted`); run red
- [X] T004 [US1] Implement `healthz` and `RailwayHealthcheckMiddleware` in `multimedia/public_endpoints.py`, register `RailwayHealthcheckMiddleware` first in `MIDDLEWARE` (`multimedia/settings.py`), and register `path('healthz', ...)` in `multimedia/urls.py`; run T003 green
- [X] T005 [P] [US1] Write failing `/status` tests in `multimedia/web/tests.py::PublicEndpointTests` (`test_status_answers_200_with_version_and_db_ok`, `test_status_answers_503_degraded_without_leaking_when_db_fails`, `test_status_reflects_maintenance_mode_flag`); run red
- [X] T006 [US1] Implement `status` in `multimedia/public_endpoints.py` (`SELECT 1`, repo-root `VERSION`, `settings.MAINTENANCE_MODE`, `Cache-Control: no-store`, non-leaking `503` on DB error) and register `path('status', ...)` in `multimedia/urls.py`; run T005 green

## Phase 4 — US2: Staging-safe crawler directives & sitemap (P1)

**Goal**: Crawlers are blocked by default (`SITE_INDEXABLE=False`) and receive scoped public Bible/songbook/song allow rules + dynamic XML sitemap when `SITE_INDEXABLE=True`.
**Independent test**: Toggle `SITE_INDEXABLE` between `False` and `True`; verify `/robots.txt` directives and `/sitemap.xml` `404` vs active public URLs (excluding `/tatib/` and soft-deleted songbooks/songs).

- [X] T007 [P] [US2] Write failing `/robots.txt` tests in `multimedia/web/tests.py::PublicEndpointTests` (`test_robots_txt_disallows_all_by_default`, `test_robots_txt_scopes_public_paths_and_sitemap_when_indexable`); run red
- [X] T008 [US2] Implement `robots_txt` in `multimedia/public_endpoints.py` and register `path('robots.txt', ...)` in `multimedia/urls.py`; run T007 green
- [X] T009 [P] [US2] Write failing `/sitemap.xml` tests in `multimedia/web/tests.py::PublicEndpointTests` (`test_sitemap_xml_answers_404_when_not_indexable`, `test_sitemap_xml_lists_active_bible_and_song_urls_only`); run red
- [X] T010 [US2] Implement `sitemap_xml` in `multimedia/public_endpoints.py` (`values_list` queries on `bible.Book`, active `songs.Book`, and active `songs.Song` in active books, `<lastmod>` from `Song.modified`, `xml.etree.ElementTree` XML output) and register `path('sitemap.xml', ...)` in `multimedia/urls.py`; run T009 green

## Phase 5 — US3: Direct favicon serving (P2)

**Goal**: `/favicon.ico` directly serves a committed multi-size `static/assets/favicon.ico` at `200 OK` without redirect or DB queries.
**Independent test**: `GET /favicon.ico` returns `200 OK`, `Content-Type: image/x-icon`, `Cache-Control: public, max-age=86400`, ICO magic bytes `\x00\x00\x01\x00`, exact file bytes, 0 DB queries.

- [X] T011 [P] [US3] Write failing `/favicon.ico` test in `multimedia/web/tests.py::PublicEndpointTests` (`test_favicon_serves_ico_bytes_directly_without_db_queries` checking `200`, `Content-Type: image/x-icon`, `Cache-Control: public, max-age=86400`, ICO magic bytes `\x00\x00\x01\x00`, byte equality with `static/assets/favicon.ico`, and 0 DB queries); run red
- [X] T012 [US3] Generate multi-size `static/assets/favicon.ico` (16×16, 32×32, 48×48) from `static/assets/gkps.png`, implement `favicon` in `multimedia/public_endpoints.py` (in-process cached bytes from `BASE_DIR / 'static' / 'assets' / 'favicon.ico'`), and register `path('favicon.ico', ...)` in `multimedia/urls.py`; run T011 green

## Phase 6 — US4: RFC 9116 security disclosure contact (P2)

**Goal**: `/.well-known/security.txt` publishes owner email + GitHub Security Advisories contact, `Expires`, `Preferred-Languages`, and dynamic `Canonical`.
**Independent test**: `GET /.well-known/security.txt` returns `200 OK` `text/plain; charset=utf-8` matching RFC 9116 fields.

- [X] T013 [P] [US4] Write failing `/.well-known/security.txt` test in `multimedia/web/tests.py::PublicEndpointTests` (`test_security_txt_answers_rfc9116_document`); run red
- [X] T014 [US4] Implement `security_txt` in `multimedia/public_endpoints.py` and register `path('.well-known/security.txt', ...)` in `multimedia/urls.py`; run T013 green

## Phase 7 — Edge Cases & Polish

- [X] T015 [P] Write cross-endpoint guard tests in `multimedia/web/tests.py::PublicEndpointTests` (`test_endpoints_reject_non_get_head_methods_with_405`, `test_endpoints_support_head_with_empty_body`, `test_trailing_slash_variants_answer_404`, `test_absolute_urls_honour_forwarded_https_proto`); run red → green across all six endpoints
- [X] T016 Document the six core public endpoints and `SITE_INDEXABLE` in `docs/ARCHITECTURE.md` (and confirm `docs/GLOSSARY.md` needs no new domain term)
- [X] T017 Run `PublicEndpointTests`, `ErrorPageTests`, `MaintenanceModeTests`, and retirement routing tests in `multimedia/web/tests.py` (`py -3.11 manage.py test ...`) and record the targeted results for Converge (FR-008 / SC-007 inspection)

## Phase 8 — Convergence

- Pass 1 (2026-12-15): 0 gaps found — Converged (see `converge.md`).
