---
id: ITEM-290
status: done
title: 'Move production and staging from Cloud Run to Render Free'
type: chore
priority: P0
effort: L
created: 2026-12-10
updated: 2026-12-10
spec: specs/269-render-hosting/spec.md
branch: feat/269-render-hosting
pr: 695
issue: 957
closed_at: 2026-12-10
closed_reason: merged into develop (PR #695)
bump: patch
release_version: 1.52.0
---

# ITEM-290: Move production and staging from Cloud Run to Render Free

## Summary

The suspended Cloud Run services are taking the public site down. This slice moves production and staging to Render Free and replaces the GCP-only deploy/migrate steps with a GitHub Actions pipeline that applies migrations to the target database before triggering the Render deploy. A failed migration must fail the workflow and leave the previous revision serving. The pipeline and service settings live in the repository/reviewable configuration, with no secrets committed.

## Notes

- Render Free has no pre-deploy command; the migration is a GitHub Actions step, not a platform pre-deploy. The workflow disables Render auto-deploy so a push and the migration cannot race.
- The default Render `onrender.com` hostname is the simplest URL unless the owner provides a CNAME-capable DNS or accepts a different URL; DuckDNS only supports A/AAAA/TXT.
- The 10 s projector/dock polls keep the service awake during a service; the public site may cold-start otherwise. Production during services, staging cold-start accepted.
- The last release's migrations never ran (ITEM-279); this slice's acceptance includes a migration-before-deploy order and a failed-migration no-deploy check.
- The exact backup/restore step for schema rollback is a Plan decision; the previous Render revision is the default rollback target.
- Repo-reviewable implementation is in the worktree: the two deploy workflows and the cleanup schedule are added and YAML-parsed; the deploy workflows enforce migration-before-deploy and smoke; VERSION is `1.38.3` with the changelog entry. Live service creation/deploy/migration/negative/rollback/cleanup dry runs are blocked by the Render auth/API key/service IDs/GitHub Secrets and remain open.

## Acceptance sketch

- Production and staging each return 200 on `/` and `/api/songs/books/` after a clean deploy.
- A commit adding a migration reaches the service only after that migration is applied; a deliberately broken migration fails the workflow and triggers no deploy.
- The previous revision can be rolled back and passes the smoke test; schema changes use the recorded Neon backup/restore step.
- No secret is committed; the workflow uses GitHub Secrets and the Render service uses its own environment.
- The chosen URL serves the app; the old DuckDNS/Cloud Run URLs are handled by an explicit owner decision.

## Links

- Spec: [269 — Render Free hosting for production and staging](../../specs/269-render-hosting/spec.md)
- Related items: [ITEM-279 — A release deploys code whose migrations never ran](./ITEM-279-release-migrations-never-ran.md), [ITEM-268 — Cloud Run writes pass CSRF](./ITEM-268-cloudrun-csrf-origin.md)