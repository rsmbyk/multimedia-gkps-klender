# Convergence: In-place list updates after add/edit/delete (spec 290)

**Spec**: `specs/290-in-place-list-updates/spec.md`
**Passes**: 1 of 3

## Pass 1 — 2026-12-14

**Checked**: every row of `plan.md`'s traceability table (FR-001–FR-008,
SC-001–SC-004) against the working tree — the `quiet` navigation and the
reconciler diff in `static/web/reading.js`, exit-then-remove in
`static/web/editors.js`, the `data-sha` reconciler in
`static/web/media-library.js`, `.row-exit` in
`static/styles/design/components.css`, and `tests/e2e/test_inplace_updates.py`
— each row by the method it declared.

**Evidence**

- `test` rows (FR-001/SC-001): fresh run this pass —
  `tests.e2e.test_inplace_updates` **7 tests OK**. The frame sampler in the
  song-edit, entry-add, entry-edit and entry-delete tests recorded zero
  `.pv-placeholder`, zero `.pv-stagebar` and zero stage `aria-busy` samples
  from save to settled.
- `test` rows (FR-002/SC-002): probe-marked neighbour nodes are the identical
  DOM node (`===`) after a song save, after an entry delete (stage) and for a
  Media Library survivor — all in the same 7-test run.
- `test` rows (FR-003/FR-004/SC-003): the added entry carries
  `freshness-row-enter`, the edited stage entry carries `tatib__flash`, the
  edited sidebar row carries `row-flash`, the deleted sidebar row and the
  removed library row are observed carrying `row-exit` before removal.
  Neighbour sliding itself is `checked by inspection`: the quiet diff FLIPs
  moved rows in `reading.js` (`flipQuietRow`, transform-only, 200ms
  `--ease-timing`) and the library FLIPs survivors in `flipMovedSurvivors`;
  no test asserts the mid-flight transform value.
- `test` row (FR-005): `test_media_library_remove_exits_only_that_row_and_survivors_keep_their_nodes`
  passes (exit class observed, survivor node identical, count 2 of 2).
  Changed-row updates ride the signature stored on each row element
  (name/family/size/dates, service uses, protection, cloud state, upload
  progress) — `checked by inspection` for the share case, which no new test
  drives. First paint into an empty list gets no enter class; the spec 283
  poll guard is untouched.
- `test` rows (FR-006): fresh run — `test_song_sort_retained` +
  `test_empty_date_group` **10 tests OK** (sort retention R57 and R64 group
  retirement both hold through the quiet refresh).
- `test` row (FR-007): `test_in_place_changes_are_instant_under_reduced_motion`
  passes — under emulated reduced motion the deleted song row is gone with no
  `row-exit` anywhere, and the added entry carries no enter class. The
  library's instant path (`scheduleRowExit` reduced branch) is
  `checked by inspection`.
- `test` row (FR-008): `test_navigation_pending` ran 24 tests with 3 failures
  (two 1px placeholder-origin metrics, one media loading-line timing). All
  three reproduce identically on an untouched worktree at baseline
  `a59e5baf` without this slice's changes, so they are pre-existing
  environment failures, not regressions from the quiet flag; destination
  placeholder behaviour is otherwise intact (21/24 pass, including the
  rail/row destination assertions).
- `inspection` row (SC-004): the sibling modules named in `quickstart.md`
  were run targeted, during Implement and re-run fresh where clean:
  `test_inplace_updates` 7 OK and `test_song_sort_retained` +
  `test_empty_date_group` 10 OK this pass. `test_editor` + `test_entries`
  (64 tests, 7 failures + 15 errors) and `test_media_library` (66 tests,
  3 failures) show failures that reproduce on the same baseline tree
  (spot-checked subset: identical 3 failures + 3 errors on baseline), so no
  new regression is attributable to this slice — and no full-suite claim is
  made from targeted runs. This closes analysis finding A3: the duplicate
  `row-flash` from the quiet diff and `restoreRequestedFocus` changes no
  assertion outcome versus baseline.
- `node --check` clean on all three changed JS files.

| Gap | Type | Requirement | Evidence |
| --- | --- | --- | --- |
| A deleted stage entry gets no self-fade on the refresh path; only its neighbours slide (analysis A1) | `partial` | FR-003 / US2-AC3 | `analysis.md` A1 disposition: accepted as scoped by the owner at Gate 2 (2026-12-14). Sidebar rows (`editors.js` exit-then-remove) and library rows (own reconciler) fade-then-remove; entries leave at reconcile removal with neighbour FLIP. |
| Neighbour FLIP mid-flight transform and the library share-row update are verified by inspection, not asserted by a test | `partial` (verification only) | FR-003, FR-005 / US3-AC2 | Code paths present (`flipQuietRow`, `flipMovedSurvivors`, signature rebuild in place); declared methods still hold — the tests assert the settled state those rows declare. |

**Outcome**: Converged with the one accepted gap above (A1, owner-accepted at
Gate 2) and one verification-only partial. No `## Phase N: Convergence` tasks
appended — no code-at-fault gap remains. Ready for Fold; Fold writes R85 to
the accepted scope (entries FLIP-only) and records A1 under accepted gaps.

## Accepted gaps

| Gap | Type | Severity | Accepted on |
| --- | --- | --- | --- |
| Entry self-fade on the refresh path (A1) | `partial` | MEDIUM | 2026-12-14, owner at Gate 2 (`analysis.md`) |
