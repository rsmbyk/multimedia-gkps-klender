---
id: ITEM-334
status: done
title: 'Passage picker one-menu test times out in the runner lane'
type: fix
priority: P1
effort: S
created: 2026-12-23
updated: 2026-12-23
spec: 309-passage-picker-wait
branch: fix/309-passage-picker-wait
pr: 981
issue: 980
closed_at: 2026-12-23
closed_reason: merged into develop via #981
bump: none
release_version: 1.52.0
---

# ITEM-334: Passage picker one-menu test times out in the runner lane

## Summary

`test_only_one_picker_menu_is_open_at_a_time`
(`tests/e2e/test_passage_search_pickers.py`) times out after 30 s at its
first `assert_one('entry-book-menu')` whenever it runs behind other tests in
the `run_e2e.py` lane (4 workers, 2 workers, and 1 worker all reproduced),
while passing alone under both runners and serially as a full module via
`manage.py test`. Diagnosis (2026-12-23): polling the menus by
`page.evaluate` finds exactly the expected menu within 500 ms in the same
lane context — the product behaviour is right; the test's
`wait_for_function` (requestAnimationFrame polling by default) does not
observe it there. Fix: poll by evaluate with a deadline, keeping the
count-plus-id atomic read the helper exists for.

## Notes

- Failure shape: `TimeoutError: Page.wait_for_function` at the first
  `assert_one` call; no DOM state was captured by the original wait.
- This installed Playwright has no `expect.poll`, so the fix polls
  `page.evaluate` in a bounded loop instead.
- Test-only change: no product code, no behaviour delta (spec 309).
- Sibling flake ITEM-333 (modal keyboard) is a different failure (click
  interception after scroll) and stays carded separately.

## Acceptance sketch

- The passage pickers module passes under `scripts/run_e2e.py --workers 1`
  in repeated runs, and the single test still passes alone serially.

## Links

- Spec: [309](../../specs/309-passage-picker-wait/spec.md)
- Related items: ITEM-333 (modal keyboard flake)
