# Quickstart: upload progress and control (spec 321)

**Spec**: `specs/321-upload-progress-and-cancel/spec.md`
**Contracts**: one new internal endpoint, `GET /media-library/cloud/config/` (`contracts/README.md`);
**Data model**: n/a, invariants only (`data-model.md`)

## Prerequisites

- Static preview: any desktop browser; nothing to install.
- E2E modules (after Implement): the repo venv with Django and Playwright (Python) plus its
  Chromium (`pip install -r requirements-dev.txt`, `playwright install chromium`). The new
  modules drive the existing media harness in `tests/e2e/test_media_library.py` (a stub companion
  or a route-intercepted page); no live companion and no database service are needed —
  `scripts/run_e2e.py` uses SQLite when `DATABASE_URL` is unset.
- Unit tests: the companion tests need no R2 account — the upload loop is exercised against a
  local HTTP listener (the shape `TransferPlanTests` already uses).

## Setup

```sh
git worktree list   # the slice lives in the feat/321-upload-progress-and-cancel worktree
```

## Run

```sh
# static preview (no server): open the file directly
#   specs/321-upload-progress-and-cancel/preview/index.html
# unit tests (companion loop, config endpoint) after the Implement tasks add them:
.venv/bin/python manage.py test multimedia.test_local_media multimedia.web.test_media -v 2
# targeted E2E after the Implement tasks create the modules:
.venv/bin/python scripts/run_e2e.py tests.e2e.test_media_entry_save_progress tests.e2e.test_media_library_share_progress -v 2
```

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Preview states (`## UI/UX`) | open `preview/index.html`, toggle "See production (before)" | after: Save → `Saving…` → `Uploading… N%` → `Saving…` → close, Cancel disabled, backdrop/Escape inert, choose buttons + file input + picker rows disabled, a forced row click and a drop ignored; before: button stays `Save`, Cancel opens the confirmation, a library pick opens the file mid-save; Share online → pending ring at once → determinate ring → cancel disabled at once → Share again |
| Save progress and the non-cancellable, non-replaceable save (SC-001–SC-003, SC-009–SC-011) | `.venv/bin/python scripts/run_e2e.py tests.e2e.test_media_entry_save_progress -v 2` | green after the entry tasks; red before (label stays `Save`, Cancel enabled, confirmation opens, picker rows enabled) |
| Share online ring and cancel (SC-004–SC-007) | `.venv/bin/python scripts/run_e2e.py tests.e2e.test_media_library_share_progress -v 2` | green after the row tasks; red before (no pending ring until the poll, cancel waits for the poll, ring element replaced across polls) |
| Companion cancel bound (SC-006 unit) | `.venv/bin/python manage.py test multimedia.test_local_media -v 2` | after cancel is set the upload loop sends ≤ 64 KB more and ends `cancelled`; before: one 1 MB block |
| Config answer (SC-008 unit) | `.venv/bin/python manage.py test multimedia.web.test_media -v 2` | `GET /media-library/cloud/config/` → `{"configured": false}` without `GKPS_R2_*`, `{"configured": true}` with them, `405` on POST, no secret in the body |
| Unconfigured dialog (SC-008 E2E) | `tests.e2e.test_media_entry_save_progress` (the unconfigured cases) | the Upload tab names the missing configuration before a file is chosen, the seven-day promise is absent, a save attempt makes no `/media-library/cloud/` request and creates no entry |
| Neighbouring guards (SC-005, SC-014) | `.venv/bin/python scripts/run_e2e.py tests.e2e.test_media_library tests.e2e.test_media_library_poll tests.e2e.test_media_row_actions tests.e2e.test_media_remove_confirm_lock tests.e2e.test_mobile_media -v 1` | green; the two former cancel-confirmation cases in `tests/e2e/test_media_library.py` (`test_cancel_during_online_upload_aborts_without_saving`, `test_closing_during_online_upload_asks_for_confirmation`) are rewritten to the non-cancellable rule as part of the entry tasks |
| Manual look on the develop stack | open `/media-library`, Share a file on a row, press the ring; open New media from a Tata Ibadah entry and Save a file | the ring appears on the click; the cancel answers at once; the Save button shows `Saving…` / `Uploading… N%`; Cancel, Escape and the backdrop do nothing while it saves |

## Not yet runnable

- The E2E modules do not exist until the Implement tasks create them (`tasks.md` T002–T024).
- On the machine that ran the spec 318 slice the E2E lane used Python 3.11 with a temporary venv
  (Django 5.2.9, Playwright 1.66.1) because no venv for the pinned `requirements.txt` exists
  there; if that is still so, re-run the commands in CI's pinned environment before merge.
