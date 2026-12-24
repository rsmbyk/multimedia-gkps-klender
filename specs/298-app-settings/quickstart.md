# Quickstart: Hidden authenticated app settings page

Links to [`plan.md`](plan.md) (traceability), [`data-model.md`](data-model.md) (models, migrations, and invariants), and [`contracts/endpoints.md`](contracts/endpoints.md) (HTTP, CLI, and activity capture contracts) instead of duplicating them.

## Prerequisites

- Python 3.11 on Windows (`py -3.11`) with SQLite development mode (`$env:DJANGO_DEVELOPMENT_MODE="True"`) for local unit/integration tests, OR Docker Compose (`requirements-dev.txt`) for full PostgreSQL + Playwright E2E runs.
- `APP_SETTINGS_TOTP_SECRET` environment variable (optional on first boot when signing in via superuser password fallback; generated via management command below to enable 6-digit authenticator TOTP and the `Show QR code` popup).

## Baseline runnable checks (today)

System check on this worktree:

```powershell
$env:DJANGO_DEVELOPMENT_MODE="True"
py -3.11 manage.py check
```

Static Gate 1 preview (`http://127.0.0.1:8768/specs/298-app-settings/preview/index.html` or open directly in a browser):

```powershell
py -3.11 -m http.server 8768 --bind 127.0.0.1
```

## Verify (baseline tests currently runnable)

| Check | Command | Expected |
| --- | --- | --- |
| Existing web endpoint & error suite | `$env:DJANGO_DEVELOPMENT_MODE="True"; py -3.11 manage.py test multimedia.web.tests.ErrorPageTests multimedia.web.tests.MaintenanceModeTests multimedia.web.tests.PublicEndpointTests --noinput -v 1` | Existing tests pass (29 tests green; verifies `routing/R4`–`R5` baseline before changes) |
| Existing legacy tatib API compatibility | `$env:DJANGO_DEVELOPMENT_MODE="True"; py -3.11 manage.py test multimedia.api.tatib.tests --noinput -v 1` | 2 legacy API tests green |

## Not yet runnable (until Implement after Gate 2 approval)

The commands below require code, migrations, templates, or E2E files that will be created only after Gate 2 is accepted:

- **Apply schema & backfill migrations**:
  ```powershell
  $env:DJANGO_DEVELOPMENT_MODE="True"
  py -3.11 manage.py migrate
  py -3.11 manage.py makemigrations --check --dry-run
  ```
- **Provision TOTP secret in environment**:
  ```powershell
  $env:DJANGO_DEVELOPMENT_MODE="True"
  py -3.11 manage.py generate_settings_totp
  ```
- **Slice unit, migration, and integration suite (`app_settings`, `bible`, `songs`, `web`, `api`)**:
  ```powershell
  $env:DJANGO_DEVELOPMENT_MODE="True"
  py -3.11 manage.py test multimedia.app_settings multimedia.bible multimedia.songs multimedia.web multimedia.api.songs multimedia.api.tatib --noinput -v 1
  ```
- **Playwright E2E acceptance suite (`tests/e2e/test_app_settings.py`, requires Docker Compose or environment with `playwright` + Chromium installed)**:
  ```sh
  docker compose exec -T web python manage.py test tests.e2e.test_app_settings --noinput -v 1
  ```
