# Tasks: Centre the custom error card on the page

**Spec**: `specs/301-error-page-centering/spec.md`
**Plan**: `specs/301-error-page-centering/plan.md`
**Verification split**: 5 test · 7 inspection · 0 manual

## Phase 1 — Setup

- [X] T001 Verify the targeted test lane runs in the slice worktree (`DJANGO_DEVELOPMENT_MODE=True ~/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test multimedia.web.tests.ErrorPageTests multimedia.web.tests.MaintenanceModeTests`) and record the baseline result before changing tests. Note: the centring and home-link preview edits are already in the tree (spec Assumptions); the baseline for the new tests is taken with those source edits stashed (T002).

## Phase 2 — US1 (P1) 🎯 MVP

**Goal**: The error card is centred at desktop and phone widths, carries no home link when the error is on `/` itself, and every other error behaviour (statuses, JSON branch, DEBUG-on pages) is unchanged.
**Independent test**: `ErrorPageTests` green including the two new at-home cases, and the live DEBUG-off probe showing dx/dy 0px at 1440×900 and 390×844.

- [X] T002 [US1] Write the failing tests first in `multimedia/web/tests.py::ErrorPageTests`: an error handler answered at `/` omits `Back to home`, and the same handler answered off-home keeps it (`FR-004`, `US1/AC4`, `SC-004`) — run with the preview source edits (`errors.py`, `error.html`) stashed and confirm red for the right reason (link present at `/`), then restore and confirm the test now exercises the fix.
- [X] T003 [US1] Land the preview edits as the implementation: `.maintenance { flex: 1 }` with its mechanism comment in `static/styles/design/components.css` (`FR-001`, `FR-002`), `error_home` context in `multimedia/web/errors.py` and the explicit-`False` link render in `multimedia/web/templates/reading/error.html` (`FR-004`) — no other file changes.
- [X] T004 [US1] Run the targeted lane (T001 command) green: new at-home cases, the whole `ErrorPageTests` class (JSON branch, DEBUG-on, unmatched-API) and `MaintenanceModeTests` (`FR-003`, `US1/AC3`).
- [X] T005 [US1] Re-run the live geometry probe against the DEBUG-off server from this worktree (collectstatic refreshed, server restarted for the Python change) at 1440×900 and 390×844 plus `/settings/`, and record the numbers in `converge.md`: card centre offsets 0px/0px, card box 473.75×361.59px, sign-in dx 0px / dy −28px (`FR-001`, `FR-002`, `US1/AC1`, `US1/AC2`, `SC-001`, `SC-002`, `SC-003`).

## Phase 3 — Polish & Delivery

- [X] T006 Create the board card for this slice (re-check the next free `ITEM-<n>` against `origin/develop` and sibling worktrees at creation time; expected `ITEM-323`, bump `patch`, branch `fix/301-error-page-centering`), its anchor issue once past `Speccing`, and its board row — same PR as the work, with the `In review` and `Done` moves at their delivery commits.
- [ ] T007 Run Converge (`converge.md`) against every row of Plan's traceability table, then Fold: modified `routing/R4` block in `docs/spec/routing.md` (centred card; home link omitted at `/`), `fold.md`, and the Fold commit with the declared `patch` bump applied pre-merge (`1.48.2` → `1.48.3`) and its `CHANGELOG.md` **[Unreleased]** line in the delivery commit. Push only on the owner's word.

## Phase 4 — Convergence

<!-- written by Converge only; absent until it runs -->
