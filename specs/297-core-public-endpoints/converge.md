# Converge: core public operational and discovery endpoints

## Pass 1 — 2026-12-15

Checked every row of Plan's traceability table against the code in `multimedia/public_endpoints.py`, `multimedia/urls.py`, `multimedia/settings.py`, `static/assets/favicon.ico`, and the live Django test output (`py -3.11 manage.py test` under `DJANGO_DEVELOPMENT_MODE=True`). Every `test` row failed red before its implementation task and passed green afterwards.

| Row | Checked | Evidence |
| --- | --- | --- |
| FR-001 · SC-001 (`/healthz`) | by test | `PublicEndpointTests.test_healthz_answers_ok_without_db_queries`, `test_healthz_stays_ok_during_maintenance_mode`, `test_healthz_accepts_railway_healthcheck_host_when_allowed_hosts_restricted` — all green (0 DB queries, `no-store`, survives `MAINTENANCE_MODE=True` while `/` returns 503, `RailwayHealthcheckMiddleware` scopes `Host: healthcheck.railway.app` to `/healthz` while `/` stays 400) |
| FR-002 · SC-002 (`/status`) | by test | `PublicEndpointTests.test_status_answers_200_with_version_and_db_ok`, `test_status_answers_503_degraded_without_leaking_when_db_fails`, `test_status_reflects_maintenance_mode_flag` — all green (`SELECT 1`, exact `VERSION`, `no-store`, `503` degraded on DB error with zero exception/DSN/hostname leaks) |
| FR-003 · SC-003 (`/robots.txt`) | by test | `PublicEndpointTests.test_robots_txt_disallows_all_by_default`, `test_robots_txt_scopes_public_paths_and_sitemap_when_indexable` — all green (`Disallow: /` by default when `SITE_INDEXABLE=False`; scoped public allows + `/tatib/` & internal disallows + `Sitemap:` URL when `True`) |
| FR-004 · SC-004 (`/sitemap.xml`) | by test | `PublicEndpointTests.test_sitemap_xml_answers_404_when_not_indexable`, `test_sitemap_xml_lists_active_bible_and_song_urls_only` — all green (`404` when `False`; dynamic XML listing home, Bible books/chapters, active songbooks, and active songs in active books with `<lastmod>`, excluding `/tatib/` and soft-deleted songbooks/songs) |
| FR-005 · SC-005 (`/favicon.ico`) | by test | `PublicEndpointTests.test_favicon_serves_ico_bytes_directly_without_db_queries` — green (`200`, `image/x-icon`, `public, max-age=86400`, ICO magic `00000100`, 5,960 bytes across 16×16/32×32/48×48 frames byte-equal to `static/assets/favicon.ico`, 0 DB queries) |
| FR-006 · SC-006 (`/.well-known/security.txt`) | by test | `PublicEndpointTests.test_security_txt_answers_rfc9116_document` — green (`200`, `text/plain; charset=utf-8`, `public, max-age=86400`, `mailto:ronaldsumbayak611@gmail.com` + GitHub Security Advisories `Contact` lines, `Expires: 2027-12-31T23:59:59.000Z`, `Preferred-Languages: id, en`, dynamic `Canonical`) |
| FR-007 · SC-007 (guards & origin) | by test | `PublicEndpointTests.test_endpoints_reject_non_get_head_methods_with_405`, `test_endpoints_support_head_with_empty_body`, `test_trailing_slash_variants_answer_404`, `test_absolute_urls_honour_forwarded_https_proto` — all green across all six routes |
| FR-008 · SC-007 (no regression) | checked by inspection | `manage.py check` (0 issues), `manage.py makemigrations --check --dry-run` (No changes detected), and `PublicEndpointTests` + `ErrorPageTests` + `MaintenanceModeTests` + `RetiredWebRouteTests` — 46/46 tests green in 0.961 s; `checklists/requirements.md` verified untouched with all 11 boxes unticked (`- [ ]`) |

### Findings by type

- **missing**: none.
- **partial**: none.
- **contradicts**: none.
- **unrequested**: none (`docs/ARCHITECTURE.md` update was `T016` in Plan).

### Outcome

**Converged** (pass 1 of 3). All 16 tests and 1 inspection row verified green with zero gaps; Fold proceeds.
