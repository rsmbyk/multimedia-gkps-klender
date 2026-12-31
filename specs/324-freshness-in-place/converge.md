# Converge: freshness updates the page in place (spec 324)

**Spec**: `specs/324-freshness-in-place/spec.md` · **Branch**: `feat/324-freshness-in-place`
**Plan**: `plan.md` · **Tasks**: `tasks.md`

## Pass 1 — 2026-12-31

### Verification

| Set | Command | Result |
| --- | --- | --- |
| E1 `tests/e2e/test_freshness_in_place.py` (15) | `manage.py test tests.e2e.test_freshness_in_place` | **OK** |
| E2 `tests/e2e/test_freshness_fallback.py` (5) | `manage.py test tests.e2e.test_freshness_fallback` | **OK** |
| E3 `tests/e2e/test_editor_conflict_reopen.py` (4) | `manage.py test tests.e2e.test_editor_conflict_reopen` | **OK** |
| R `tests/e2e/test_live_reading_freshness.py` (14, 7 rewritten) + guard `tests.e2e.test_text_screen_breaks` | `manage.py test tests.e2e.test_live_reading_freshness tests.e2e.test_text_screen_breaks` | **16 OK** |
| U `tests/test_freshness_js.py` (14) | `manage.py test tests.test_freshness_js` | **OK** (no pin needed changing: the harness stubs `gkpsNavigate` only after the mismatch, where the update falls back to `invalidate()` because no navigation API exists) |
| Guards `tests.e2e.test_navigation_freshness` + `tests.e2e.test_sidebar_save_freshness` (9) | `manage.py test tests.e2e.test_navigation_freshness tests.e2e.test_sidebar_save_freshness` | **OK** |

Run on Python 3.11 / Django 5.2 / Playwright 1.66 (the pinned CI venv is not installed on this
machine).

### INSP-1 — diff scope

Only `static/web/freshness.js`, `static/web/editors.js`, `multimedia/web/templates/reading/base.html`
(cache busters only: `freshness.js?v=3`, `editors.js?v=7`), the tests and the spec/board docs
changed. No endpoint, route, model, migration or payload key; no storage added (data-model I1–I8).

### INSP-2 — the Fold diff

`docs/spec/reading.md` R72 rewritten (an open page updates itself in place; badge while updating;
dialogs stay, removed-entry dialog closes; conflict re-open; failed-fetch fallback; retry;
Reload), R74 rewritten (badge announces the update and reloads in the fallback), R96 parenthetical
(the undo pill hides while the badge shows, including while an update announces itself); R100
unchanged and consistent (the in-place update is a same-target re-render: no cue — pinned by E1's
place/undo test).

### Deviations recorded

| ID | Kind | Deviation | Disposition |
| --- | --- | --- | --- |
| G1 | implementation detail | The failed-update fallback is decided only once no stage navigation is in flight (`settleFailedUpdate`, checking `.stage[aria-busy="true"]` up to ~2 s). reading.js cancels an active fetch when the operator starts a new stage navigation, so a superseded update resolves `false` while the old page is still live; invalidating there made the next poll's retry cancel the operator's own navigation. | Recorded in research D001/D005 notes and code comments; pinned by `E1::test_navigating_away_discards_the_update_answer`. |
| G2 | implementation detail | The conflict re-open captures typed values while the dialog is busy (`setDialogBusy` disables the fields during the save), so the capture includes disabled fields; after the fresh form renders and is wired (`editor:rendered`), the values are restored and input/change events fire so the save gate re-enables. | Recorded in research D008; pinned by E3. |
| G3 | test expectation | The disabled-control probes exclude the hidden undo/redo pill buttons inside `#read` (always `disabled` at rest, hidden). | E1/E2/R probes count `button:not(#readingHistory button)`. |
| G4 | test expectation | R's fixture sets the service version to 5 in the DB while the Python object keeps 1; the rewritten R tests wait for 5/6 explicitly. | Recorded here. |
| G5 | note | One batch failure (`test_dialog_closes_when_its_entry_is_removed`) passed alone and in the full E1 re-run (15/15); a timing flake under batch load, the behaviour confirmed by a probe (dialog closed, version 6, pks ['2']). | Recorded here. |

### Gaps

none.

### Manual look (T034)

Not executable in this environment (needs a second client / real network). Recorded as unrun: two
browsers on the same reading page, edit in one and watch the other update in place with the
badge; a dialog open during the edit stays with its typed text; a save from it is refused and
re-opens with the fresh content; blocking the network for one poll falls back to the stale badge;
unblocking updates in place on the next poll.
