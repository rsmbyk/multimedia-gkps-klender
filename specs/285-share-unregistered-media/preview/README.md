# Preview: share a local file with no server identity (spec 285)

**Live preview** at `http://127.0.0.1:8768/media-library/` — the existing screen with this
slice's candidate applied in the worktree (repo practice, spec 282). Nothing is committed
before Fold.

## Run it (from this worktree)

```
DJANGO_DEVELOPMENT_MODE=true ../multimedia-gkps-klender/.venv/bin/python manage.py runserver 127.0.0.1:8768 --noreload
```

Open `/`, click the Media Library rail. File rows come from the companion on
`127.0.0.1:63174`, which only accepts recorded origins: record `http://127.0.0.1:8768` on
the companion's own page (`http://127.0.0.1:63174/`) if the list says unavailable.

## States reachable by hand

- **Rest / hover / focus** — a row's Share button (36 × 36px, spec 282's reveal) — unchanged
  by this slice.
- **Share an unregistered file** — with the candidate running, Share sends the file's
  metadata to begin; the identity is registered server-side and the upload starts (transfer
  ring in the rail). Against the shipped code (stash the candidate files) the same click
  alerts `Unexpected token '<', "<!DOCTYPE "... is not valid JSON`.
- **Refused share** — stub or misconfigure so begin refuses (e.g. point the page at a
  server without this slice): the alert carries the server's sentence, or
  `Transfer unavailable (HTTP <status>)` for a refusal below the view — never a parse
  error.

No probe script: this slice changes no geometry, so nothing needs measuring beyond the
button spec 282 already froze; the before/after alert strings are the measured surface
(`spec.md §UI/UX`), and the E2E at Implement drives the same states.
