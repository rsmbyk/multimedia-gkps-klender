# Quickstart: Note entry text limit, note modal preview removal, untruncated reading stage

**Spec**: `specs/292-note-entry-limit-preview/spec.md`
**Plan**: `specs/292-note-entry-limit-preview/plan.md`

## Prerequisites

- Worktree: `/home/rsmbyk/Projects/multimedia-gkps-klender-292` on
  `feat/292-note-entry-limit-preview`; the main checkout's venv
  `/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python` (the worktree
  carries no `.venv` of its own).
- Playwright Chromium for the E2E and live probe.
- The dev server on `127.0.0.1:8771` with the throwaway `gkps292_dev` database
  and the four-entry fixture described in `preview/README.md`.
- The throwaway test database `/gkps292` (created by the test runner).

## Setup

```sh
cd /home/rsmbyk/Projects/multimedia-gkps-klender-292
eval "$(python specs/292-note-entry-limit-preview/tests_env.py)"  # defaults to /gkps292
```

`tests_env.py` reads the 8771 dev server's `DATABASE_URL` and changes only the
database path, so the password is not echoed. For the live fixture, use
`--db /gkps292_dev`.

## Run

```sh
# Focused unit lane (18 tests, including the five new note cases)
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test \
  multimedia.web.tests.OperatorNoteEntryTests -v 1

# Browser acceptance (10 tests, including the two new cases)
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test \
  tests.e2e.test_operator_note -v 1

# Live probe on the 8771 server and the four-entry fixture
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python \
  specs/292-note-entry-limit-preview/preview/probe.py

# System check and migration drift
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py check
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py \
  makemigrations --check --dry-run
```

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Focused unit lane | `manage.py test multimedia.web.tests.OperatorNoteEntryTests` | 18 tests OK (13 existing + 5 new) |
| Browser acceptance | `manage.py test tests.e2e.test_operator_note` | 10 tests OK (8 existing + 2 new) |
| Live probe | `preview/probe.py` | `"failures": []`; `stage_note.full_text: true`, `preview_button: false`; `text_entry.preview_button: true`, `still_clamped: true`; `new_note_modal.maxlength: "64"`, `preview_controls: 0`, `typed_value_length: 64`; `edit_note_modal.maxlength: "64"`, `preview_controls: 0`, `value_matches: true` |
| System check | `manage.py check` | no issues |
| Migrations | `makemigrations --check --dry-run` | no changes (no migration is part of this slice) |

`makemigrations --check` runs before the test runner creates `/gkps292`; it may warn
that the database does not exist and still print `No changes detected`. The test
runner creates the database.

## Red first (TDD evidence)

With this slice's source stashed but its tests kept, the new tests fail for the
right reason:

```sh
git stash push -- multimedia/web/reading/entries.py \
  multimedia/web/reading/views.py \
  multimedia/web/templates/reading/_entry_form.html
eval "$(python specs/292-note-entry-limit-preview/tests_env.py)"
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test \
  multimedia.web.tests.OperatorNoteEntryTests.test_note_stage_shows_full_text_and_offers_no_preview \
  multimedia.web.tests.OperatorNoteEntryTests.test_note_text_over_64_characters_is_refused \
  tests.e2e.test_operator_note.OperatorNoteEntryE2ETests.test_note_stage_shows_full_text_and_offers_no_preview \
  tests.e2e.test_operator_note.OperatorNoteEntryE2ETests.test_note_modal_has_no_preview_and_caps_input_at_64 \
  -v 1
git stash pop
```

Expected before the source restore: the stage unit and stage E2E fail on the
missing fourth paragraph / the Preview button; the modal E2E fails with one
Preview control. The 65-refuse unit also fails on base (no cap); the 64-character
stage unit is a regression guard and stays green.

## Not yet runnable

- Nothing: the live preview runs the worktree, and the E2E uses the test database.
- The known-red modules (`test_entry_preview`, three unit tests) are not part of
  this slice and remain red on develop; they were verified with the source stashed.