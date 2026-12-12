# Quickstart: Share a local file that has no server identity yet (spec 285)

Runnable now; nothing here is marked not-yet-runnable. Commands run from this worktree
with the main checkout's venv one level up (the worktree has no `.venv` of its own).

## Run the live preview

```
DJANGO_DEVELOPMENT_MODE=true ../multimedia-gkps-klender/.venv/bin/python manage.py runserver 127.0.0.1:8768 --noreload
```

Open `/`, click the Media Library rail. File rows come from the companion on
`127.0.0.1:63174`: record `http://127.0.0.1:8768` on the companion's own page
(`http://127.0.0.1:63174/`) if the list says unavailable. Hover a row, click Share online
on a file with no service entry — the candidate registers its identity and starts the
upload instead of alerting a parse error. (Port 8767 belongs to a parallel slice's
preview.)

## Run the targeted tests

```
DJANGO_DEVELOPMENT_MODE=true ../multimedia-gkps-klender/.venv/bin/python manage.py test multimedia.web.test_media --noinput -v 1
DJANGO_DEVELOPMENT_MODE=true ../multimedia-gkps-klender/.venv/bin/python manage.py test tests.e2e.test_media_library.MediaLibraryE2ETests.test_share_online_registers_a_file_the_server_has_never_seen tests.e2e.test_media_library.MediaLibraryE2ETests.test_share_online_alert_names_the_status_when_the_server_answers_html tests.e2e.test_media_library.MediaLibraryE2ETests.test_share_online_from_fresh_library_page_sends_csrf_token --noinput -v 1
```

(Playwright Chromium must be installed: `playwright install chromium`.)

## Re-run the original repro loop (manual)

Against the preview server above, with R2 variables loaded from the main checkout's
`.env` (values never printed):

```
python3 - <<'PY'
# cookie jar -> GET /media-library/ (sets csrftoken) -> POST begin for an
# unregistered companion sha WITH its {size, family, name} metadata -> expect 200 JSON
# and a MediaIdentity row; POST the same sha WITHOUT metadata to a second unregistered
# sha -> expect 404 {"error": "This file is not registered on the server."}
PY
```

The red proof for the new tests: stash the candidate source files
(`multimedia/web/reading/views.py`, `multimedia/media_handoff.py`,
`static/web/media-handoff.js`, `static/web/media-library.js`,
`static/web/media-entry.js`) and the new cases fail — 404 HTML bodies and a parse-error
alert — then restore.
