# Preview: Centre the custom error card on the page

**Spec**: `specs/301-error-page-centering/spec.md`
**Shape**: `live`
**Open**: `/no-such-page-300` (the 404 error card) and `/settings/` (the
sign-in sibling) on the server below

## Run

From the slice worktree root (the error handlers only answer with DEBUG off,
and static files must be collected for the manifest storage):

```sh
~/Projects/multimedia-gkps-klender/.venv/bin/python manage.py collectstatic --noinput
DJANGO_DEBUG=False DJANGO_DEVELOPMENT_MODE=True \
  ~/Projects/multimedia-gkps-klender/.venv/bin/python manage.py runserver 0.0.0.0:8767 --noreload
```

Then open `http://127.0.0.1:8767/no-such-page-300` in a browser. A browser
navigation (`Accept: text/html`) gets the HTML card; `curl` without that
header gets the JSON `{"detail": "Not found."}` — that split is spec 294's
behaviour, unchanged here.

## States to click through

| State | How to reach it | What to look for |
| --- | --- | --- |
| error card (404) | open `/no-such-page-300` | card centred on both axes at desktop width; home link hover / focus / active unchanged |
| error on `/` itself (no home link) | no live route on this server errors at `/` (home answers 200); verified at handler level — `server_error` at `/` renders no link, `page_not_found` off-home renders it — and the link-less card's centring measured on the same CSS/markup (dx/dy 0px, 473.75×293.59px at 1440×900) | no "Back to home" button; card still centred |
| settings sign-in | open `/settings/` | card horizontally centred; its existing bottom-heavy padding keeps it 28px above centre vertically |
| responsive | resize to 390×844 | card fills the width minus 32px and stays centred |

## Live or static

**Live** — served from the slice worktree's own code (with the preview edit
applied, uncommitted), its own route, components and tokens, running. The
measurements in `../spec.md` §UI/UX were taken against this server: before
the edit the card centre sat 467.125px left of the viewport centre at
1440×900 (dy 0px); after, dx/dy are 0px at 1440×900 and 390×844, with the
card box unchanged at 473.75×361.59px.

The maintenance notice shares the same `.maintenance` shape; on this server
`/` serves the reading home (maintenance mode is off), so that sibling is
covered by the shared-class mechanism and the sign-in measurement above
rather than its own live route here.
