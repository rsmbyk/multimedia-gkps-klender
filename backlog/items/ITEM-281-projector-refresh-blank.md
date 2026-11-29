---
id: ITEM-281
status: done
title: 'A refresh blanks the projector and freezes its words'
type: fix
priority: P0
effort: S
created: 2026-11-29
updated: 2026-11-29
spec:
branch: hotfix/1.37.18
pr: 669
issue: 668
closed_at: 2026-11-29
closed_reason: merged into main (PR #669)
bump: patch
release_version: 1.37.18
---

# ITEM-281: A refresh blanks the projector and freezes its words

## Summary

In production the projector loses its words whenever it refreshes itself: a save made in the same
browser, or a change made elsewhere that the 10 s version poll picks up, replaced the screen with the
empty notice — *Nothing to show yet: this Tata Ibadah has no items.* — after which a step moved the
position while the text stayed as it was. A projector opened with a service in its URL showed the old
service's words the same way.

## Notes

- Cause: the refresh re-read `window.location.href`. The projector window is an OBS source loading the
  bare `/projector`, and that page names no service — its data islands are empty by design — so the
  fresh HTML was an empty stage. Measured on the running app with service 315 (120 screens): one
  refresh took the stage to 0 screens with the notice shown, and a step to screen 40 left
  `data-current-screen="40"` with no words painted.
- The same defect kept a stale service: a projector opened at `?service=A` re-read A after the operator
  switched to B, so A's screens were painted at B's positions (measured: 81 screens of the old service,
  empty text at screen 40).
- Fix: the refresh path asks for the adopted service's own page (`/projector?service=<id>`), falling
  back to the address bar only when no service is on air. One function, `reflowUrl()`, in
  `static/web/projector.js`.
- The dock is not affected: it fetches `/projector?service=<id>` already.
- Verified after the fix on the branch: 120 screens before and after a same-browser refresh, the
  version poll picking up a server-side edit (version 1 → 2) with the words kept, and a step to screen
  40 painting that screen's text.

## Acceptance sketch

- A same-browser refresh leaves the stage, the screen and the words untouched.
- A version change made elsewhere arrives by the poll without blanking the stage or losing the place.
- A projector following a newly adopted service paints the new service's words at every position.

## Retraction note (1.37.20)

The address fix stays, but it was not the whole cause: adoption also has to record the service's
version, otherwise the poll keeps calling a bare window stale. See ITEM-283.

## Links

- Related items: [ITEM-274](ITEM-274-projector-version-aware-transitions.md), [ITEM-275](ITEM-275-dock-version-aware-transitions.md) (the refresh path this lands in).
