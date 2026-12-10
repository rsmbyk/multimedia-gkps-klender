# Feature Specification: Render Free hosting for production and staging

**Slice**: `specs/269-render-hosting`
**Branch**: `feat/269-render-hosting`
**Created**: 2026-12-10
**Status**: Accepted at gate 1, 2026-12-10
**Input**: "replace the suspended Cloud Run hosting with Render Free for production and staging; the only thing I care about is whether you can set it up through an API/CLI, and whether the deploy and migrations stay automatic."

This slice changes where the public app runs. It does not change the product's screens, data model, or business behaviour. The current Cloud Run services are suspended and return 503; this slice moves production and staging to Render Free and replaces the GCP-only deploy/migrate steps with a repo-reviewable GitHub Actions pipeline.

## User Scenarios & Testing

### US1 — Production and staging run on Render Free (P1)

**Why this priority**: the product is unavailable while Cloud Run is suspended; this is the first thing worth restoring.

**Independent Test**: deploy both services, then request `/` and `/api/songs/books/` on each live URL and observe 200 responses with the expected app markup/API shape.

**Acceptance scenarios**

1. **Given** the Render production and staging services are connected to this repository and built from `Dockerfile.cloudrun` **When** a deploy completes **Then** `/` and `/api/songs/books/` return 200 on each service, with the production and staging environments separated.
2. **Given** the service is idle past the free plan's spin-down **When** a request arrives **Then** the service wakes and serves the request; the live projector/dock 10 s polls keep it awake during a service.
3. **Given** the service runs on the free plan **When** its monthly hours/build minutes are near the limit **Then** the pipeline reports usage before exhaustion and does not silently depend on a paid plan.

### US2 — A deploy runs the migrations against the image being deployed (P1)

**Why this priority**: the last release deployed code whose migrations never ran; the same failure must not recur on the new host.

**Independent Test**: add a throwaway migration, push it, and observe the migration run before the new revision is served; then remove the migration and confirm the pipeline still works.

**Acceptance scenarios**

1. **Given** a commit adds a migration **When** the GitHub Actions workflow runs **Then** the migration is applied to the target database before the Render deploy is triggered.
2. **Given** the migration fails **When** the workflow runs **Then** the workflow fails and no Render deploy is triggered; the previous revision keeps serving.
3. **Given** the deploy succeeds **When** the new revision receives a request **Then** the migration is present and the app routes that need it return 200.

### US3 — The pipeline is reviewable and reversible (P1)

**Why this priority**: the GCP-only triggers are invisible to review; the new pipeline must live in the repository and be able to roll back.

**Independent Test**: inspect the workflow files and render settings; run a rollback to the previous Render revision and smoke-test the app.

**Acceptance scenarios**

1. **Given** the workflow files and service settings are in the repository/dashboard **When** a reviewer reads them **Then** the build, migration, deploy, environment variables, secrets references and rollback path are visible.
2. **Given** a bad revision **When** the previous Render revision is redeployed **Then** the app serves the previous image and the smoke test passes; any schema change is handled by the recorded rollback/backup step, not by an implicit revert.

### US4 — The agreed production URL is used (P1)

**Why this priority**: the live service and operators use a public URL; changing it silently would break links and the OBS setup.

**Independent Test**: compare the live URL on Render with the recorded production URL; resolve the DNS and check the service responds.

**Acceptance scenarios**

1. **Given** the chosen URL strategy **When** the service is deployed **Then** the public URL is the one recorded in the spec and the live service responds on it.
2. **Given** DuckDNS cannot provide a CNAME **When** the default Render URL is chosen **Then** the production/staging URLs are the Render hostnames and the old DuckDNS names are retired or redirected by an explicit owner decision.

### Edge Cases

- **When** a migration is destructive or not backward-compatible with the old image **Then** the pipeline records the risk and the rollback/backup step before the deploy; the default migrate-then-deploy order is only acceptable for compatible migrations.
- **When** the Render free plan runs out of hours/build minutes **Then** the pipeline/alerts report it and the service does not silently fail; the user decides whether to pay or move again.
- **When** the Render free plan has no pre-deploy command **Then** the migration is a GitHub Actions step, not a platform pre-deploy; the workflow is the only place the order is enforced.
- **When** the service is cold-starting **Then** the smoke test retries within a bounded window and reports the wait rather than treating a 502/503 as a code failure.
- **When** a secret is missing **Then** the build/deploy fails loudly and no placeholder value is used in production.

## Requirements

### Functional

| ID | Requirement | Capability |
| --- | --- | --- |
| FR-001 | Production and staging SHALL run as separate Render web services built from `Dockerfile.cloudrun`, with separate environments and databases. | `infrastructure/R001` (new) |
| FR-002 | A GitHub Actions workflow SHALL build/let Render build the service, apply the new commit's migrations to the target database, and only then trigger the Render deploy. | `infrastructure/R001` (new) |
| FR-003 | A failed migration SHALL fail the workflow and prevent the Render deploy; the previous revision SHALL remain serving. | `infrastructure/R001` (new) |
| FR-004 | The workflow SHALL use GitHub Secrets for the Neon URL, Render API key and the application secrets needed for migration; no secret SHALL be committed. | `infrastructure/R001` (new) |
| FR-005 | The Render service SHALL be configured with the app's environment (Django settings, allowed hosts, static storage, R2/media handoff, Cron secret) and no free pre-deploy command SHALL be assumed. | `infrastructure/R001` (new) |
| FR-006 | A smoke test SHALL check the live production/staging routes after deploy and fail the workflow if the app does not serve. | `infrastructure/R001` (new) |
| FR-007 | A rollback path SHALL redeploy the previous Render revision and, where schema changed, use the recorded backup/restore step; the pipeline SHALL document which migrations are reversible. | `infrastructure/R001` (new) |
| FR-008 | The scheduled media cleanup SHALL continue on the new host without a Render cron/one-off job, using a GitHub Actions schedule or the owner's approved equivalent. | `infrastructure/R001` (new) |
| FR-009 | The pipeline SHALL report the free plan's monthly hours/build minutes and fail or warn before exhaustion; no paid plan SHALL be assumed. | `infrastructure/R001` (new) |
| FR-010 | The production/staging URLs SHALL be the agreed URLs; the DuckDNS records and any old Cloud Run URLs SHALL be handled by an explicit owner decision. | `infrastructure/R001` (new) |

