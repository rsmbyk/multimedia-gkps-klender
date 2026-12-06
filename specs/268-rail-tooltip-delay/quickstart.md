# Quickstart: Rail tooltip delay

**Spec**: `specs/268-rail-tooltip-delay/spec.md`

## Prerequisites

- The repo's `.venv` at `/home/rsmbyk/Projects/multimedia-gkps-klender/.venv` with Django 4.0 and
  Playwright installed; Chromium available to Playwright.
- `DJANGO_DEVELOPMENT_MODE=True` so settings use the worktree's sqlite `db.sqlite3` — no compose
  stack and no `DATABASE_URL` needed for the targeted test.
- The static preview needs no server; open the file directly.

## Setup

```sh
cd /home/rsmbyk/Projects/multimedia-gkps-klender-268
DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py collectstatic --noinput
```

The design contracts are `data-model.md` and `contracts/README.md`; the states are named in
`preview/README.md`. Neither is duplicated here.

## Run

```sh
# Preview: open specs/268-rail-tooltip-delay/preview/index.html directly in a browser.
# Targeted E2E module (created by Tasks):
DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test tests.e2e.test_reading.ReadingE2ETests.test_rail_tooltip_opens_at_150ms_and_not_at_75ms tests.e2e.test_reading.ReadingE2ETests.test_mini_book_tip_opens_at_150ms --tag=e2e --noinput -v 2
```

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| New timing assertions | the targeted command above | both pass: rail and mini tips open at 150 ms, rail tip still closed at 75 ms |
| Existing tooltip baseline | `DJANGO_DEVELOPMENT_MODE=True … manage.py test tests.e2e.test_reading.ReadingE2ETests.test_sim_codes_titles_labels_and_fallback_follow_selected_edition --tag=e2e --noinput -v 2` | passes with its 650 ms wait untouched |
| Preview before/after | open `specs/268-rail-tooltip-delay/preview/index.html`, press `Before · 600 ms` then `After · 150 ms`, use `Replay hover` | readout reaches the open state at the chosen delay |
| Full reading E2E module | `DJANGO_DEVELOPMENT_MODE=True … manage.py test tests.e2e.test_reading --tag=e2e --noinput -v 1` | deferred to the push step; run and report then |

## Not yet runnable

- The two named test methods do not exist until Tasks writes them; the command is recorded in advance
  so the targeted run has one durable form.
- The full browser suite is deliberately deferred to the push step per the standing owner preference;
  it is not an in-between gate.
