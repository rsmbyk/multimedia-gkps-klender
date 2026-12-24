---
id: ITEM-324
status: done
title: 'Prevent false-positive "edited elsewhere" stale-page invalidation'
type: fix
priority: P1
effort: M
created: 2026-12-16
updated: 2026-12-16
spec: 302-stale-page-false-positives
branch: fix/302-stale-page-false-positives
pr: 763
issue: 762
closed_at: 2026-12-16
closed_reason: merged into develop via #763
bump: patch
release_version: 1.52.0
---

# ITEM-324: Prevent false-positive "edited elsewhere" stale-page invalidation

## Summary

Single-operator reading sessions can see `"This page was edited elsewhere."` even though no other user opened or edited the page. Five client/server defects contribute: `freshness.js` caches `#read` once at boot instead of reading the live element across in-page navigation; `shell:page` clears stale state only on `kind === 'refresh'`; in-flight `/freshness/page/` polls can resolve against a newer page or race an `editor:saved` refresh; entry and verse reorders bump the DB version without updating `#read`'s `data-page-version` baseline; and shell navigation fetches plus `/freshness/*` endpoints lack `no-store` caching guards (with bfcache restoration also keeping stale DOM state).

## Notes

- Affects `static/web/freshness.js`, `static/web/reading.js`, `static/web/reorder.js`, `static/web/songs_verse.js`, and `multimedia/web/reading/views.py`.
- Must preserve genuine external-edit invalidation (`reading/R72`, `reading/R74`) and `PrivateHtmlCacheMiddleware` behaviour on `/`.

## Acceptance sketch

- Navigating between reading surfaces, opening from `/`, clicking Reload, and returning from edits or reorders in a single-operator session never raises `"This page was edited elsewhere."`.
- A genuine external write from another session still invalidates the open page within 10 s and Reload recovers cleanly.

## Links

- Spec: [302-stale-page-false-positives](../../specs/302-stale-page-false-positives/spec.md)
- Related items: ITEM-272
