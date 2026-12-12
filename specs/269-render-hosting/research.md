# Research: Render Free hosting for production and staging

**Spec**: `specs/269-render-hosting/spec.md`
**Unknowns remaining**: 0

## D001 — Render Free is the target host

- **Decision**: Use Render Free for production and staging; keep Railway as the documented alternative but not this slice's target.
- **Rationale**: The user chose Render after comparing Railway/Render; Render's 750 instance-hours/month and build minutes cover the observed service window, and the repo's existing GitHub Actions workflow pattern can orchestrate the migration/deploy. Railway remains viable but has the tighter $5 usage credit and no custom domain/cron.
- **Alternatives considered**: Reactivate Cloud Run after fixing billing (not a free-host migration; billing still suspended); Railway Free (tighter credit, default domain limitations); Render paid (not the user's goal); manual per-deploy migration (rejected: a missed run is exactly the ITEM-279 failure).
- **Provenance**: owner decision; render.com pricing/free docs; repo `docs/PROCESS.md` and the existing GitHub Actions workflows.

## D002 — Migrations run in GitHub Actions before the Render deploy

- **Decision**: The workflow checks out the deploy commit, runs `python manage.py migrate` against the target Neon database, and only then triggers the Render deploy via its API.
- **Rationale**: Render Free has no pre-deploy command (paid-only), and a migration that fails must leave the previous revision serving. GitHub Actions is already used by the repo for deploys; it can run the migration and trigger the Render deploy in one ordered workflow.
- **Alternatives considered**: Render paid pre-deploy/job (rejected: not free); manual migration by a person (rejected: manual/missed run); run migrations in the Docker build (rejected: build-time DB access is not a deploy hook and runs on every build); Cloud Run job (rejected: leaving the current host).
- **Provenance**: owner decision; render.com free-plan/pre-deploy docs; repo `.github/workflows/*.yml` and ITEM-279.

## D003 — Render auto-deploy is off; the workflow triggers the deploy

- **Decision**: The Render services are created with auto-deploy disabled; the GitHub Actions workflow calls the Render deploy endpoint after the migration.
- **Rationale**: With auto-deploy on, a push could start the Render build before/parallel to the migration. The workflow is the single ordering point; the owner accepted this trade-off.
- **Alternatives considered**: auto-deploy on and migrate after the deploy (rejected: new code may serve before the migration); auto-deploy on and a paid pre-deploy (rejected: free plan); manual deploy each time (rejected: not automatic).
- **Provenance**: owner decision; render.com auto-deploy docs; repo workflow patterns.

## D004 — The default Render hostnames are the production/staging URLs

- **Decision**: Use `https://multimedia-gkps-klender.onrender.com` and `https://multimedia-gkps-klender-staging.onrender.com`, subject to Render availability. DuckDNS is not used as an alias; the old DuckDNS names are retired with the cutover.
- **Rationale**: DuckDNS supports only A/AAAA/TXT, not CNAME, so it cannot point the root at Render's CNAME-based default. The owner accepted the default Render hostnames on 2026-12-10.
- **Alternatives considered**: CNAME-capable DNS/custom domain (owner declined for this slice); keep DuckDNS with an A record (rejected: Render's HTTPS/CNAME requirement; unverified and not chosen); old Cloud Run URLs (rejected: suspended).
- **Provenance**: owner decision; DuckDNS record limits; render.com custom-domain docs.

## D005 — No free pre-deploy is assumed; the workflow is the only ordering point

- **Decision**: The plan treats Render Free as having no pre-deploy command. If a future plan adds one, the workflow can keep the migration step or move it to the platform after a documented check.
- **Rationale**: Render's Blueprint/API docs mark `preDeployCommand` as available for paid web services/private services/background workers; the free plan does not include it. The workflow is the free ordering mechanism.
- **Alternatives considered**: paid pre-deploy/job (rejected: not free); assume pre-deploy works on free (rejected: docs say otherwise); build-time migration (rejected: not a deploy hook).
- **Provenance**: research; render.com Blueprint/API docs; repo `docs/PROCESS.md`.

## D006 — The scheduled cleanup moves to a GitHub Actions schedule

- **Decision**: The media cleanup route is invoked by a GitHub Actions scheduled workflow (or another owner-approved free scheduler), not a Render cron/one-off job.
- **Rationale**: Render Free has no cron jobs/one-off jobs; GitHub Actions is already available and free within its usage limits for this schedule. The cleanup endpoint is already in the app.
- **Alternatives considered**: Render cron/one-off (rejected: free-plan restriction); manual cleanup (rejected: not automatic); external cron service (possible but adds a dependency; owner preference is the existing GitHub Actions path).
- **Provenance**: research; render.com free-plan limits; repo cleanup route; GitHub Actions docs.

## D007 — Rollback is the previous Render revision plus a recorded Neon backup/restore

- **Decision**: The default rollback target is the previous Render revision. For schema-changing migrations, the pipeline records the Neon backup/restore step before the deploy; the exact backup/restore procedure is a Plan decision, not an automatic reverse migration.
- **Rationale**: Render can redeploy a previous revision, but a Django migration may not be reverse-safe. The app's data lives in Neon; a backup/restore is the safe schema rollback path. The spec records which migrations are reversible.
- **Alternatives considered**: automatic reverse migrations (rejected: not all migrations are reversible); redeploy only and accept data risk (rejected: too risky for a production release); paid Render backup (rejected: not free; Neon's own backup/restore is the path).
- **Provenance**: research; Django migration reversibility; Neon backup/restore docs; repo ITEM-279.

## D008 — Secrets live in Render environment and GitHub Secrets, never the repo

- **Decision**: The Render service holds the app environment (Neon URL, secret key, R2/media handoff, Cron secret); the GitHub Actions workflow uses GitHub Secrets for the Neon URL and Render API key and the app secrets needed for the migration. No secret value is committed.
- **Rationale**: The repo already uses environment/secret indirection for Cloud Run; the same principle applies. The workflow must not print or commit secrets; the Render service owns its runtime env.
- **Alternatives considered**: committed `.env` (rejected: secret leak); GitHub-hosted secrets only (rejected: the Render service also needs the runtime env); manual entry each deploy (rejected: not repeatable).
- **Provenance**: research; repo settings/secret patterns; GitHub/Render secret docs.

## D009 — Free-plan limits and build/usage are explicit

- **Decision**: The plan assumes Render Free's 750 instance-hours/month, 500 build minutes/month, 512 MB/<1 CPU, 15-minute spin-down, and no cron/one-off/pre-deploy. The workflow reports usage before exhaustion and does not assume a paid plan.
- **Rationale**: The app's 512 Mi/1 CPU shape fits the free plan; the service window and the 10 s polls keep it awake during services. The free build minutes may be tight for two services; the plan has a registry fallback if Render's free build limits are insufficient.
- **Alternatives considered**: paid Render (rejected: not the user's goal); Railway Free (rejected for this slice); reduce image/build time (fallback, recorded); assume unlimited (rejected: false).
- **Provenance**: research; render.com free-plan docs; repo `Dockerfile.cloudrun`/settings.

## D010 — The old Cloud Run workflows/URLs are retired with the cutover

- **Decision**: The Render workflows replace the GCP-only deploy path for the cutover. The old Cloud Run services stay suspended; their GitHub Actions workflows are disabled or retired as part of the delivery, and the old DuckDNS names are retired. The repo records the reason and the cutover order.
- **Rationale**: Leaving the GCP workflows enabled would point at suspended services and create a false deploy path; the old DuckDNS names would break once the default Render hostnames are live. The cutover order is: create/configure Render services, migrate/deploy, smoke, then disable/retire the old path.
- **Alternatives considered**: keep the GCP workflows alongside (rejected: duplicate/conflicting deploy paths); keep the DuckDNS names (rejected: no CNAME; owner accepted the default); remove the old workflows before the Render deploy is verified (rejected: no rollback path; retire after smoke).
- **Provenance**: owner decision; repo workflows/ITEM-279; DuckDNS limits; Render custom-domain docs.

## Open

<!-- empty when Phase 0 is finished; anything here blocks Phase 1 -->