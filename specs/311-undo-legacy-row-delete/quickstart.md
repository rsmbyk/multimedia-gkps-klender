# Quickstart: Undo a deleted legacy Tata Ibadah row

**Spec**: `specs/311-undo-legacy-row-delete/spec.md`

## Prerequisites

- Python 3.12 venv (`/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python`),
  Django 4.0, the compose Postgres (see `docs/PROCESS.md`).

## Setup

```sh
cd ~/.hermes/worktrees/multimedia-gkps-klender/311-undo-legacy-row-delete
```

## Run

```sh
# unit tests for the legacy create view
DATABASE_URL=... python manage.py test multimedia.web.tests.LegacyTatibItemEditorTests --keepdb
# E2E for delete → undo → row back
DATABASE_URL=... python manage.py test tests.e2e.test_reading_history.ReadingHistoryE2ETests --keepdb
```

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| create guards + order restore + kind | `manage.py test multimedia.web.tests.LegacyTatibItemEditorTests --keepdb` | OK |
| delete → undo → row back as `TataIbadahItem` | `manage.py test tests.e2e.test_reading_history.ReadingHistoryE2ETests.test_legacy_row_delete_undo_and_redo --keepdb` | OK |
| existing undo/redo stays green | `manage.py test tests.e2e.test_reading_history.ReadingHistoryE2ETests --keepdb` | OK |

## Not yet runnable

- The new unit/E2E tests do not exist until Implement writes them.
