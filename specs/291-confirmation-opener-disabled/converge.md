# Convergence: Confirmation buttons stay enabled while their dialog is open (spec 291)

**Spec**: `specs/291-confirmation-opener-disabled/spec.md`
**Passes**: 1 of 3

## Pass 1 — 2026-12-14

**Checked**: every row of `plan.md`'s 37-row traceability table against the
working tree — `static/web/editors.js`, `generate.js`, `entries.js`,
`preview.js` and `media-library.js`, plus the five new E2E files — by the
method each row declared. No stylesheet was touched and no endpoint or
template changed.

**Evidence**

- `test` rows (US1–US6, FR-001–FR-003, SC-001/002/004/005): the full lane of
  20 new tests passes, with six template-suite neighbours also green (26 tests
  total, `OK`). Every changed behaviour was red before its fix:
  - copy/generate opener locks: 7 tests failed on the base with `unexpected
    value "enabled"` while the confirmation was up;
  - sidebar delete, preview mode switch, Media Library Remove opener locks and
    all failed-accept locks: 11 tests failed on the base with the same
    enabled-state assertion (two of those were network-stub edge cases that
    needed corrected stubs, then went red for the missing lock);
  - after each module change the same tests went green.
- `test` guards that were green on the base, proven able to fail by mutation:
  - `test_invalid_create_never_locks`: adding `createButton.disabled = true`
    to Generate's validation early return made it fail with `unexpected value
    "disabled"`; the mutation was reverted and the test went green again.
  - `test_a_re_rendered_fragment_starts_unlocked`: adding a delayed re-disable
    of a fresh `[data-copy-open]` made it fail with `unexpected value
    "disabled"`; the mutation was reverted and the test went green again.
  A 150ms settle was added to the fragment test so the mutation is observable;
  the unmutated code stays green.
- `test` neighbour row (SC-003): the six named template-dialog tests pass
  (copy accept, settle-then-create, Escape, dirty guard, Cancel, scrim).
- `inspection` rows (FR-004/005, SC-006, UI/UX): `git diff --name-only` lists
  only `backlog/board.md` and the five changed scripts; no `static/styles/**`,
  `songs_verse.js` or `obs-dock.js` path appears. The static preview's specimens
  cover all five openers and six failed accepts. Focus behaviour is unchanged:
  no focus-management call was added to any close path.
- `manage.py makemigrations --check --dry-run` reports no changes; `node --check`
  is clean on all five scripts; `git diff --check` is clean.

| Gap | Type | Requirement | Evidence |
| --- | --- | --- | --- |
| _(none)_ | — | — | every traceability row checked by its declared method |

**Outcome**: Converged — nothing remains. No `## Phase N: Convergence` tasks
appended. Ready for Fold.
