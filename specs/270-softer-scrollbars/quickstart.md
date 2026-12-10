# Quickstart: Softer scrollbars

**Spec**: `specs/270-softer-scrollbars/spec.md`

## Prerequisites

- The repo's `.venv` at `/home/rsmbyk/Projects/multimedia-gkps-klender/.venv` with Django 4.0 and
  Playwright installed; Chromium available to Playwright (the E2E harness forces classic
  scrollbars by removing Playwright's `--hide-scrollbars`).
- `DJANGO_DEVELOPMENT_MODE=True` so settings use the worktree's sqlite `db.sqlite3` — no compose
  stack and no `DATABASE_URL` needed for the targeted tests.
- The static previews need no server; open the files directly.

## Setup

```sh
cd /home/rsmbyk/Projects/multimedia-gkps-klender-270
DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py collectstatic --noinput
```

The design contracts are `data-model.md` and `contracts/README.md`; the states are named in
`preview/README.md`. Neither is duplicated here.

## Run

```sh
# Previews: open the two files directly in a browser.
# Stylesheet-contract pins (updated by Tasks):
DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test tests.test_design_scrollbars --noinput -v 2
# Targeted browser evidence (created/updated by Tasks):
DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test tests.e2e.test_reading.ReadingE2ETests.test_the_panel_thumb_morphs_when_the_list_scrolls tests.e2e.test_reading.ReadingE2ETests.test_the_panel_thumb_can_be_dragged tests.e2e.test_picker_menu_scrollbar_edge tests.e2e.test_projector_keys --tag=e2e --noinput -v 2
```

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Design pins | the `tests.test_design_scrollbars` command above | green: 4px bar, new resting bands (1.62/1.56), gutter swaps, morph wiring, find-panel rules, hidden bars |
| Scroll morph + drag (new) | the targeted E2E command above | thumb strictly between tones mid-scroll, active after, rest after idle; drag on the panel thumb scrolls the list |
| Picker seating (regression) | `tests.e2e.test_picker_menu_scrollbar_edge` in the same command | green with thickness pins at 4px; seating/boxes unchanged |
| Projector sheet pins | `tests.e2e.test_projector_keys` in the same command | green; sheet bar reads 4px in the app's dark resting tone |
| Preview by hand | open both preview pages; Short/Long/Scroll per pane, grab a thumb, toggle theme | rows do not move across Short/Long on padded panes; thumb dims at rest, morphs on scroll, snaps on thumb hover |
| Full browser suite | the e2e modules at the push step | deferred to push per the standing owner preference; run and report then |

## Not yet runnable

- The two named morph/drag test methods do not exist until Tasks writes them; the commands are
  recorded in advance so the targeted run has one durable form.
- The full browser suite is deliberately deferred to the push step per the standing owner
  preference; it is not an in-between gate.
