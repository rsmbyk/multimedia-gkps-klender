# Implementation Plan: Core public operational and discovery endpoints

**Spec**: `specs/297-core-public-endpoints/spec.md`
**Branch**: `feat/297-core-public-endpoints`
**Bump**: `minor` — adds a new public capability (`routing/R5`: operational probes, crawler directives/sitemap, direct favicon, security contact) under VER-10; `VERSION` is `1.46.1` at Plan, unchanged until the pre-merge delivery commit applies the bump alongside `CHANGELOG.md` (C-SDD-VER).
**Preview**: `n/a — no visible UI surface changes (gate 1 accepted 2026-12-15)`

## Technical Context

| Field | Value |
| --- | --- |
| Language / version | Python 3.12 (prod) / 3.11 (local Windows test runner), Django 4.0.1 (`requirements.txt`); no JS or CSS changes |
| Primary dependencies | None added. Django URL routing, `@require_http_methods`, `django.db.connection`, stdlib `xml.etree.ElementTree`, `functools.lru_cache`, `python-decouple` |
| Storage | None added (no models, migrations, or writes); `/sitemap.xml` executes read-only `values_list` queries on `bible.Book`, `songs.Book`, and `songs.Song` |
| Testing | Django test runner (`py -3.11 manage.py test` with `DJANGO_DEVELOPMENT_MODE=True` locally, Compose Postgres in container), new `PublicEndpointTests` in `multimedia/web/tests.py`; targeted runs during the slice (repo convention) |
| Target platform | Railway production (`multimedia-gkps-klender.up.railway.app`), staging (`multimedia-gkps-klender-staging.up.railway.app`), Docker Compose local |
| Project type | Server-rendered Django app; endpoints live in a project-level module imported by `multimedia/urls.py` |
| Performance goals | `/healthz` and `/favicon.ico`: 0 DB queries; `/status`: single `SELECT 1`; `/sitemap.xml`: 3 `values_list` queries (~3,100 URLs) |
| Constraints | `routing/R1`–`R4` and `/` maintenance gating unchanged (FR-008); `SITE_INDEXABLE` defaults `False` so staging never invites crawling; trailing-slash forms return `404`; `ALLOWED_HOSTS` remains enforced everywhere except `Host: healthcheck.railway.app` on `/healthz` |
| Scale / scope | 1 new Python module (`multimedia/public_endpoints.py`), edits to `multimedia/urls.py`, `multimedia/settings.py`, `.env.example`, `multimedia/web/tests.py`, and docs (`ARCHITECTURE.md`, `routing.md`, `CHANGELOG.md`, `backlog/`) |

## Constitution Check

No `CONSTITUTION.md` exists in this repo (SDD-01: optional, never auto-created), so there is no principle table to check against.

Re-checked after Phase 1: pass — no constitution to violate; folded requirements `routing/R1`–`R4` remain untouched, and new `routing/R5` traces cleanly below.

## Phase 0 — Research

See [`research.md`](research.md). **Unknowns remaining: 0.**

## Phase 1 — Design

- [`data-model.md`](data-model.md) — `none` (no model/migration changes; read-only queries listed)
- [`contracts/endpoints.md`](contracts/endpoints.md) — exact HTTP status, header, and body contract for all six endpoints
- [`quickstart.md`](quickstart.md) — baseline runnable command, slice test command, and manual smoke commands

## Traceability

