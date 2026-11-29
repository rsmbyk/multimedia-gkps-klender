---
id: ITEM-283
status: done
title: 'A bare projector is current from adoption, not from its address'
type: fix
priority: P0
effort: S
created: 2026-11-29
updated: 2026-11-29
spec:
branch: hotfix/1.37.20
pr:
issue: 673
closed_at: 2026-11-29
closed_reason: merged into main (PR #674)
bump: patch
release_version: 1.37.20
---

# ITEM-283: A bare projector is current from adoption, not from its address

## Summary

The service page's "Open projector window" control opens the bare `/projector`. That page names no
service, so its `data-page-version` was 0. Once it adopted a service in place, the 10 s version check
compared the server's real version with 0, called it changed on every tick, and refreshed from the
address — the empty page — wiping the stage. With no screens left, a step moved the shared position
with nothing to paint. The cycle repeated forever; no save was needed.

## Notes

- Root fix in `static/web/projector.js`: `adoptService()` sets `pageVersion` (and the body attribute)
  from the service page it just parsed, so the projector starts current even at a bare address.
  The refresh already reads `/projector?service=<id>` for the service on air (ITEM-281).
- The dock's and overlay's 10 s polls are restored (ITEM-282 retracted): neither produced a
  reproducible freeze; the reported symptom was the projector's empty stage.
- Reproduction on 1.37.17 (bare window, no writes at all): 120 screens for 8 s, then 0 screens with
  the empty notice on the first poll tick, and 0 for every tick after. With this fix and the same
  tick: 120 screens, version tracked 0 → 5, no refetch without a change.
- New regression test `test_a_bare_projector_does_not_refetch_without_a_change` failed on the old
  code (`'0' != '5'`); the 18-test live-display module passes with the fix.

## Acceptance sketch

- A projector opened at the bare address that adopts a service keeps its screens across poll ticks.
- No `/projector?service=` fetch occurs without a real version change.
- The dock and overlay still run their 10 s checks.

## Links

- Retracts the poll pause in [ITEM-282](ITEM-282-polls-paused.md); builds on [ITEM-281](ITEM-281-projector-refresh-blank.md).
