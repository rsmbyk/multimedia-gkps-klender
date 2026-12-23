---
id: ITEM-333
status: backlog
title: 'Modal keyboard verse-All test flakes in its module batch'
type: fix
priority: P1
effort: S
created: 2026-12-23
updated: 2026-12-23
spec:
branch:
pr:
issue: 979
closed_at:
closed_reason:
bump:
release_version:
---

# ITEM-333: Modal keyboard verse-All test flakes in its module batch

## Summary

`test_all_stays_a_stop_when_every_verse_is_selected`
(`tests/e2e/test_modal_keyboard.py`) passes alone but errors in its module
batch on this machine: the click on `[data-verse-all]` times out because a
`.editor__songgroup-label` intercepts pointer events after scroll-into-view.
The same failure, with the same trace, reproduces on unmodified `develop` —
it is pre-existing and unrelated to spec 308, on whose branch it was found.

## Notes

- Evidence, 2026-12-23, this machine: alone on `feat/308-…` passed twice
  (~9 s) and failed once (38 s, the 30 s locator timeout); alone on
  `develop` passed twice; inside the 6-test module it failed on both trees
  with the identical interception by the song-group label.
- Passes finish in ~9 s; failures burn the full 30 s click timeout waiting
  for the label to stop intercepting — a scroll/settle race in the test's
  path (open song modal → pick song → Escape ×3 → click All), most likely
  fixed by settling the modal scroll before the click rather than by any
  product change.
- Found while proving the full suite after spec 308: the parallel e2e lane
  (4 workers) showed 8 timeout-class failures, all passing serially except
  this one in batch context; at 2 workers, 4 remained and this was one.

## Acceptance sketch

- The full `test_modal_keyboard` module passes serially on this machine in
  repeated runs (no click-interception timeout), with no product-code change
  unless the diagnosis proves one necessary.

## Links

- Related items: ITEM-331 (spec 307, red-suite cleanup — this flake survived it locally)
- Related specs: none yet; a test-only fix slice may declare `bump: none`
