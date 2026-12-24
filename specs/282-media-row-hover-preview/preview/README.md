# Preview — spec 282

Live preview at `http://127.0.0.1:8767/media-library/` (open `/`, click the Media Library
rail). Start the server from this worktree with:

```
DJANGO_DEVELOPMENT_MODE=true ../multimedia-gkps-klender/.venv/bin/python manage.py runserver 127.0.0.1:8767 --noreload
```

(one level up from the worktree's parent is this machine's main checkout, which holds the
venv; adjust if yours differs.)

The candidate change lives in the worktree's `static/styles/design/components.css` and
`static/web/media-library.js`, uncommitted, per spec 239's live-preview practice. Measure it
with `probe.py` (same interpreter), which mocks the companion at the route layer:

```
../multimedia-gkps-klender/.venv/bin/python specs/282-media-row-hover-preview/preview/probe.py http://127.0.0.1:8767 after
```

To re-take the before numbers, stash only the two static files
(`git stash push -- static/styles/design/components.css static/web/media-library.js`), run
the probe labelled `before`, then `git stash pop`.

Hover a row to see its fill and buttons, Tab into a row's buttons for the focus reveal, and
click a row's filename to open the Preview dialog. The probe's sample files are mocked
companion entries, so the dialog loads the mocked image bytes.
