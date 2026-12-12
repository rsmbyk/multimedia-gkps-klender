# Quickstart: Open the book filter on a new passage

**Spec**: `specs/272-open-book-filter-on-new-passage/spec.md`

## Prerequisites

- the slice worktree on `feat/272-open-book-filter-on-new-passage`;
- the repo venv (`~/Projects/multimedia-gkps-klender/.venv/bin/python`) and the compose
  Postgres (published port from `docker port multimedia-gkps-klender-db-1 5432/tcp`);
- Playwright browsers available to the venv;
- a built static tree (`collectstatic --noinput`) if the app serves compressed manifests.

## Setup

From the slice worktree:

```sh
python specs/272-open-book-filter-on-new-passage/preview/run.py collectstatic --noinput
```

`run.py` reads the database URL from the compose web container's environment and points it at
the published db port; it never prints a credential. `GKPS_DB=<name>` selects another database.

## Run

```sh
python specs/272-open-book-filter-on-new-passage/preview/run.py runserver 0.0.0.0:8793 --noreload
```

Open `http://127.0.0.1:8793/tatib/151/` (or `/` → rail → service `111ojo`, id 151), hover the
first entry, and press the first `+ Passage`; or open an existing passage's Edit.

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Live state of the new/edit forms | `python specs/272-open-book-filter-on-new-passage/preview/probe.py` | new: menu visible, input focused, 66 options, hidden values empty; edit: menu hidden, input not focused, stored book |
| New/open/outside/320/edit E2E | `GKPS_DB=<name> python manage.py test tests.e2e.test_entry_pickers.EntryPickerE2ETests.test_new_passage_opens_with_the_book_filter_open tests.e2e.test_entry_pickers.EntryPickerE2ETests.test_outside_click_closes_only_the_book_menu tests.e2e.test_entry_pickers.EntryPickerE2ETests.test_narrow_viewport_caps_the_open_book_menu tests.e2e.test_entry_pickers.EntryPickerE2ETests.test_edit_passage_leaves_the_book_filter_closed` | 4 tests OK; with `static/web/entries.js` stashed, 3 fail (menu not open) and edit passes |
| Outside click on the live page | open a new passage, click the dialog edge away from the menu | menu closes, dialog stays, values unchanged |
| 320 flip/above | open a new passage at 320×900, read the menu box | menu inside the viewport, flipped above if below is tight |
| Choose a book/cascade | choose `Kejadian` in the open menu | field shows the book, menu closes, hidden book/chapter/verse set, chapter loads |

## Not yet runnable

None for this slice. The full app suite is deferred to the push step per the standing owner
preference; the four new tests and the live probe cover this slice.