# Quickstart: Dock item click keeps hidden words

**Spec**: `specs/275-dock-item-click-keeps-hidden/spec.md`

## Prerequisites

- The repo's `.venv` at `/home/rsmbyk/Projects/multimedia-gkps-klender/.venv` with Django 4.0 and
  Playwright installed; Chromium available to Playwright.
- `DJANGO_DEVELOPMENT_MODE=True` so settings use the worktree's sqlite `db.sqlite3` — no compose
  stack and no `DATABASE_URL` needed for the targeted tests.
- The static preview needs no server; open the file directly.

## Setup

```sh
cd /home/rsmbyk/Projects/multimedia-gkps-klender-275
DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py collectstatic --noinput
```

The design contracts are `data-model.md` and `contracts/display-state.md`; the states are named
in `preview/README.md`. Neither is duplicated here.

## Run

```sh
# Preview: open specs/275-dock-item-click-keeps-hidden/preview/index.html directly in a browser.
# Targeted E2E module (created by Tasks):
DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test tests.e2e.test_dock_item_click_keeps_hidden --tag=e2e --noinput -v 2
```

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Hidden stays hidden on item clicks | targeted module above | `on` false in the stored state and the projector after a screen-row and a Next-band click |
| Shown and idle unchanged | targeted module above | `on` true after the same clicks from shown and from idle |
| Existing dock behaviour | `… manage.py test tests.e2e.test_obs_dock tests.e2e.test_obs_dock_follow tests.e2e.test_dock_open_reset tests.e2e.test_dock_goto tests.e2e.test_display_session --tag=e2e --noinput -v 1` | passes with its assertions untouched |
| Preview before/after | open the preview, hide the words, click a screen row in Before then After | Before flashes the words back; After moves the row and keeps them hidden |
| Full browser suite | the whole `tests.e2e` package | deferred to the push step; run and report then |

## Not yet runnable

- The targeted E2E module does not exist until Tasks writes it; the command is recorded in
  advance so the targeted run has one durable form.
- The full browser suite is deliberately deferred to the push step per the standing owner
  preference; it is not an in-between gate.
