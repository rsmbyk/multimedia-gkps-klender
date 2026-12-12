# Data Model: Render Free hosting for production and staging

**Spec**: `specs/269-render-hosting/spec.md`

This slice changes deployment state, not the app's product data model. The Django models, tables, and API payloads are unchanged; the new entities are deployment/runtime objects.

## Entities

### Render service

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `name` | string | unique per workspace; e.g. `multimedia-gkps-klender`, `multimedia-gkps-klender-staging` | FR-001 |
| `environment` | enum | `production` \| `staging` | FR-001 |
| `repo` | string | this repository; branch `main` for production, `develop` for staging | FR-001 |
| `dockerfilePath` | string | `Dockerfile.cloudrun` | FR-001 |
| `plan` | string | `free` | FR-001/D009 |
| `autoDeploy` | boolean | `false` | D003 |
| `envVars` | map | app env; secrets referenced by Render secret/env integrations | FR-005 |
| `url` | string | default `https://<name>.onrender.com` | D004 |
| `currentRevision` | string | Render revision identifier; rollback target | FR-007 |
| `previousRevision` | string | Render revision before the latest deploy; rollback target | FR-007 |

**Relationships**: Render service 1—n deployment revisions; Render service 1—1 environment variables/secrets set.
**Validation**: production and staging are separate services; each has its own database, env, and current revision; `autoDeploy` is false for both; the plan is free unless explicitly changed by the owner.
**State transitions**: `created → configured → deployed → healthy` (with `failed`/`rolled back` outcomes); a deploy only follows a successful migration.

### GitHub Actions workflow

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `name` | string | e.g. `Deploy Multimedia GKPS Klender production (Render)` / staging | FR-002 |
| `trigger` | event | push to `main`/`develop` or `workflow_dispatch` | FR-002 |
| `ref` | branch | `main` production, `develop` staging | FR-002 |
| `databaseUrlSecret` | secret | GitHub secret; target Neon URL | FR-004 |
| `renderApiKeySecret` | secret | GitHub secret; Render API key | FR-004 |
| `serviceId` | string | Render service ID for the target environment | FR-002/FR-007 |
| `migrationStep` | step | checkout, install, `python manage.py migrate`, fail on error | FR-002/FR-003 |
| `deployStep` | step | trigger Render deploy only after migration success | FR-002/FR-003 |
| `smokeStep` | step | live HTTP checks; fail the workflow if not 200 | FR-006 |
| `status` | enum | `idle`, `migrating`, `deploying`, `healthy`, `failed` | FR-003/FR-006 |

**Relationships**: workflow 1—n runs; workflow 1—1 Render service (per environment); workflow 1—1 target database (via secret).
**Validation**: the deploy step must be conditional on migration success; the workflow must not use a placeholder secret; the service ID and branch must match the environment.
**State transitions**: `idle → migrating → deploying → healthy` or `idle → failed` at any step; a failed migration/deploy leaves the previous revision serving.

### Neon database (target)

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `environment` | enum | `production` \| `staging` | FR-001 |
| `url` | secret | connection string; never committed | FR-004 |
| `appliedMigrations` | set | Django migration table; the migration step applies pending migrations | FR-002 |
| `backup` | object | Neon backup/restore point for schema rollback | FR-007 |

**Relationships**: target database 1—1 Render environment; migration step writes to the target before the deploy.
**Validation**: the migration step uses the target environment's URL; a failed migration stops the workflow; the backup/restore point exists for schema-changing migrations.
**State transitions**: `baseline → migrating → migrated`; a failure leaves the prior schema/revision state for rollback.

### Secret / environment reference

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `name` | string | secret/env name (e.g. `DATABASE_URL`, `DJANGO_SECRET_KEY`, R2 credentials, Cron secret) | FR-004/FR-005 |
| `location` | enum | Render environment vs GitHub secret | FR-004 |
| `committed` | boolean | must be `false` | FR-004/SC-005 |

**Relationships**: Render service 1—n secret/env references; workflow 1—n GitHub secret references.
**Validation**: no secret value in the repository; the workflow uses secret references; missing secrets fail the build/deploy loudly.
**State transitions**: `absent → configured → used`; missing/absent fails the deploy.

### Deployment revision

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `id` | string | Render revision ID | FR-007 |
| `image` | string | image built from the commit/Dockerfile | FR-001 |
| `createdAt` | timestamp | deploy time | FR-007 |
| `status` | enum | `live`, `previous`, `rolled back` | FR-007 |
| `smokeResult` | enum | `passed`, `failed`, `not run` | FR-006 |

**Relationships**: Render service 1—n revisions; the current revision is the live one; the previous is the rollback target.
**Validation**: the previous revision remains available until the new revision passes smoke; a failed smoke triggers the rollback path; schema rollback uses the Neon backup/restore, not an automatic reverse.
**State transitions**: `built → deployed → healthy`; on smoke failure, `rolled back` to the previous revision (and restored schema if required).

### Migration

| Field | Type | Constraints | From |
| --- | --- | --- | --- |
| `commit` | string | the deploy commit | FR-002 |
| `target` | enum | production/staging database | FR-001 |
| `status` | enum | `pending`, `applied`, `failed` | FR-002/FR-003 |
| `image` | string | the commit/image being deployed | FR-002 |

**Relationships**: migration 1—1 target database; migration belongs to the deploy commit; it must complete before the Render deploy.
**Validation**: the migration runs against the target database for the commit being deployed; a failure fails the workflow and prevents the deploy; the migration image/commit matches the deploy.
**State transitions**: `pending → applied → deployed` or `pending → failed`; a failed migration leaves the prior revision serving.

## Invariants

- Production and staging never share a Render service, database, or current revision (FR-001).
- A Render deploy is triggered only after the target migration for the same commit succeeds (FR-002/FR-003).
- A failed migration or deploy leaves the previous revision serving; the workflow is red (FR-003/FR-006).
- No secret value is stored in the repository; secret references are used (FR-004/SC-005).
- The old Cloud Run path and DuckDNS names are not active after the cutover (D010).
- The free plan is the only plan assumed; usage is reported/warned before exhaustion (FR-009).

## Not modelled

- The app's product entities (songs, services, entries, etc.) are unchanged and are modelled in their existing specs/data models; this slice does not add or alter them.
- The exact Render internal revision IDs, Neon backup IDs, and GitHub run IDs are runtime values, not stable domain entities; they are recorded by the platform/workflow and referenced by the rollback/smoke steps.
- The content of the Neon backup/restore procedure is a Plan/implementation detail; the data model records that a backup/restore point exists for schema rollback.