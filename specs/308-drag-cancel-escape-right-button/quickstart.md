# Quickstart: Escape or right-click cancels a reorder drag

**Spec**: `specs/308-drag-cancel-escape-right-button/spec.md`
**Plan**: `specs/308-drag-cancel-escape-right-button/plan.md`

## Prerequisites

- Python 3.12 with the project venv (on this host:
  `/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python`).
- Playwright (Python) + Chromium for the E2E suite:
  `python -c "import playwright"` must succeed.

## Setup

None — no schema, dependency or config change. The slice worktree is the setup
(`git worktree add ../multimedia-gkps-klender-308 -b feat/308-drag-cancel-escape-right-button develop`).

## Run

The new cancel cases (written red first, then green — see `tasks.md`):

```bash
DJANGO_DEVELOPMENT_MODE=True <venv-python> manage.py test \
  tests.e2e.test_reorder.ReorderE2ETests.test_escape_cancels_a_row_drag_and_posts_nothing \
  tests.e2e.test_reorder.ReorderE2ETests.test_right_button_cancels_a_row_drag_and_posts_nothing \
  tests.e2e.test_verse_reorder.VerseReorderE2ETests.test_escape_cancels_a_verse_drag_and_posts_nothing \
  tests.e2e.test_verse_reorder.VerseReorderE2ETests.test_right_button_cancels_a_verse_drag_and_posts_nothing \
  tests.e2e.test_verse_reorder.VerseReorderE2ETests.test_pointercancel_restores_a_verse_drag_and_posts_nothing
```

Regression suites (drops and keyboard moves unchanged):

```bash
DJANGO_DEVELOPMENT_MODE=True <venv-python> manage.py test \
  tests.e2e.test_reorder tests.e2e.test_verse_reorder \
  tests.e2e.test_mobile_verses tests.e2e.test_stage_keyboard
```

Live preview (see [preview/README.md](preview/README.md)):

```bash
DJANGO_DEVELOPMENT_MODE=True <venv-python> manage.py runserver 127.0.0.1:8765
# open a service page and a song page from the served index
```

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Cancel cases red before the fix, green after | the five-case command above | all pass; order, numbers and server state restored, no reorder request |
| Drops/keyboard unchanged | the regression command above | suites green (modulo the known-reds recorded in `converge.md`) |

## Not yet runnable

- `tests.e2e.test_verse_reorder` does not exist until the foundational task
  creates it; the five-case command runs only after that.
