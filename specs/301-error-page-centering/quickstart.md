# Quickstart: Centre the custom error card on the page

**Spec**: `specs/301-error-page-centering/spec.md` · See [`data-model.md`](data-model.md) and [`contracts/README.md`](contracts/README.md).

## Prerequisites

- The project venv in the main checkout (`~/Projects/multimedia-gkps-klender/.venv/bin/python`) — slice worktrees share it.
- `DJANGO_DEVELOPMENT_MODE=True` for the test lane (sqlite; no compose database needed for these classes).

## Setup

From the slice worktree root (`~/.hermes/worktrees/multimedia-gkps-klender/301-error-page-centering`):

```sh
export DJANGO_DEVELOPMENT_MODE=True
```

## Run

Targeted tests (the home-link behaviour lives in `ErrorPageTests`; the
maintenance sibling in `MaintenanceModeTests`):

```sh
~/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test \
  multimedia.web.tests.ErrorPageTests multimedia.web.tests.MaintenanceModeTests
```

Live preview (error handlers only answer with DEBUG off; collectstatic first
for the manifest storage) — see [`preview/README.md`](preview/README.md):

```sh
~/Projects/multimedia-gkps-klender/.venv/bin/python manage.py collectstatic --noinput
DJANGO_DEBUG=False DJANGO_DEVELOPMENT_MODE=True \
  ~/Projects/multimedia-gkps-klender/.venv/bin/python manage.py runserver 0.0.0.0:8767 --noreload
# open http://127.0.0.1:8767/no-such-page-300
```

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Error-page behaviour (link presence, JSON branch, DEBUG-on) | targeted test command above | `OK` |
| Centring geometry | Playwright probe of the live page at 1440×900 and 390×844 (card centre vs viewport centre) | dx/dy 0px/0px; card 473.75×361.59px |
| Sign-in sibling | same probe on `/settings/` | dx 0px, dy −28px (unchanged padding) |

## Not yet runnable

- The at-home (path `/`) error card on a live route — no product route errors at `/` on demand; that variant is verified at handler level (`errors.server_error` at `/`) and by geometry probe of the link-less markup, per the preview README. A live at-home error needs a failure while serving `/` in production.
- Production DEBUG-off verification on the deployed host — waits until the slice merges to `develop` and deploys.
