---
id: ITEM-323
status: done
title: 'Custom error page is not centred on the page'
type: fix
priority: P2
effort: S
created: 2026-12-16
updated: 2026-12-16
spec: specs/301-error-page-centering
branch: fix/301-error-page-centering
pr: 760
issue: 759
closed_at: 2026-12-16
closed_reason: merged into develop via #760
bump: patch
release_version: 1.52.0
---

# ITEM-323: Custom error page is not centred on the page

## Summary

The site-wide custom error card (spec 294) hugs the left edge on desktop
widths instead of sitting centred in the viewport: `body` is a flex row for
the reading shell, so the standalone `main.maintenance` shrink-wraps to the
card and its centring rules have no width to centre in (measured 467px left
of centre at 1440×900). The fix grows the shared `.maintenance` shell
(`flex: 1`), which also centres the maintenance notice and the settings
sign-in screen. At the owner's gate-1 revision the card also drops its
"Back to home" link when the error is on `/` itself, where the link only
reloads the current page.

## Notes

- Mechanism and measured before/after geometry: spec 301 §UI/UX and research D001.
- Home-link rule and its CSRF boundary: FR-004 / research D002–D003.

## Acceptance sketch

- The served error card's centre coincides with the viewport centre (0px on
  both axes) at 1440×900 and 390×844, at the existing card size.
- An error answered for `/` renders no "Back to home" link; off-home errors
  keep it; statuses, JSON answers and DEBUG-on pages unchanged.

## Links

- Spec: specs/301-error-page-centering/spec.md
- Related items: ITEM-316 (spec 294, the custom error pages this centres)
