# Quickstart — mobile reading layout revamp (296)

Runnable now (preview/reading), except the slice's own new tests, which do not exist until Implement — marked as such per SDD-12.

## Preview (this slice)

Open the static preview over `file://` — no server, no build:

```
specs/296-mobile-reading-layout/preview/index.html
```

## Run the app (existing stack, per docs/ARCHITECTURE.md)

```
docker compose up            # local stack; web service serves the reading shell
```

Then click through from the home/index URL at phone widths (320×568, 390×844, 720px boundary) — the owner's verification path, not deep links alone.

## Checks

Fast lane (existing, per ARCHITECTURE):

```
docker compose exec -T web python manage.py test --exclude-tag=e2e --noinput -v 1
docker compose exec -T web python manage.py check
docker compose exec -T web python manage.py makemigrations --check --dry-run
```

E2E (existing harness; this slice's phone-viewport tests are added during Implement):

```
docker compose exec -T web python -m playwright install chromium   # once
docker compose exec -T web python manage.py test --tag=e2e --noinput -v 1   # targeted classes preferred during the slice
```

Not-yet-runnable: the slice's new phone-viewport E2E/geometry probes (tests are written red-first during Implement, per TDD and the traceability table in `plan.md`).
