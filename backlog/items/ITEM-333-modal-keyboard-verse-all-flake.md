---
id: ITEM-333
status: done
title: 'Modal keyboard verse-All test flakes in its module batch'
type: fix
priority: P1
effort: S
created: 2026-12-23
updated: 2026-12-25
spec:
branch: fix/333-verse-all-flake
pr: 995
issue: 979
closed_at: 2026-12-25
closed_reason: merged into develop (PR #995)
bump: none
release_version: 1.53.0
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

- Root cause (2026-12-25): the song picker reopened its list after the test's
  Escape ×3. The picker's input `focus` handler called `showMenu()` on the
  refocus the Escape sequence triggered, and the reopened list covered the
  verse panel's All button. The `.editor__songgroup-label` the earlier note
  named was a symptom of that reopened list, not a scroll/settle race. The
  diagnosis therefore proved a product change necessary after all.
- Fix (`static/web/entries.js`, song picker): an Escape that closes the list
  sets `suppressOpenOnFocus`, so the next focus does not reopen it; the flag
  clears on the next real interaction (click on the search, typing, Arrow /
  Enter, or any click outside the list) so normal opening still works.
- Verified 2026-12-25, this machine: `test_all_stays_a_stop_when_every_verse_is_selected`
  6× serially OK; full `test_modal_keyboard` module 6× (6 tests) OK;
  `test_song_entry_pickers` (15) and `test_entries` (16) OK.
- Evidence, 2026-12-23, this machine: alone on `feat/308-…` passed twice
  (~9 s) and failed once (38 s, the 30 s locator timeout); alone on
  `develop` passed twice; inside the 6-test module it failed on both trees
  with the identical interception by the song-group label.
- Passes finish in ~9 s; failures burn the full 30 s click timeout waiting
  for the label to stop intercepting — the earlier note called this a
  scroll/settle race in the test's path (open song modal → pick song →
  Escape ×3 → click All) and guessed a test-side settle; that guess is
  superseded by the root cause above.
- Found while proving the full suite after spec 308: the parallel e2e lane
  (4 workers) showed 8 timeout-class failures, all passing serially except
  this one in batch context; at 2 workers, 4 remained and this was one.

## Acceptance sketch

- The full `test_modal_keyboard` module passes serially on this machine in
  repeated runs (no click-interception timeout), with no product-code change
  unless the diagnosis proves one necessary. → Met: the diagnosis proved the
  picker reopening was the cause, so the picker fix is the product change.

## Links

- Related items: ITEM-331 (spec 307, red-suite cleanup — this flake survived it locally)
- Related specs: none yet; a test-only fix slice may declare `bump: none`
