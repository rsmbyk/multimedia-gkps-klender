---
id: ITEM-325
status: done
title: 'Search results layout, right-side corpus filter, and top-bar placeholder'
type: feat
priority: P1
effort: M
created: 2026-12-16
updated: 2026-12-25
spec: 303-search-results-placeholder
branch: feat/303-search-results-placeholder
pr:
issue: 1006
closed_at: 2026-12-25
closed_reason: Implemented on develop via 81a7f6a8 (spec 303), landed as a direct commit with no PR
bump:
release_version: 1.52.0
---

# ITEM-325: Search results layout, right-side corpus filter, and top-bar placeholder

## Summary

Revamp the search results page (`[data-home="results"]`) and its loading placeholder (`#pvPh-results`): shift the search bar and search results column left and centre them within the main area alongside a right-side control column that filters results to show either All, Bible (`Alkitab`), Songs (`Kidung`), or Services (`Tata Ibadah`), and update `#pvPh-results` to match that layout with the top search bar prefilled with the active query above the pure results skeleton.

## Notes

- Expanded at Gate 1 (2026-12-16) on owner request so the real search results layout (right-side corpus filter + left-shifted centred search/results area) and `#pvPh-results` loading placeholder ship together with 0px layout shift.
- `#pvPh-results` in `static/web/reading.js` currently omits the top `.search-home` bar, and `kind: 'search'` / `historyKind('/search/')` fall through to `#pvPh-bible`.
- `SearchView` (`multimedia/web/reading/views.py`) and `search.html` currently render all matching groups (`bible`, `songs`, `tatib`) without a source filter control; `reading/R15` pins the compact bar's vertical top offset (`46px` desktop / `82px` phone).

## Acceptance sketch

- On the search results page, the top search bar and results list sit centred in the main left/centre area beside a right-side control column with corpus filtering (All / Bible / Songs / Services).
- `#pvPh-results` matches the revamped search results layout (interactive top search bar with query, results skeleton beneath, and right-side control column) within `1px` across `landing`, `results`, and `reading` origins.
- Submitting `#globalSearch`, clicking `#railSearch` with a saved query, refreshing `/search?q=...`, and traversing Back/Forward history all display `#pvPh-results` seeded with the query, while clicking `"Show more"` keeps results visible with the 3px bar and locked link.
- Empty search landing (`/` and `#pvPh-search-home`) keeps `reading/R15` vertical/horizontal centring unchanged.

## Links

- Spec: [303-search-results-placeholder](../../specs/303-search-results-placeholder/spec.md)
- Related items: ITEM-260, ITEM-317
