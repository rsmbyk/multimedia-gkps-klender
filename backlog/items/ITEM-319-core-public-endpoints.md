---
id: ITEM-319
status: done
title: 'Core public operational and discovery endpoints'
type: feat
priority: P1
effort: S
created: 2026-12-15
updated: 2026-12-15
spec: specs/297-core-public-endpoints
branch: feat/297-core-public-endpoints
pr: 752
issue: 751
closed_at: 2026-12-15
closed_reason: merged into develop via #752
bump: minor
release_version: 1.52.0
---

# ITEM-319: Core public operational and discovery endpoints

## Summary

The site currently exposes no dedicated liveness probe (`/healthz`), readiness/version status endpoint (`/status`), search-crawler directives (`/robots.txt`), XML sitemap (`/sitemap.xml`), root favicon (`/favicon.ico`), or RFC 9116 vulnerability disclosure file (`/.well-known/security.txt`). Adding these six core public endpoints supports Railway health checks, post-deploy verification, staging-safe search indexing of public Bible and songbook reading pages, browser icon hygiene on non-HTML routes, and standard security contact discovery.

## Notes

- Owner request 2026-12-15: add core public endpoints (`/healthz`, `/status`, `/robots.txt`, `/sitemap.xml`, `/favicon.ico`, `/.well-known/security.txt`).
- Live hosting runs on Railway (`https://multimedia-gkps-klender.up.railway.app` production; `https://multimedia-gkps-klender-staging.up.railway.app` staging) against Neon PostgreSQL.
- Owner scope rulings: only Bible, songs, and songbooks are public for crawling/sitemap (never Tata Ibadah / service orders, editor, OBS, projector, API, or admin); `/favicon.ico` directly serves a committed multi-size `static/assets/favicon.ico` (`Content-Type: image/x-icon`, derived from `static/assets/gkps.png`, no redirect); `/.well-known/security.txt` includes `mailto:ronaldsumbayak611@gmail.com` alongside the GitHub Security Advisories URL directly in source.
- Clarify rulings (2026-12-15): `/sitemap.xml` returns `404 Not Found` when `SITE_INDEXABLE=False`; `security.txt` uses fixed `Expires: 2027-12-31T23:59:59.000Z` in source; trailing-slash variants of the six routes return `404 Not Found`.
- Spec number 297 / ITEM-319: `ITEM-318` / `spec 296` was claimed by GitHub anchor issue `#750` (`feat/296-mobile-reading-layout`).

## Acceptance sketch

- Given a `GET`/`HEAD` to `/healthz`, then the server returns `200 OK` JSON `{"status": "ok"}` with `Cache-Control: no-store`, zero database queries, even during `MAINTENANCE_MODE=true` and for Railway's `Host: healthcheck.railway.app`.
- Given a `GET`/`HEAD` to `/status`, then the server checks database connectivity (`SELECT 1`) and returns `200 OK` (or `503` on DB failure) JSON with `status`, `version` (from `VERSION`), `maintenance`, and `checks.database` with `Cache-Control: no-store` and no leaked internals.
- Given `SITE_INDEXABLE` is `False` (default), then `/robots.txt` disallows all crawling (`Disallow: /`) and `/sitemap.xml` returns `404 Not Found`; when `True`, `/robots.txt` allows `/`, `/bible/`, `/songs/`, disallows non-public paths including `/tatib/`, and points to `/sitemap.xml`.
- Given `SITE_INDEXABLE` is `True`, then `/sitemap.xml` dynamically lists canonical public URLs for home, Bible books/chapters, active songbooks, and active songs in active songbooks (no `/tatib/`, no soft-deleted records).
- Given a `GET`/`HEAD` to `/favicon.ico`, then the server returns `200 OK` with `Content-Type: image/x-icon` and the bytes of `static/assets/favicon.ico` (derived from `gkps.png`) directly.
- Given a `GET`/`HEAD` to `/.well-known/security.txt`, then the server returns `200 OK` `text/plain; charset=utf-8` matching RFC 9116 with `Contact`, `Expires: 2027-12-31T23:59:59.000Z`, `Preferred-Languages: id, en`, and dynamic `Canonical`.

## Links

- Spec: [297](../../specs/297-core-public-endpoints/spec.md)
- Related items: ITEM-316 (custom error pages, spec 294)
