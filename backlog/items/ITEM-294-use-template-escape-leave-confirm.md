---
id: ITEM-294
status: superseded
title: 'Use template leave confirmation does not appear on Escape'
type: fix
priority: P1
effort: S
created: 2026-12-11
updated: 2026-12-25
spec:
branch:
pr:
issue: 959
closed_at: 2026-12-25
closed_reason: Red gone on develop (sweep 2026-12-25)
bump:
release_version:
---

# ITEM-294: Use template leave confirmation does not appear on Escape

## Summary

In `tests.e2e.test_use_template_progress`, `test_cancel_backdrop_and_escape_each_show_the_
leave_confirm` fails on its `how='escape'` subTest: after settling a slot and pressing Escape
in the Use template (Generate) modal, the `[data-generate-leave]` layer stays `hidden` instead
of appearing. Cancel and backdrop routes pass in the same test. Reproduced identically on
unmodified `develop`: spec 274's T002 baseline (32 tests, this the only failure) and its T007
rerun after the slice (34 tests, same failure). Root cause not yet diagnosed; do not assume it
is the worktree environment without checking CI.

## Notes

- **2026-12-19 — spec 307 evidence:** `generate.js` now ignores `dialog[open].closing` when
  deciding who owns Escape, so a closing entry editor no longer swallows the leave confirmation;
  `test_use_template_progress` ran 18/18 OK. Proposed for owner closure at slice review; status
  left as-is per BRD-11.

- Accepted Converge gap G1 of spec 274 (see its `converge.md`); per C-SDD-BOARD an accepted
  gap becomes a new card rather than widening the finished slice.
- Likely seams to check first: `generate.js`'s capture-phase Escape handler (live modal
  resolution, the `dialog[open]` count guard) and whether the entry editor dialog is still
  counted open at the moment Escape lands after a slot save.
- The Cancel route is the workaround in the product today: the confirmation, Discard included,
  is reachable without Escape.

## Acceptance sketch

- The named test passes on all three routes (cancel, backdrop, escape) in this environment.
- No change to what Escape does on a clean modal or with layers open (spec 67/167 semantics
  stay as they are).

## Links

- Spec: [274 — Discard Use template progress](../../specs/274-discard-use-template-progress/spec.md) (origin: its Converge gap G1)
- Related items: ITEM-270 (Use template progress survives a close)
