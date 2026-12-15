# Quickstart: core public operational and discovery endpoints

Links to [`plan.md`](plan.md) (traceability), [`data-model.md`](data-model.md) (`none` — read-only queries), and [`contracts/endpoints.md`](contracts/endpoints.md) (HTTP contracts) instead of duplicating them.

## Baseline runnable check (today)

On this Windows host (`py -3.11` with SQLite development mode, since host Python 3.14 lacks `cgi` required by Django 4.0.1):

```powershell
$env:DJANGO_DEVELOPMENT_MODE="True"
py -3.11 manage.py test multimedia.web.tests.ErrorPageTests multimedia.web.tests.MaintenanceModeTests --noinput -v 1
```

## Slice tests (not yet runnable until Implement creates `PublicEndpointTests`)

```powershell
$env:DJANGO_DEVELOPMENT_MODE="True"
py -3.11 manage.py test multimedia.web.tests.PublicEndpointTests --noinput -v 1
```

## Docker Compose equivalent (where Docker is running)

```sh
docker compose exec -T web python manage.py test multimedia.web.tests.PublicEndpointTests multimedia.web.tests.ErrorPageTests multimedia.web.tests.MaintenanceModeTests --noinput -v 1
```

## Manual smoke (optional local check)

```powershell
$env:DJANGO_DEVELOPMENT_MODE="True"
$env:SITE_INDEXABLE="True"
py -3.11 manage.py runserver 127.0.0.1:8000
```

```sh
curl -i http://127.0.0.1:8000/healthz
curl -i http://127.0.0.1:8000/status
curl -i http://127.0.0.1:8000/robots.txt
curl -i http://127.0.0.1:8000/sitemap.xml
curl -I http://127.0.0.1:8000/favicon.ico
curl -i http://127.0.0.1:8000/.well-known/security.txt
```
