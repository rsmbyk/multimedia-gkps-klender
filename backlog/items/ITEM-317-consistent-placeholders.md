---
id: ITEM-317
status: done
title: 'Consistent placeholders across load methods'
type: fix
priority: P1
effort: M
created: 2026-12-14
updated: 2026-12-14
spec: 295-consistent-placeholders
branch: feat/295-consistent-placeholders
pr: #749
issue: #748
closed_at: 2026-12-14
closed_reason: merged into develop (PR #749)
bump: patch
release_version: 1.52.0
---

# ITEM-317: Consistent placeholders across load methods

## Summary

A view, page or list should show the same placeholder for a destination no matter how that
destination was requested: an in-app refresh, a rail or sidebar click, a search-result click,
or a list reload. Today the same page shows different placeholders depending on the path: a
same-page refresh of a Bible chapter shows a generic "Loading…" Bible skeleton with no title,
while a sidebar click to the same chapter shows "Kejadian 1" with the chapter number; a song
opened from search results shows a Bible skeleton instead of a song skeleton; and a direct
Media Library load shows an empty-state spinner while the rail click shows three file
skeletons. A list-only reload showing a bar on the list with no stage placeholder is correct
for a list-only fetch; the defect is the same destination looking different when a method does
write the stage, or when a list-only fetch is mixed with a stage fetch.

## Notes

- Reproduced with Playwright against the live reading shell with route delays: `/bible/1/1/`
  refresh (generic unseed placeholder), `/bible/1/1/` from the sidebar ("Kejadian 1" seeded
  placeholder), a song result from search (`/songs/1823/`) showing a Bible placeholder, and
  `/media-library/` direct vs rail.
- Card identity: ITEM-317 — ITEM-316 was already used by spec 294 (custom error pages,
  PR #747) at delivery; renumbered to the next free ID before push.
- Spec 243 (`reading/R61`) covers rail/sidebar fetches that write the stage; spec 245
  (`reading/R62`) covers the Search/Media Library rail tiles; spec 258 covers freshness and
  list sync; spec 293 (R61 modification) covers same-page saves reconciling in place with no
  placeholder.
- The missing case is the same destination reached by a different path: a refresh of the open
  page, a search-result click into a song/service, and a list reload mixed with a stage fetch.
- Decided with the owner (2026-12-14): a full browser reload (F5) is out of scope; the
  server-rendered first document is the real page. A save-triggered refresh (spec 293) stays
  placeholder-free. Only user-initiated in-page loads are in scope.

## Acceptance sketch

- The same destination reached by refresh and by sidebar click shows the same placeholder
  anatomy, same seeded title/number, and the same clear-on-arrival behaviour.
- A song or service opened from a search result uses the song/service placeholder anatomy and
  seed, not a Bible one.
- A list reload shows the list's own bar consistently with the sidebar click that first opened
  that list; a list-only fetch leaves the stage untouched and adds no stage placeholder.
- A full page load is out of scope: the server-rendered page is the real page and shows no app
  placeholder. A save-triggered refresh stays placeholder-free (spec 293).
- No lock, bar, `aria-busy` or placeholder residue after settlement or failure; no endpoint,
  schema or navigation-destination change.

## Links

- Spec: 295-consistent-placeholders
- Related items: ITEM-258, ITEM-260, ITEM-314