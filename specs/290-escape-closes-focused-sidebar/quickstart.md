# Quickstart: Escape closes the focused sidebar

**Spec**: `specs/290-escape-closes-focused-sidebar/spec.md`

## Prerequisites

- The main checkout's venv: `../multimedia-gkps-klender/.venv/bin/python`
- Playwright's Chromium installed (the E2E class skips cleanly without a browser)
- `DJANGO_DEVELOPMENT_MODE=true` for local runs

## Setup

```sh
cd /home/rsmbyk/.hermes/worktrees/multimedia-gkps-klender/290-escape-closes-focused-sidebar
DJANGO_DEVELOPMENT_MODE=true ../../../../Projects/multimedia-gkps-klender/.venv/bin/python manage.py collectstatic --noinput
```

## Run

```sh
DJANGO_DEVELOPMENT_MODE=true ../../../../Projects/multimedia-gkps-klender/.venv/bin/python manage.py runserver 127.0.0.1:8771 --noreload
```

Open a Tata Ibadah page at `http://127.0.0.1:8771/tatib/<id>/` at 1440px wide. Open both columns,
put the ring on a row in one, and press Escape. The static specimen is
`specs/290-escape-closes-focused-sidebar/preview/index.html` (open directly).

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| New E2E cases + the 1024px whole-stack guard | `../../../../Projects/multimedia-gkps-klender/.venv/bin/python manage.py test tests.e2e.test_drawer_shell --noinput -v 1` | the four new cases pass; the existing 1024px Escape test still passes |
| System check | `../../../../Projects/multimedia-gkps-klender/.venv/bin/python manage.py check` | no issues |
| Migrations | `../../../../Projects/multimedia-gkps-klender/.venv/bin/python manage.py makemigrations --check --dry-run` | no changes |

Before the fix, the four new cases fail for the right reason: Escape closes both columns (or the
stage case closes both), so the "other column stays open" / "nothing closes" assertion is the one
that fails.

## Not yet runnable

- Nothing: the E2E cases run against the live test server; they are red before Implement and green
  after.