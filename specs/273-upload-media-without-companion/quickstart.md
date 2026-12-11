# Quickstart: upload a media entry file without the companion

**Spec**: `specs/273-upload-media-without-companion/spec.md`

## Prerequisites

- The existing local stack (see `README.md`): Python 3.12 environment with dependencies installed; Playwright Chromium installed for E2E (`python -m playwright install chromium`).
- For a *manual* companion-free upload from a real browser: the `GKPS_R2_*` variables set on the Django deployment (production already has them, spec 112), **and** the bucket CORS rule from research D007 — allow `PUT` with `Content-Type` on the private bucket. Permanent origins (owner ruling, 2026-12-11): the Compose port `http://localhost:63404` and `http://127.0.0.1:63404`, production `https://multimedia-gkps-klender-web-production.up.railway.app`, staging `https://multimedia-gkps-klender-staging.up.railway.app`. Any test-port origins added for local verification (e.g. `http://localhost:63505`) are temporary and **must be removed from the policy when this slice's branch/worktree is finished**. Without the rule the browser blocks the transfer even though the signed URL is valid.
- To verify the *refusal* path manually, point a local Django at an env without `GKPS_R2_*`.

## Setup

```sh
python -m pip install -r requirements.txt   # if not already installed
```

No migrations: this slice changes no model (`data-model.md`).

## Run

```sh
python manage.py runserver                  # existing dev server; nothing new starts
```

Open the editor on any service, choose **+ Media** (or Edit on a media entry). With the companion stopped (`docker compose stop media` if it is running), the Upload tab is the companion-free path; with it running, today's local flow is unchanged.

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Existing cloud/unit behaviour relied on | `python manage.py test multimedia.web.test_media --noinput -v 1` | All existing tests pass unchanged (register, begin/complete ordering, unconfigured-fails-closed, cleanup) |
| Companion-free upload end to end | `python manage.py test tests.e2e.test_media_library --noinput -v 1` | New companion-down cases pass: entry created from an uploaded file, bytes hash to the entry sha at the fake R2 endpoint, unsupported/empty refused, unconfigured refused with the file retained; all pre-existing companion-present cases unchanged |
| Editor/projector regression | `python manage.py test multimedia.web.tests tests.e2e.test_projector tests.e2e.test_obs_dock --noinput -v 1` | Green |
| Full local lane | `docker compose exec -T web python manage.py test --exclude-tag=e2e --noinput -v 1` | Green (the suite the push step runs) |

## Not yet runnable

- The new companion-down E2E cases and the manual browser check above: they exercise code this slice has not written yet. They become runnable as the tasks land; until then the Verify table's first row (existing behaviour) is the runnable part.
