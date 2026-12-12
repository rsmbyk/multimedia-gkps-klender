# Converge: Media Library file-row actions and click-to-preview (spec 282)

## Pass 1 — 2026-12-13

**Checked**: every row of `plan.md`'s traceability table against the working tree —
`static/styles/design/components.css`, `static/web/media-library.js`, and the test suites —
by the method each row declared.

**Evidence**

- `test` rows (31): `tests/e2e/test_media_row_actions.py` — 12 tests OK (15s), covering
  US1×3, US2×6, US3×7 ACs and FR-001–FR-009 / SC-001–SC-006 between them. Red was proven
  first: with the two static files stashed, the side-by-side and click-to-preview tests fail
  on the shipped layout (stacked buttons, dialog hidden); restored candidate turns the
  module green. Two keyboard tests carry bounded re-focus retries because a background
  status poll re-renders the list and can take the focus mid-walk (recorded in the test).
- Updated suites (FR-007/FR-008): `test_stage_keyboard` US4.4 rewritten to the one-stop
  list model — OK; the four resting-button click sites in `test_media_library` hover first —
  the share-CSRF, filter/sort/dialogs, refresh-never-moves and share-never-moves tests pass.
- `inspection` row FR-010: `git diff --stat` shows the static diff confined to the two
  files under the Media Library rows (162 insertions, 14 deletions across all tracked
  files including tests and board); no other surface's selectors or scripts move.
- Gate-1 probe numbers (`preview/probe.py`, run `after3`/`after4`) checked by inspection
  against the shipped CSS/JS: boxes, opacities, tokens, touch and keyboard readouts match
  `spec.md §UI/UX`.
- Neighbouring suites run in the same pass (`test_navigation_pending`,
  `test_media_age_buckets`, `test_enter_delete_confirm`, full `test_media_library` /
  `test_stage_keyboard`): the failures there — age-bucket headings (date-dependent
  fixtures), two 3px geometry reads, the direct-load loading text, the placeholder origin,
  and the 19.99px media-entry spacing — fail identically with the candidate stashed.
  They are pre-existing on the base commit (the spacing read is board ITEM-156), not gaps
  in this slice: no row of the traceability table is `missing`, `partial`, `contradicts`
  or `unrequested`.

**Outcome**: Converged, pass 1 of 3. No convergence tasks appended; nothing for the owner
to accept or reopen. Pre-existing reds above stay on the board as their own cards.
