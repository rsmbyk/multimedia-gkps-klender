---
id: ITEM-352
status: done
title: 'A media entry can be uploaded while the local library is unavailable'
type: fix
priority: P2
effort: M
created: 2026-12-29
updated: 2026-12-30
spec: specs/321-upload-progress-and-cancel
branch: feat/321-upload-progress-and-cancel
pr: 1031
issue: 1028
closed_at: 2026-12-30
closed_reason: merged into develop via #1031
bump: patch
release_version:
---

# ITEM-352: A media entry can be uploaded while the local library is unavailable

## Summary

When the local Media Library companion cannot be reached from the browser, the
New media dialog's Upload tab still takes a file and promises it "will be shared
online for seven days instead of copied to this computer", then saving refuses.
On this computer the refusal reads "Online sharing is not configured." — the
local Compose stack carries no R2 credentials. The dialog should tell the truth
before a file is chosen, and the configured fallback should work end to end.

## Notes

- Owner report (2026-12-29): "the media entry upload when the media library
  unavailable seems to no working".
- Reproduced against the develop Compose stack (127.0.0.1:63404) with the
  companion host aborted at the browser: the dialog shows "Local library
  unavailable … Upload a file instead — it will be shared online for seven
  days", then Save answers HTTP 503 `Online sharing is not configured.` — the
  designed refusal of spec 273 (`media-library/R8`) because
  `GKPS_R2_ACCOUNT_ID`, `GKPS_R2_BUCKET`, `GKPS_R2_ACCESS_KEY_ID` and
  `GKPS_R2_SECRET_ACCESS_KEY` are unset in the compose `web` container and no
  `.env` exists in the checkout.
- With `GKPS_R2_*` set, the browser PUTs directly to the private bucket with a
  presigned URL; spec 273's analysis (A2) records that this needs a bucket CORS
  rule for the origins in use, which nothing in the repo configures.
- The normal path (companion reachable) was checked on the same stack: inspect
  → import → save creates the entry and files the bytes.
- The companion is reachable on this computer again since 2026-12-29 (host NAT
  forward 63174 and the host-network proxy container `gkps-media-hostproxy`).

- Push 2026-12-30: PR #1031 opened as a draft on `develop` with `Refs #1028`; the card moves to `In review` with the PR number (C-BOARD-GIT).

## Acceptance sketch

- With the companion unreachable and online sharing not configured, the New
  media dialog says so before a file is chosen, promises nothing, and a save
  attempt is refused with the missing configuration named.
- With the companion unreachable and online sharing configured, the fallback
  uploads the file under its fingerprint, completes the handoff and saves the
  entry (R8 preserved).

## Links

- Spec: specs/321-upload-progress-and-cancel/spec.md
- Related items: —
