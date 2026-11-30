# Quickstart: Go To search button in the projector corner cue

**Spec**: `specs/263-cue-search-button/spec.md`

## Prerequisites

- The repo's `.venv` at `/home/rsmbyk/Projects/multimedia-gkps-klender/.venv` with Django 4.0 and
  Playwright installed; Chromium available to Playwright.
- The compose stack running from the main checkout (`db`, `web`, `media`). `web` publishes 63404;
  the slice server uses its own port so neither disturbs the other.
- The venv's Python runs this worktree's `manage.py`; the helper reads the database URL from the
  running compose container at call time and stores no credential on disk.

## Setup

```sh
cd ~/.hermes/worktrees/multimedia-gkps-klender/multimedia-gkps-klender-263
eval "$(python specs/263-cue-search-button/preview/db_url.py)"
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py collectstatic --noinput
```

The design contracts are `data-model.md` and `contracts/README.md`; the live states are named in
`preview/README.md`. Neither is duplicated here.

## Run

```sh
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py runserver 0.0.0.0:8787 --noreload
```

Open `http://127.0.0.1:8787/projector?service=312`. The comparison base is served from
`gkps-263-base` on 8788 at commit `868832ce`.

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Live before/after geometry and states | `/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python specs/263-cue-search-button/preview/probe.py` | JSON lines for base and slice; button x=58, 24×24; uniform +26px shift; click/G open, Escape/overlay close. |
| Targeted browser module (after `tasks.md` creates it) | `eval "$(python specs/263-cue-search-button/preview/db_url.py gkps263)" && /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test tests.e2e.test_cue_search_button --keepdb --noinput` | All tests in the new module pass against `test_gkps263`. |
| Full browser suite | deferred to the push step | Run and report then, not before. |

## Not yet runnable

- `tests.e2e.test_cue_search_button` does not exist until the Tasks phase creates it; the command
  above is written in advance so the targeted run has one durable form.
- The base server on 8788 is a detached worktree at the cut commit; it is comparison evidence, not a
  prerequisite for running the slice.
