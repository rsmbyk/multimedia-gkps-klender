# Live preview — spec 304

The change is visible only against the real page: it needs the real
`preview.js` focus restoration, the real `<dialog>`, and a Media Library
list fed by the companion. A static page cannot show the stuck-buttons
state, so this slice previews live (SDD-06).

## Run

From the slice worktree root, with the Media Library companion reachable
on `http://127.0.0.1:63174` (so rows list):

```bash
DJANGO_DEVELOPMENT_MODE=True /home/rsmbyk/Projects/multimedia-gkps-klender/.venv/bin/python manage.py runserver 127.0.0.1:8765
```

## Walk it

At `http://127.0.0.1:8765/media-library/`:

1. **Pointer path (the bug, US1):** click any file row's name/icon — the
   Preview dialog opens. Close it with Escape (or the Close button), then
   move the pointer away from the row. Before the fix the row's Share and
   Remove buttons stay painted until something else is clicked; after the
   fix they fade out (200ms) as soon as the pointer leaves the row.
2. **Keyboard path (US2):** Tab to a row, press Enter, then Escape. The
   row keeps focus and its buttons stay painted; Arrow Down/Up walk rows.
3. **Unchanged states:** hover reveals buttons; Tab into a row reveals
   them; at rest they are invisible but their space stays reserved.

Before/after numbers are frozen in `spec.md` §UI/UX (measured by the E2E
probe in `tests/e2e/test_media_row_actions.py`).
