# Quickstart: Operator note entry

**Spec**: `specs/287-operator-note-entry/spec.md`

## Prerequisites

- The main checkout's venv: `../multimedia-gkps-klender/.venv/bin/python`
  (this worktree carries no `.venv` of its own).
- `DJANGO_DEVELOPMENT_MODE=true` for the local SQLite path (no Postgres or
  companion needed for the unit lane; E2E uses Django's test databases).
- Playwright Chromium installed for the E2E lane
  (`../multimedia-gkps-klender/.venv/bin/python -m playwright install chromium`
  if a fresh browser cache complains).

## Setup

```sh
cd ../multimedia-gkps-klender-287
DJANGO_DEVELOPMENT_MODE=true ../multimedia-gkps-klender/.venv/bin/python manage.py migrate --noinput
```

## Run

```sh
DJANGO_DEVELOPMENT_MODE=true ../multimedia-gkps-klender/.venv/bin/python manage.py runserver 127.0.0.1:8769 --noreload
```

Open `http://127.0.0.1:8769/`, open a Tata Ibadah in the editor, and add a
note between two entries; then open the projector window and the OBS dock
from their usual surfaces and step onto the note. The static gate-1 preview
is `specs/287-operator-note-entry/preview/index.html` (open directly).

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Model + payload + forms + search (unit lane) | `../multimedia-gkps-klender/.venv/bin/python manage.py test multimedia.tatib multimedia.web.tests multimedia.web.reading.test_entry_preview multimedia.web.test_obs_dock multimedia.web.test_tatib_templates --exclude-tag=e2e --noinput -v 1` | green, including the new note cases this slice adds |
| Live-stepping acceptance (browser) | `../multimedia-gkps-klender/.venv/bin/python manage.py test tests.e2e.test_operator_note --noinput -v 1` | green: editor lifecycle, dock live note, projector blank stage + cue, overlay blank |
| Checks | `../multimedia-gkps-klender/.venv/bin/python manage.py check && ../multimedia-gkps-klender/.venv/bin/python manage.py makemigrations --check --dry-run` | no issues; no missing migrations after 0016 |
| Reduced-motion cue (manual) | OS reduced-motion on, projector window, step onto a long note | cue shows the fitted still only; no scroll on hover |

## Not yet runnable

- The E2E lane above cannot run until Implement lands `tests/e2e/test_operator_note.py`
  and the kind exists — that is this slice's own work, red first per TDD.
- The live server shows no note UI until Implement registers the kind;
  the gate-1 static preview is the only runnable surface before that.
