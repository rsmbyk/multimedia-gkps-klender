# Convergence: Only changed rows flash after an in-place update (spec 311)

**Spec**: `specs/311-in-place-changed-row-flash/spec.md`
**Passes**: 1 of 3

## Pass 1 — 2026-12-24

| Gap | Type | Requirement | Evidence |
| --- | --- | --- | --- |
| (none) | — | — | Every traceability row checked by its declared method; see evidence below |

**Checked**: every row of `plan.md`'s traceability table (FR-001–FR-006,
SC-001–SC-005, US1/AC1–4, US2/AC1–4) against the working tree —
`static/web/reading.js` (`quietRowSignature`, `quietRecords`,
`diffQuietGroup`), `static/styles/design/components.css` (enter-then-flash
rules), and `tests/e2e/test_inplace_updates.py` — each row by the method it
declared.

**Evidence**

- `test` rows for FR-001 / SC-001 / US1-AC1: fresh run of
  `tests.e2e.test_inplace_updates` — 17 tests OK. The module includes
  `test_edited_song_row_flashes_only_that_row`, which failed red before the
  normaliser (`['1', '2', '3'] != ['1']`) and asserts exactly one
  `row-flash` row plus a probe-identical neighbour.
- `test` rows for FR-002 / SC-002 / US2-AC1: `test_edited_entry_flashes_only_that_entry`
  passes; the edited entry is the only `tatib__flash` entry and the probe-marked
  neighbouring entry is the same DOM node.
- `test` rows for FR-003 / US1-AC3, US1-AC4 / US2-AC2: `test_edited_song_reorder_flashes_only_that_row`
  (the edited song moves to the top and neighbours' `data-o` changed while only
  the edited row flashes), `test_client_only_row_state_never_flashes_unchanged_rows`
  (quiet focus and tab state present before the save; only the edited row
  flashes), `test_edited_entry_label_flashes_only_its_contents_row` (only the
  row whose label changed flashes), and `test_deleted_entry_leaves_without_flashing_unchanged_rows`
  (renumbered contents row `e10` stayed unflashed and kept its node) all pass.
  The signature helper is `checked by inspection` against `research.md` D002:
  ignored attributes and classes, `data-o`, and contents `data-num` /
  `.songrow__c` are present at `reading.js:316-358`.
- `test` rows for FR-004 / SC-003 / US2-AC3: `test_added_entry_and_contents_row_enter_then_flash`
  passed after the CSS rules landed; the added entry carries
  `freshness-row-enter` and `tatib__flash` with computed `animationName`
  `freshness-row-in, tatibFlash` and `animationDelay` `0s, 0.18s`; its new
  contents link carries `row-flash` with `tatibRowFlash` at `0.18s`; existing
  entries and renumbered contents rows carry no flash and keep their nodes.
  `test_deleted_entry_leaves_without_flashing_unchanged_rows` and
  `test_added_entry_flashes_without_enter_under_reduced_motion` pass. The DOM
  split found at Implement (`freshness-row-enter` on the `li`, `row-flash` on
  the row link) is handled by `.freshness-row-enter .row-flash` in
  `components.css`; the stage entry carries both classes on its section and
  uses `.tatib__item.freshness-row-enter.tatib__flash`. Both satisfy the
  requirement; the plan's single-selector wording was a DOM-shape detail, not
  a behaviour gap.
- `test` rows for FR-005 / SC-004 / US1-AC2, US2-AC4: `test_second_song_save_flashes_only_the_newly_edited_row`
  and `test_second_entry_save_flashes_only_the_newly_edited_entry` pass; the
  row flashed by the first save carries no flash cue after the second save.
- `test` rows for FR-006: the existing tests in `test_inplace_updates.py`
  (node reuse, delete exit, added-entry enter/leave, reduced motion) pass
  unchanged, and `tests.e2e.test_editor.EditorE2ETests.test_a_created_template_restores_focus_to_its_row`
  passes in the regression sweep.
- `inspection` row for SC-005: targeted regression sweep ran 62 tests:
  `test_inplace_updates` (17), the editor focus test (1),
  `test_sidebar_keyboard`, `test_song_sort_retained`, `test_empty_date_group`
  and `test_navigation_pending` — 61 passed, 1 failed:
  `test_navigation_pending.NavigationPendingTests.test_media_library_direct_load_shows_a_loading_state`.
  That failure reproduces alone on the unmodified HEAD files (same assertion,
  `0 of 0 files shown` instead of `Loading files…`, `baseline-exit=1`), so it
  is a pre-existing environment failure unrelated to this slice. No full-suite
  result is claimed.
- `node --check static/web/reading.js` clean.

**Process note (not a behaviour gap)**: the shared signature helper in T003
ran before T004's US2 tests were written, so `test_edited_entry_flashes_only_that_entry`,
`test_edited_entry_label_flashes_only_its_contents_row` and
`test_second_entry_save_flashes_only_the_newly_edited_entry` passed on their
first run. The other three US2 tests failed red for the right reasons (added
entry not flashing, renumbered contents row flashing on delete, added entry
not flashing under reduced motion) and then passed after T005/T006. No test
was skipped or weakened.

**Outcome**: Converged — no gaps. No `## Phase N: Convergence` task appended.
Ready for Fold.

## Accepted gaps

| Gap | Type | Severity | Accepted on |
| --- | --- | --- | --- |
| (none) | — | — | — |
