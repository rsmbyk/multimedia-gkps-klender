# Quickstart: Hide pending sidebar controls

**Spec**: `specs/262-pending-row-date-overlap/spec.md`

## Prerequisites

- Python 3.12 with the project requirements in `.venv`, PostgreSQL via the running compose stack,
  and a Chromium with Playwright available to that interpreter.
- A linked worktree on `fix/262-pending-row-date-overlap`; `$WT` below names that directory and
  `$REPO` the main checkout with `docker-compose.yml`.

## Setup

```sh
git worktree add "$WT" -b fix/262-pending-row-date-overlap develop
```

## Run

```sh
MODE=serve WT="$WT" PORT=8792 PYTHON="$REPO/.venv/bin/python" COMPOSE="$REPO/docker-compose.yml" \
  bash ~/.hermes/skills/software-development/django-compose-test-loop/scripts/worktree.sh
```

Open `http://127.0.0.1:8792/` and click through: Tata Ibadah rail → a dated service row; Kidung
rail → a non-hymn songbook → a song row. A browser-side `window.fetch` wrapper holding responses for
2.5 s makes the pending state observable; `preview/README.md` lists every state and the probe.

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Pending controls hidden, marks painted | `$REPO/.venv/bin/python preview/probe.py` | `PASS` with opacity `0` and marks at their rest `display` |
| Targeted browser acceptance | `MODE=test WT="$WT" DBNAME=gkps262 PYTHON="$REPO/.venv/bin/python" COMPOSE="$REPO/docker-compose.yml" bash .../worktree.sh tests.e2e.test_pending_sidebar_controls --noinput` | 5 targeted tests pass; full suite deferred to push |
| Served CSS carries the change | `curl -s http://127.0.0.1:8792/static/styles/design/components.css \| grep -c 'opacity: 0 !important'` | > 0 |

## Not yet runnable

- The full E2E suite; it is deferred to the push step by the standing preference.
- The GitHub issue anchor; only the owner promotes the card and creates the mirror.
