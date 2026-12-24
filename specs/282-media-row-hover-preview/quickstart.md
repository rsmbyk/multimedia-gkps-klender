# Quickstart: Media Library file-row actions and click-to-preview (spec 282)

Runnable now; nothing here is marked not-yet-runnable.

## Run the live preview

From this worktree (venv lives in the main checkout one level up):

```
DJANGO_DEVELOPMENT_MODE=true ../multimedia-gkps-klender/.venv/bin/python manage.py runserver 127.0.0.1:8767 --noreload
```

Open `/`, click the Media Library rail. File rows come from the companion on
`127.0.0.1:63174`, which only accepts recorded origins: record
`http://127.0.0.1:8767` on the companion's own page (`http://127.0.0.1:63174/`) if the list
says unavailable. Hover a row for its buttons, click its filename for the preview, Tab to
the list (one stop), Arrow Up/Down between rows, Enter to preview, Tab again into the
focused row's buttons.

## Measure (gate-1 probe)

```
../multimedia-gkps-klender/.venv/bin/python specs/282-media-row-hover-preview/preview/probe.py http://127.0.0.1:8767 after
```

Mocks the companion and Django references at the route layer; prints before/after boxes,
opacities, dialog and keyboard measurements as JSON. Stash the two static files to re-take
the `before` numbers (see `preview/README.md`).

## Run the targeted tests

```
../multimedia-gkps-klender/.venv/bin/python manage.py test tests.e2e.test_media_row_actions tests.e2e.test_media_library tests.e2e.test_stage_keyboard --noinput -v 1
```

(Playwright Chromium must be installed: `playwright install chromium`.)
