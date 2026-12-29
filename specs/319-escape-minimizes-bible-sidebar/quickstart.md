# Quickstart: Escape minimizes the Bible book sidebar

**Spec**: `specs/319-escape-minimizes-bible-sidebar/spec.md`

## Prerequisites

- The main checkout's venv: `~/Projects/multimedia-gkps-klender/.venv/bin/python`
- Playwright's Chromium installed (the E2E class skips cleanly without a browser)
- `DJANGO_DEVELOPMENT_MODE=true` for local runs

## Setup

```sh
cd /home/rsmbyk/.hermes/worktrees/multimedia-gkps-klender/fix-319-escape-minimizes
DJANGO_DEVELOPMENT_MODE=true ../../../../Projects/multimedia-gkps-klender/.venv/bin/python manage.py collectstatic --noinput
```

## Run

```sh
DJANGO_DEVELOPMENT_MODE=true ../../../../Projects/multimedia-gkps-klender/.venv/bin/python manage.py runserver 127.0.0.1:8772 --noreload
```

Open a Bible chapter page at `http://127.0.0.1:8772/bible/<book>/` at 1440px wide. Open the
book list, focus a book row, and press Escape. The static specimen is
`specs/319-escape-minimizes-bible-sidebar/preview/index.html` (open directly; its
`probe.py` passes 9/9).

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| New E2E cases + the existing drawer module | `../../../../Projects/multimedia-gkps-klender/.venv/bin/python manage.py test tests.e2e.test_drawer_shell --noinput -v 1` | the new cases pass; the existing 1024px, contents, stage, filter and dialog cases stay green. Before the fix, the new cases fail for the right reason: one Escape closes the first list instead of minimizing it. |
| Search-rail consequence | `.../manage.py test tests.e2e.test_reading.ReadingE2ETests.test_search_icon_exclusive_to_closed_sidebars --noinput -v 1` | passes with the updated expectation: the first Escape is `mini`, the second closes. Before the fix it fails on the `mini` state. |
| Preview probe | `cd specs/319-escape-minimizes-bible-sidebar/preview && python probe.py` | 9/9 PASS (all states, the dialog and both filter cases) |
| System check | `.../manage.py check` | no issues |
| Migrations | `.../manage.py makemigrations --check --dry-run` | no changes |

Before the fix, the new E2E cases fail on the closed state; the search-rail test fails on
the missing `mini` state. Both are the red-first evidence for the change.

## Not yet runnable

- The three new E2E cases and the book-index edge are added in Implement; before that their
  names do not exist. The preview probe and the existing E2E commands run now.