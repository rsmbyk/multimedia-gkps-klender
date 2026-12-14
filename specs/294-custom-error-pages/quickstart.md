# Quickstart: custom error pages

Links to `plan.md` (traceability) and `contracts/errors.md` (the
answers contract) instead of duplicating them.

## Targeted tests (the slice's evidence)

From the repo root, against the Compose stack (or any environment with
the pinned deps installed):

```sh
docker compose exec -T web python manage.py test multimedia.web.tests.ErrorPageTests multimedia.web.tests.MaintenanceModeTests --noinput -v 1
docker compose exec -T web python manage.py test multimedia.api --noinput -v 1   # SC-004 sibling: DRF answers unchanged
```

The retirement routing tests live in `multimedia.web.tests` beside
`MaintenanceModeTests` — the full `multimedia.web.tests` module run is
the FR-006 evidence when time allows; no full-suite claim is made from
targeted runs (SC-005).

## Manual smoke (DEBUG off, the production shape)

```sh
DJANGO_DEBUG=false docker compose exec -T web python manage.py runserver 0:8000 &
curl -s -o /dev/null -w '%{http_code}\n' -H 'Accept: text/html' http://127.0.0.1:63404/no-such-page/   # 404, card
curl -s -H 'Accept: application/json' http://127.0.0.1:63404/api/nope/                                 # {"detail": "Not found."}
```

Then open the first URL in a browser: the card, and "Back to home"
lands on `/`.
