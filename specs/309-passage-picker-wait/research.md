# Research: Passage picker one-menu test waits by evaluate

**Spec**: `specs/309-passage-picker-wait/spec.md`
**Unknowns remaining**: 0

## D001 — Poll by `page.evaluate`, not by rAF `wait_for_function`

- **Decision**: `assert_one` polls `page.evaluate` for the visible-menu id
  list every 100 ms up to a 10 s deadline, failing with the ids seen.
- **Rationale**: measured 2026-12-23 in the failing context (module behind
  other tests under `scripts/run_e2e.py --workers 1`): the original
  rAF-polled `wait_for_function` timed out at 30 s on the first
  `assert_one('entry-book-menu')`, while an evaluate loop in the same
  context saw `['entry-book-menu']` on its first poll (and the correct
  single menu at every later step). Playwright's default rAF polling does
  not reliably fire for these pages in the lane; CDP-driven evaluate does.
  This installed Playwright has no `expect.poll`, hence the explicit loop.
- **Alternatives considered**: `polling=` interval/mutation on
  `wait_for_function` — mutation still rides page JS observers; interval
  polling is closer to the chosen loop but keeps the opaque timeout
  message. Locator-only assertions (`to_be_visible` + count) — rejected:
  the helper's comment records why (count and id must be read atomically;
  the menu can close between two reads on a loaded page).
- **Provenance**: research (measured runs logged in the session; module
  reproduced 3× in-lane before the fix, passed alone under both runners).
