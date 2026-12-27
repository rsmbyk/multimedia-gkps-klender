---
id: ITEM-337
status: done
title: 'Remove obsolete Render CI now that Railway auto-deploys'
type: chore
priority: P2
effort: S
created: 2026-12-25
updated: 2026-12-25
spec:
branch: chore/remove-render-ci
pr: 992
issue: 991
closed_at: 2026-12-25
closed_reason: merged into develop (PR #992)
bump: none
release_version: 1.53.0
---

# ITEM-337: Remove obsolete Render CI now that Railway auto-deploys

## Summary
Railway auto-deploys and runs migrations as a pre-deploy command, and the Railway cleanup schedule (`cleanup-media-library.yml`, daily `0 3 * * *`, Railway URLs + `CRON_SECRET_*`) is live. This removes the three Render workflow files (two deploy triggers and the onrender.com cleanup) that are now redundant/dead. No behaviour change, no version bump.

## Notes
- No spec: config/CI cleanup, no behaviour change, no version bump.
- The Railway cleanup is unchanged and remains the scheduled cleanup; the two Render deploy triggers are replaced by Railway auto-deploy + pre-deploy migrate.
- Historical specs 269/290, ADRs and ITEM-290/328 stay as record.
- The Vercel Git integration was disconnected separately (no repo files; no `vercel.json`).

## Acceptance sketch
- The three `render-*.yml` workflow files are absent.
- `cleanup-media-library.yml` (Railway, daily) is intact and valid YAML.
- YAML parses; no current workflow/doc claims Render as the deploy target (historical specs/items stay as record).
- The PR anchor check passes with #<issue> / ITEM-337.

## Links
- Spec: —
- Related: ITEM-290 (Render, done), ITEM-328 (remove Render→Railway, done)