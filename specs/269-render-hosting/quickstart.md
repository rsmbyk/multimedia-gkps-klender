# Quickstart: Render Free hosting for production and staging

**Spec**: `specs/269-render-hosting/spec.md`

## Prerequisites

- A Render account with the workspace and the two services (or the API/CLI access to create them); the owner accepted the default Render hostnames.
- GitHub repository access and the ability to add/change `.github/workflows` and GitHub Secrets.
- Neon production/staging databases (or the existing Neon targets) with the migration target URLs.
- The app's R2/media credentials and the remaining runtime secrets available to the Render service and the migration step.
- Python 3.12 and the repo's `requirements.txt` for the migration step; Docker/local tooling only if validating the image.
- The Render API key and GitHub Secrets stored outside the repo; no secret value is copied into this file.

## Setup

```sh
# From the slice worktree, the two deploy workflows and the cleanup schedule are
# already added at .github/workflows/:
#   render-deploy-multimedia-gkps-klender-production.yml (main)
#   render-deploy-multimedia-gkps-klender-staging.yml (develop)
#   render-cleanup-multimedia-gkps-klender.yml (daily schedule + manual staging)
# Each deploy workflow:
#    - checks out the deploy commit
#    - installs the app's Python dependencies
#    - runs: python manage.py migrate  (target Neon via GitHub secret)
#    - triggers the Render deploy API only after migration success
#    - waits for the deploy to reach `live`
#    - smoke-checks / and /api/songs/books/ with a bounded cold-start retry
#    - prints the Render service/plan for the run log (usage is on the dashboard)
# 2. Configure the Render services with Dockerfile.cloudrun, free plan, auto-deploy off,
#    and the app environment/secrets. Keep production/staging separate.
# 3. Add GitHub Secrets: NEON_PRODUCTION_DATABASE_URL / NEON_STAGING_DATABASE_URL,
#    RENDER_PRODUCTION_SERVICE_ID / RENDER_STAGING_SERVICE_ID, RENDER_API_KEY,
#    DJANGO_PRODUCTION_SECRET_KEY / DJANGO_STAGING_SECRET_KEY,
#    CRON_SECRET_PRODUCTION / CRON_SECRET_STAGING, and the GKPS_R2_* values. Do not commit values.
# 4. Run the staging workflow manually first (workflow_dispatch), then production.
```

The exact Render service-creation commands depend on whether the owner uses the Render dashboard, the Render CLI, or the public API; the workflow itself is the repo-reviewable part. The plan records the service settings and the API/CLI choice for implementation.

## Run

```sh
# Trigger the staging workflow manually, then watch:
#   migration → Render deploy → smoke test
# Then production.
```

## Verify

| Check | Command | Expected |
| --- | --- | --- |
| Staging production routes | `curl -fsS https://multimedia-gkps-klender-staging.onrender.com/` and `.../api/songs/books/` | HTTP 200 with the expected app/API response. |
| Migration order | Workflow log | Migration step succeeds before the Render deploy trigger; the deploy step is skipped on migration failure. |
| Failed migration blocks deploy | Run the workflow with a deliberately broken migration on a non-production branch | Workflow red; no Render deploy; previous revision still 200. |
| Rollback | Redeploy the previous Render revision; smoke-test | Previous image serves; schema rollback uses the recorded Neon backup/restore if required. |
| No secret in repo | Repository search for the secret values / `git grep` for known values | No matches; workflows use `secrets.*` references. |
| Cleanup schedule | `render-cleanup-multimedia-gkps-klender.yml`; manual staging dry run | Schedule runs the production route; the manual dry run targets staging; the route returns the cleanup count. |
| Usage | `Report service plan` step; Render dashboard | The run log records the service/plan; the dashboard shows usage before exhaustion. |

## Not yet runnable

- The live Render service creation and deploy steps require the owner's Render login/API key and the GitHub Secrets; those are not available in this worktree. The workflow files, the migration/smoke/usage commands and the cleanup schedule are prepared and YAML-validated, but the live deploy is not runnable until the owner supplies/authorizes the credentials.
- The Neon backup/restore procedure is platform-specific and is a Plan/implementation detail; the quickstart records the rollback path, not the exact Neon console/API commands.