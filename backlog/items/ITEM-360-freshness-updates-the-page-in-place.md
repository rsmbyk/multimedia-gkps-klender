---
id: ITEM-360
status: done
title: 'A page that changed elsewhere updates itself in place instead of going stale'
type: feat
priority: P2
effort: M
created: 2026-12-31
updated: 2026-12-31
spec: specs/324-freshness-in-place
branch: feat/324-freshness-in-place
pr: 1039
issue: 1038
closed_at: 2026-12-31
closed_reason: merged into develop via #1039
bump: patch
release_version:
---

# ITEM-360: A page that changed elsewhere updates itself in place instead of going stale

## Summary

When another computer or tab edits the service, template or song the operator has open, the
open page goes stale: its dialogs close, every control on the reading stage is disabled and a
top-centre badge says the page was edited elsewhere, with a Reload button that re-fetches the
page and swaps the content in place (spec 258, `reading/R72`, `reading/R74`). The owner wants the
page to update its own contents in place with the new page instead of invalidating it — the
operator keeps working on the current page and simply sees the new content.

## Notes

- Owner request (2026-12-31): "i want to change (revamp) the behavior of the freshness. instead
  of invalidating the page, i want it to update the contents of the current page in-place with
  the new one".
- Today (`static/web/freshness.js`, spec 258): `pollPage()` compares the polled version with
  `#read`'s `data-page-version`; on a difference it calls `invalidate()` — sets
  `document.documentElement.dataset.pageStale = 'true'`, closes every open `dialog`, disables
  every enabled `button` in `#read` (`data-freshness-disabled`), and shows `#freshnessBadge`.
  The badge's Reload button calls `gkpsNavigate(pathname + search, {kind: 'refresh'})`, which
  re-fetches the URL `no-store` and swaps the page in place (`applyPage`) without a browser
  reload; `clearStale()` runs when that refresh lands (`shell:page` with a stage-reset kind).
  `freshness:baseline` and `freshness:write` events from the reorder and verse scripts keep the
  baseline in step; `editor:saved` fences polls during a save refresh.
- The quiet in-place refresh already exists: the `pageshow` persisted path calls
  `gkpsNavigate(location.pathname + location.search, {kind: 'refresh', quiet: true,
  skipHistory: true, forceServer: true})` and clears stale on success.
- The spec (`reading/R72`, `reading/R74`) states the invalidation behaviour; the fold will
  rewrite them and any sentence that names the stale badge (target cue, undo pill, history).
- Scope: service, template and song reading pages — the three kinds `/freshness/page/` tracks
  (`TRACKABLE_KINDS`). Sidebars already reconcile in place (`reading/R73`) and are untouched.

- Push 2026-12-31: PR #1039 opened as a draft on `develop` with `Refs #1038`; the card moves to `In review` with the PR number (C-BOARD-GIT).

## Acceptance sketch

- When the server's version of the open service (or template or song) moves ahead, the page
  fetches its own URL and swaps in the fresh content in place within one poll — no stale badge,
  no disabled controls, no browser reload, the operator's place on the stage kept.
- While a dialog is open, the update waits until it closes (ask the owner — Clarify).
- When the in-place update cannot be fetched (offline / error), the page keeps its content and
  retries on the next poll; the Reload badge is a fallback notice only (ask the owner —
  Clarify).
- In-flight polls, save refreshes, pending writes and reorders keep their fences: no update
  during a write, no false update on malformed payloads.

## Links

- Spec: specs/324-freshness-in-place/spec.md
- Related items: ITEM-… (spec 258 freshness)
