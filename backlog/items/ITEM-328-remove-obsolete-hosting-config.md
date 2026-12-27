---
id: ITEM-328
status: done
title: 'Remove obsolete Vercel/Render deployment config and target cleanup at Railway'
type: chore
priority: P2
effort: S
created: 2026-12-16
updated: 2026-12-16
spec:
branch: chore/cleanup-obsolete-hosting
pr: 966
issue: 967
closed_at: 2026-12-16
closed_reason: merged into develop (PR #966)
bump: none
release_version: 1.52.0
---

# ITEM-328: Remove obsolete Vercel/Render deployment config and target cleanup at Railway

## Summary

Railway is the live platform for production and staging against Neon PostgreSQL. This removes the dead Vercel build/cron config, the two Render deploy workflows and the unused Cloud Run image, and replaces the Render cleanup schedule with one GitHub Actions schedule that calls the Railway cleanup endpoint. Current docs and stale comments name Railway.

## Notes

- No spec: internal config/docs cleanup, no behaviour change, no version bump.
- The cleanup workflow keeps the daily R2 cleanup; it does not deploy or migrate (Railway auto-deploys and pre-deploy migrates).
- Historical specs 251/269, ADRs, ITEM-268/290 and the Cloud Run CSRF regression stay as record.

## Acceptance sketch

- `vercel.json`, the two Render deploy workflows, `Dockerfile.cloudrun` and the old cleanup workflow are absent.
- `.github/workflows/cleanup-media-library.yml` is valid YAML, targets Railway, and uses the existing `CRON_SECRET_*` secrets.
- Current docs/comments name Railway; no current doc claims Vercel/Render.
- The PR anchor check passes with #967 / ITEM-328.

## Links

- Spec: —
- Related items: ITEM-290 (Render, done), ITEM-268 (Cloud Run, done)