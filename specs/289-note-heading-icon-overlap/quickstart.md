# Quickstart: Note heading icon overlap

**Spec**: `specs/289-note-heading-icon-overlap/spec.md`

## Prerequisites

- The main checkout's venv: `../multimedia-gkps-klender/.venv/bin/python`
- `DJANGO_DEVELOPMENT_MODE=true` for local runs.

## Setup

```sh
cd ../multimedia-gkps-klender-289
DJANGO_DEVELOPMENT_MODE=true ../multimedia-gkps-klender/.venv/bin/python manage.py collectstatic --noinput
```

## Run

```sh
DJANGO_DEVELOPMENT_MODE=true ../multimedia-gkps-klender/.venv/bin/python manage.py runserver 127.0.0.1:8770 --noreload
```

Open a Tata Ibadah whose first item is a note at
`http://127.0.0.1:8770/tatib/<id>/` — the icon should sit clear of the body
text. The static preview is
`specs/289-note-heading-icon-overlap/preview/index.html` (open directly);
shrink the window to ≤520px for the narrow column.

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Unit pins + neighbouring stage suites | `../multimedia-gkps-klender/.venv/bin/python manage.py test multimedia.web.tests.OperatorNoteEntryTests multimedia.web.tests.ServiceEntryKindRetirementTests multimedia.web.tests.ServiceProjectorTests --noinput -v 1` | green (skip-E2E per owner direction) |
| Checks | `../multimedia-gkps-klender/.venv/bin/python manage.py check && ../multimedia-gkps-klender/.venv/bin/python manage.py makemigrations --check --dry-run` | no issues; no migrations |

## Not yet runnable

- Nothing: the preview runs standalone; the live page needs the fix applied
  (Implement), which the pins prove red before it.
