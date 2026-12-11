# Preview — spec 272 open the book filter on a new passage

**Live preview** at `http://127.0.0.1:8793/tatib/151/` — the slice worktree's own code against the
compose Postgres. From `/`, open the Tata Ibadah rail and the service `111ojo` (id 151); the start
bar's `+ Passage` opens the modal. If the server is down, from this slice's worktree:

```
python specs/272-open-book-filter-on-new-passage/preview/run.py collectstatic --noinput
python specs/272-open-book-filter-on-new-passage/preview/run.py runserver 0.0.0.0:8793 --noreload
```

`run.py` reads the database URL from the compose web container's environment (no credential is
written or printed) and points it at the published db port. `GKPS_DB=<name>` selects a different
database, which the test runner turns into its own `test_<name>`.

The preview is live only. There is no static snapshot and no `build_preview.py`: the change is a
script's initial state after a fetch, so a static page would show the result without the code
path. The live app is the preview.

## States to drive by hand

| State | How to reach it | What to look for |
| --- | --- | --- |
| New passage (the change) | Open `+ Passage` on an empty service or after any row | The book list is already open and Book is focused; 66 books in two Testament groups; the hidden book/chapter/verse values are still empty |
| Escape | Press Escape with the list open | Only the list closes; the dialog stays open; Book stays focused; the hidden values stay empty |
| Outside click | Click the stage with the list open | Only the list closes; the dialog and all values stay |
| Choose a book | Click the first option (`Kejadian`) | The field shows the book, the menu closes, and the hidden book id, chapter `1` and verse start `1` are set — the cascade is unchanged |
| Edit | Open an existing passage (entry 46, `Bilangan 1:1`) | The book list stays hidden, Book is not focused, and the field shows the stored book `Bilangan` |
| Narrow viewport | Open `+ Passage` at 320px wide | The menu caps to the window and flips above the field if needed; it stays inside the viewport |
| Song picker (unchanged) | Open `+ Song` | Its search field still opens on its own when typed into/focused; not changed by this slice |

## Measured (probe.py, 1440×900, Chromium)

```
new:               menuVisible true  inputFocused true  options 66  book/chapter/verse_start all ""
new_after_escape:  menuVisible false dialogOpen true    inputFocused true  values still ""
chosen:            inputValue "Kejadian" bookValue "67" chapter "1" verse_start "1" menuVisible false
edit (entry 46):   menuVisible false inputFocused false inputValue "Bilangan" bookValue "70" chapter "1" verse_start "1"
```

`probe.py` prints the same JSON. Run it with the venv Python:

```
/home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python \
  specs/272-open-book-filter-on-new-passage/preview/probe.py
```

## E2E

`tests/e2e/test_entry_pickers.py` gains four tests:

- `test_new_passage_opens_with_the_book_filter_open` — menu visible, Book focused, query empty,
  hidden values empty, Matius visible (no click on the menu);
- `test_outside_click_closes_only_the_book_menu` — the outside click closes only the menu,
  one dialog, values unchanged;
- `test_narrow_viewport_caps_the_open_book_menu` — 320×900, menu inside the viewport;
- `test_edit_passage_leaves_the_book_filter_closed` — menu hidden, input not focused, stored
  Mateus and hidden values.

They run at 1440×900 because the suite's default 1200×900 has the drawer/backdrop pointer
interception recorded on ITEM-174, which is unrelated to this slice; at 1440×900 all four pass,
and the new/outside/320 tests fail with the menu hidden when `static/web/entries.js` is stashed
(red → green verified); the edit test passes either way.