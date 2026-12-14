# Quickstart — spec 293

Links: `contracts/README.md` (`none`), `data-model.md` (`none`).

## Run the slice's tests (after Implement)

Targeted first (repo convention: full browser matrix deferred to push):

```bash
python manage.py test tests.e2e.test_inplace_updates tests.e2e.test_navigation_pending --noinput -v 1
python manage.py test tests.e2e.test_editor tests.e2e.test_entries --noinput -v 1
python manage.py test tests.e2e.test_media_library tests.e2e.test_song_sort_retained tests.e2e.test_empty_date_group --noinput -v 1
```

E2E needs a Chromium for Playwright (`python -m playwright install chromium`
once). These commands are marked not-yet-runnable until Implement lands
`tests/e2e/test_inplace_updates.py`; the sibling modules run today.

## Manual smoke

1. Open `/songs/`, edit a song's title, save: the row flashes in place, the
   stage shows no placeholder, a neighbouring row is unchanged.
2. Open a Tata Ibadah, add then delete an entry: the entry enters/leaves on
   stage and contents, neighbours slide, no placeholder frame.
3. Open the Media Library, remove a file: its row exits, rows below slide,
   focus on a surviving row survives.
4. Static preview: open `preview/index.html` (all four motions; reduced
   motion emulated in devtools makes them instant).