### Key Entities

- **Render service** — one web service per environment (production, staging), built from the repository/Dockerfile, with its own environment variables, plan, region and deploy state.
- **GitHub Actions workflow** — the repo-reviewable pipeline: checkout, install/run migration, trigger Render deploy, smoke test, report/rollback hook.
- **Neon database** — the target database per environment; migrations run against the target before the deploy.
- **Render API key / GitHub Secrets** — the credentials for triggering deploys and reading the Neon URL; stored outside the repository.
- **Deployment revision** — the Render service's current and previous revisions; the rollback target.
- **Migration** — a Django migration from the new commit; the pipeline must apply it to the image/commit being deployed.

## Success Criteria

| ID | Criterion | How it is measured |
| --- | --- | --- |
| SC-001 | Production and staging each return 200 on `/` and `/api/songs/books/` after a clean deploy. | Live HTTP checks on both URLs; expected app/API responses. |
| SC-002 | A commit adding a migration reaches the service only after that migration is applied. | Workflow log order: migrate succeeds, then deploy trigger; a test migration proves the order. |
| SC-003 | A failing migration prevents the deploy and leaves the previous revision serving. | Deliberately broken migration in a non-production branch; workflow red, no deploy, old revision 200. |
| SC-004 | The pipeline is visible in the repository and a rollback to the previous revision passes the smoke test. | Workflow files inspected; rollback run on a non-production environment; smoke checks pass. |
| SC-005 | No secret is committed; the workflow uses GitHub Secrets and the Render service uses its own environment. | Repository search for secret values; secret references in the workflow/service settings. |
| SC-006 | The chosen URL serves the app and the old DuckDNS/Cloud Run URLs are handled by an explicit decision. | DNS/HTTP check on the chosen URL; recorded retirement/redirect. |
| SC-007 | The free-plan usage is within the documented limits for the observed service window, or the pipeline alerts before exhaustion. | Render usage/dashboard plus the pipeline's usage report; 750 hours/500 build minutes baseline. |

## UI/UX

`n/a — no visible UI change; this is a deployment/platform slice.`

## Assumptions

- Render Free is the target; Railway was considered but the conversation settled on Render. If Railway is chosen instead, the workflow and service settings change; the migration/rollback requirements stay.
- Render Free builds the Docker image from `Dockerfile.cloudrun`; the GitHub Actions workflow does not need to push to a container registry for the deploy. If Render's free build limits are insufficient, the workflow builds/pushes to a registry and Render pulls that image; the decision is recorded before implementation.
- Render Free has no pre-deploy command; the migration is a GitHub Actions step before the deploy. The workflow uses migrate-then-deploy, which is acceptable for additive/backward-compatible migrations; destructive migrations require the recorded backup/rollback step.
- The Render service has auto-deploy disabled; the GitHub Actions workflow triggers the deploy after the migration. Otherwise a push and the migration could race.
- The production/staging URLs are the default Render hostnames (`https://multimedia-gkps-klender.onrender.com` and `https://multimedia-gkps-klender-staging.onrender.com`, subject to Render availability); the owner accepted this on 2026-12-10. DuckDNS is not used as an alias unless the owner later asks; the old DuckDNS names are retired with the cutover.
- The live projector/dock 10 s polls keep the service awake during a service; the public site may cold-start otherwise. This is accepted for production during services; staging can cold-start.
- The app's 512 Mi/1 CPU shape fits the free plan's 512 MB/<1 CPU; if the free plan is too small, the workflow/image is adjusted before deploy.
- The scheduled cleanup runs from GitHub Actions (or another owner-approved free scheduler); Render Free has no cron/one-off jobs.
- The previous Render revision is the rollback target; schema rollback uses the Neon backup/restore step, not an automatic migration reverse.

## Clarifications

### Session 2026-12-10

- Q: Which host? → A: Render Free, with Railway as the rejected alternative for this slice.
- Q: How should migrations run? → A: GitHub Actions before the Render deploy; no free Render pre-deploy.
- Q: Does a GitHub push deploy automatically? → A: Render can auto-deploy if enabled; this slice disables auto-deploy and lets the workflow trigger the deploy after the migration.
- Q: What URL? → Owner accepted the default Render hostnames on 2026-12-10: production https://multimedia-gkps-klender.onrender.com and staging https://multimedia-gkps-klender-staging.onrender.com, subject to Render availability; the dashboard/CLI confirms the exact hostnames. The old DuckDNS names are retired with the cutover.
- Q: How should rollback work? → A: previous Render revision plus the recorded Neon backup/restore for schema changes; the exact backup step is a Plan decision.
- Q: What about the scheduled cleanup? → A: GitHub Actions schedule or another owner-approved free scheduler; no Render cron/one-off job.
- Zero open clarification markers remain. The URL question was answered by the owner on 2026-12-10; the default Render hostnames are accepted.