# Quickstart: idle-poll redraw guard (spec 283)

Runnable now; nothing here is marked not-yet-runnable.

## Run the live preview

From this worktree (venv lives in the main checkout one level up):

```
DJANGO_DEVELOPMENT_MODE=true ../multimedia-gkps-klender/.venv/bin/python manage.py runserver 127.0.0.1:8767 --noreload
```

Open `/`, click the Media Library rail, and watch the list sit still: hover a row, Tab
into it, and leave it idle — nothing blinks, focus stays. (File rows come from the
companion on `127.0.0.1:63174`, which only accepts recorded origins: record
`http://127.0.0.1:8767` on the companion's own page if the list says unavailable. The
probe below mocks the companion and needs no recording.)

## Measure (gate-1 probe)

```
../multimedia-gkps-klender/.venv/bin/python specs/283-library-poll-blink/preview/probe.py http://127.0.0.1:8767 after
```

Counts list replacements, first-row identity and focus survival over 5 idle seconds on
the real 2-second poll. Stash `static/web/media-library.js` to re-take the `before`
numbers (4 replacements, focus lost).

## Run the targeted tests

```
../multimedia-gkps-klender/.venv/bin/python manage.py test tests.e2e.test_media_library_poll tests.e2e.test_media_row_actions tests.e2e.test_media_library.MediaLibraryE2ETests.test_a_library_refresh_never_moves_a_row tests.e2e.test_media_library.MediaLibraryE2ETests.test_the_library_list_is_drawn_once_per_refresh --noinput -v 1
```
