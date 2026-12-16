# Quickstart: Media Library row buttons hide again after the preview closes

**Spec**: [spec.md](spec.md) · **Plan**: [plan.md](plan.md)

## Prerequisites

- Python 3.12 with the project venv (on this host:
  `/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python`).
- Playwright (Python) + Chromium for the E2E suite:
  `python -c "import playwright"` must succeed.
- Optional, for the live preview only: the Media Library companion
  reachable at `http://127.0.0.1:63174` with this origin allowed.

## Run

Browser acceptance (the two new cases, then the whole file):

```bash
DJANGO_DEVELOPMENT_MODE=True <venv-python> manage.py test \
  tests.e2e.test_media_row_actions.MediaRowActionsE2ETests.test_closing_a_pointer_opened_preview_hides_the_row_buttons_again \
  tests.e2e.test_media_row_actions.MediaRowActionsE2ETests.test_closing_a_keyboard_opened_preview_keeps_the_row_buttons_visible
DJANGO_DEVELOPMENT_MODE=True <venv-python> manage.py test tests.e2e.test_media_row_actions
```

Live preview (see [preview/README.md](preview/README.md)):

```bash
DJANGO_DEVELOPMENT_MODE=True <venv-python> manage.py runserver 127.0.0.1:8765
# open http://127.0.0.1:8765/media-library/
```

## Not yet runnable

- Nothing in this slice: both commands above ran green in the slice
  worktree during diagnosis/preview (pointer case red before the fix,
  green after; keyboard case green throughout). The pre-existing
  available-online glyph case fails locally on unmodified code too — see
  spec §Assumptions — and remains CI's to judge.
