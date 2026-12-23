# Quickstart: Passage picker one-menu test waits by evaluate

**Spec**: `specs/309-passage-picker-wait/spec.md`
**Plan**: `specs/309-passage-picker-wait/plan.md`

## Prerequisites

- Python 3.12 with the project venv (on this host:
  `/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python`), Playwright + Chromium.

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Module green in the lane, twice | `DJANGO_DEVELOPMENT_MODE=True <venv-python> scripts/run_e2e.py --workers 1 tests.e2e.test_passage_search_pickers` | 19 tests OK both runs |
| Single test green alone | `DJANGO_DEVELOPMENT_MODE=True <venv-python> manage.py test tests.e2e.test_passage_search_pickers.PassageSearchPickerE2ETests.test_only_one_picker_menu_is_open_at_a_time` | 1 test OK |

## Not yet runnable

- Nothing: both commands ran during diagnosis (module red before, green with
  the evaluate loop).
