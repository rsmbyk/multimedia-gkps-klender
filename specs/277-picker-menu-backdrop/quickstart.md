# Quickstart: Picker menus inside the entry modal get half the modal's backdrop

**Spec**: `specs/277-picker-menu-backdrop/spec.md`
**Plan**: `specs/277-picker-menu-backdrop/plan.md`

Links to `plan.md` (traceability), `data-model.md` (no entity changes) and `contracts/none.md`
(no external interface) instead of duplicating them.

## Prerequisites

- Python 3.12 with the main checkout's venv
  (`/home/rsmbyk/Projects/multimedia-gkps-klender/.venv`) running the worktree's `manage.py` with
  `PYTHONPATH` pointing at the worktree.
- Playwright's Chromium for the E2E lane (already installed for the main checkout).
- The staging server on `127.0.0.1:8766` (already running with the patch and a fresh
  `collectstatic`).

## Setup

None. No dependencies, migrations or environment changes in this slice.

## Run

Preview: open `http://127.0.0.1:8766/tatib/332/`, click **Add Passage**, then **Book**, **Chapter**
or **Song**; toggle the rail **Day/night mode** button to compare light/dark; set the OS to reduce
motion to see the no-fade state. The picker scrim is half the modal's — same RGB, half alpha.
The preview is the worktree's real code path.

To restart the preview after a CSS change, from the worktree:

```sh
PYTHONPATH=/home/rsmbyk/.hermes/worktrees/multimedia-gkps-klender/276-picker-backdrop \
  /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py collectstatic --noinput
PYTHONPATH=/home/rsmbyk/.hermes/worktrees/multimedia-gkps-klender/276-picker-backdrop \
  /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py runserver 127.0.0.1:8766 --noreload
```

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| New E2E (Book/Chapter, light/dark) | `PYTHONPATH=<worktree> /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py test tests.e2e.test_entry_pickers.EntryPickerE2ETests.test_picker_menu_backdrop_is_half_the_modal_scrim` | Passes with the half rule; red with the full-strength rule (`rgba(20, 20, 18, 0.52)` / `rgba(0, 0, 0, 0.68)`), green with `rgba(20, 20, 18, 0.26)` / `rgba(0, 0, 0, 0.34)` |
| Existing picker dismissal/filter | the same command with `test_outside_click_closes_only_the_book_menu` and `test_new_passage_opens_with_the_book_filter_open` | Green |
| Live probe | open the preview, open Book/Chapter/Song, toggle the theme, set reduced motion | Scrim is half the dialog's (same RGB, half alpha); reduced motion `animation: none`; outside click/Escape closes only the menu |
| Full module / heavy suite | deferred to the push step | The 1200×900 capped-menu test is the known ITEM-174 red (drawer backdrop); named, not fixed here |

The test runner creates its own test database. If another session is running the suite, use a
throwaway database name (e.g. `.../gkps276`) so the two runs do not contend.

## Not yet runnable

None — the new test exists and is green; the preview is live; the commands above run. The full
module run is deferred to the push step by the user's heavy-suite preference, not blocked.