| Requirement / Scenario | Component / file | Verified by | Notes |
| --- | --- | --- | --- |
| FR-001 · SC-001 · US1 scenarios 1–2 (`/healthz`) | `multimedia/public_endpoints.py` (`healthz`, `RailwayHealthcheckMiddleware`), `multimedia/settings.py` (`MIDDLEWARE`), `multimedia/urls.py` | `test` → `multimedia/web/tests.py::PublicEndpointTests.test_healthz_answers_ok_without_db_queries` + `test_healthz_stays_ok_during_maintenance_mode` + `test_healthz_accepts_railway_healthcheck_host_when_allowed_hosts_restricted` | Covers 0 DB queries, `Cache-Control: no-store`, `MAINTENANCE_MODE=True` isolation from `/`, and `Host: healthcheck.railway.app` bypass scoped to `/healthz` |
| FR-002 · SC-002 · US1 scenarios 3–4 (`/status`) | `multimedia/public_endpoints.py` (`status`), `multimedia/urls.py`, `VERSION` | `test` → `multimedia/web/tests.py::PublicEndpointTests.test_status_answers_200_with_version_and_db_ok` + `test_status_answers_503_degraded_without_leaking_when_db_fails` + `test_status_reflects_maintenance_mode_flag` | Covers `SELECT 1`, exact `VERSION`, `200`/`503`, `no-store`, `maintenance` flag, and non-leakage on DB exception |
| FR-003 · SC-003 · US2 scenarios 1–2 (`/robots.txt`) | `multimedia/public_endpoints.py` (`robots_txt`, `_origin`), `multimedia/settings.py` (`SITE_INDEXABLE`), `.env.example`, `multimedia/urls.py` | `test` → `multimedia/web/tests.py::PublicEndpointTests.test_robots_txt_disallows_all_by_default` + `test_robots_txt_scopes_public_paths_and_sitemap_when_indexable` | Covers default `False` (`Disallow: /`) and `True` (public allow list, `/tatib/` + internal disallows, `Sitemap:` URL) |
| FR-004 · SC-004 · US2 scenarios 3–4 (`/sitemap.xml`) | `multimedia/public_endpoints.py` (`sitemap_xml`, `_origin`), `multimedia/settings.py` (`SITE_INDEXABLE`), `multimedia/urls.py` | `test` → `multimedia/web/tests.py::PublicEndpointTests.test_sitemap_xml_answers_404_when_not_indexable` + `test_sitemap_xml_lists_active_bible_and_song_urls_only` | Covers `404` when `SITE_INDEXABLE=False`, dynamic Bible books/chapters, active songbooks/songs, `<lastmod>`, soft-deleted book & song exclusions, and `/tatib/` exclusion |
| FR-005 · SC-005 · US3 scenario 1 (`/favicon.ico`) | `multimedia/public_endpoints.py` (`favicon`), `static/assets/favicon.ico`, `multimedia/urls.py` | `test` → `multimedia/web/tests.py::PublicEndpointTests.test_favicon_serves_ico_bytes_directly_without_db_queries` | Covers `200 OK`, `image/x-icon`, `Cache-Control: public, max-age=86400`, ICO magic bytes + exact bytes, 0 DB queries |
| FR-006 · SC-006 · US4 scenario 1 (`/.well-known/security.txt`) | `multimedia/public_endpoints.py` (`security_txt`, `_origin`), `multimedia/urls.py` | `test` → `multimedia/web/tests.py::PublicEndpointTests.test_security_txt_answers_rfc9116_document` | Covers RFC 9116 fields (`Contact` email + GitHub Security Advisories, `Expires: 2027-12-31T23:59:59.000Z`, `Preferred-Languages: id, en`, dynamic `Canonical`) |
| FR-007 · SC-007 · Edge cases (methods, `HEAD`, slashes, HTTPS) | `multimedia/public_endpoints.py` (`_get_or_head`, `_origin`), `multimedia/urls.py` (no trailing slashes) | `test` → `multimedia/web/tests.py::PublicEndpointTests.test_endpoints_reject_non_get_head_methods_with_405` + `test_endpoints_support_head_with_empty_body` + `test_trailing_slash_variants_answer_404` + `test_absolute_urls_honour_forwarded_https_proto` | Covers all six routes uniformly |
| FR-008 · SC-007 (existing routes unchanged) | Existing `multimedia/urls.py`, `multimedia/retirement.py`, `multimedia/web/errors.py`, `multimedia/web/views.py` | `inspection` — run `ErrorPageTests`, `MaintenanceModeTests`, and retirement routing tests in `multimedia/web/tests.py`; confirm green unchanged | Regression guard across `routing/R1`–`R4` and `/` maintenance gating |

**Verification split**: 16 test · 1 inspection · 0 manual

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| (none) | — | — |

## Project Structure

### Documentation

```text
specs/297-core-public-endpoints/
  spec.md  plan.md  research.md  data-model.md  quickstart.md  tasks.md
  contracts/endpoints.md  checklists/requirements.md  analysis.md  converge.md  fold.md
```

### Source

```text
multimedia/public_endpoints.py              six endpoint views + RailwayHealthcheckMiddleware + shared helpers
static/assets/favicon.ico                   multi-size 16x16/32x32/48x48 ICO derived from static/assets/gkps.png
multimedia/urls.py                          register six no-slash root routes above web.urls
multimedia/settings.py                      add RailwayHealthcheckMiddleware (first in MIDDLEWARE) and SITE_INDEXABLE (default False)
.env.example                                document optional SITE_INDEXABLE=False
multimedia/web/tests.py                     PublicEndpointTests (16 tests) beside ErrorPageTests & MaintenanceModeTests
docs/ARCHITECTURE.md                        one paragraph summarizing core public endpoints
docs/spec/routing.md                        Fold: new R5
CHANGELOG.md                                Fold: one Unreleased line (VERSION applied in pre-merge delivery commit)
backlog/items/ITEM-319-core-public-endpoints.md  (Ready → In progress → In review → Done)
backlog/board.md                            card row transitions
```

### Structure Decision

Putting the six handlers and `RailwayHealthcheckMiddleware` in `multimedia/public_endpoints.py` mirrors `multimedia/retirement.py` and `multimedia/web/errors.py`: root-level cross-surface routing logic stays in one cohesive module, imported explicitly by `multimedia/urls.py` and `multimedia/settings.py`. Registering the six routes above `path('', include('multimedia.web.urls'))` keeps them independent of reading-shell URL patterns and guarantees trailing-slash misses fall through cleanly to `handler404`.

## Plan Exit Gate (SDD-14)

- **Requirement coverage**: 8/8 `FR` rows and 7/7 `SC` rows traced.
- **Entity coverage**: All entities in `spec.md` covered in `data-model.md` (`none` persisted; read-only queries mapped).
- **Interface coverage**: All 6 endpoints documented in `contracts/endpoints.md`.
- **Decision provenance**: D1–D7 recorded in `research.md` with repo and owner provenance.
- **Constitution conformance**: No `CONSTITUTION.md`; `routing/R1`–`R4` preserved.
- **Zero unknowns**: `research.md` lists `None.`.
- **Verification declared & quickstart runnable**: `16 test · 1 inspection · 0 manual`; baseline command in `quickstart.md` already verified runnable on host `py -3.11`.
