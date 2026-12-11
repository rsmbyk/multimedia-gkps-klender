# HTTP contracts consumed by the companion-free upload

All endpoints below already exist (specs 103/112); this slice documents the exact surface the browser path uses. No endpoint, payload, or status code changes.

## POST /editor/media/register/

Registers verified metadata; no bytes cross it. CSRF header required, editors only.

- **Request**: JSON `{sha256, size, family, name}`
- **200**: `{sha256, filename, family, size}` (the identity, existing or newly created)
- **400**: `{error}` invalid metadata (bad fingerprint, size outside 1–200 MB, path-bearing filename, unknown family)
- **409**: `{error}` the fingerprint is known with a different size or family

## POST /media-library/cloud/<sha>/begin/

Starts (or reports) the temporary online copy for a registered identity. CSRF header required, editors only; identity must already be registered (404 otherwise — the ordering guarantee of research D001).

- **200, already online**: `{online: true, expires_at}` — a live share exists; the caller skips the transfer.
- **200, transfer started**: `{url, sha256, size, complete_url, completion_token}` — `url` is a one-hour presigned PUT URL for the single object.
- **503**: `{error}` online sharing is not configured (`GKPS_R2_*` absent) — the browser surfaces this verbatim as the refusal cause (FR-008).

## PUT <presigned url>

Direct browser → R2 transfer. `Content-Type: application/octet-stream`, body = the whole file, no credentials header (the URL is the credential). Requires the bucket CORS rule of research D007.

- **200**: bytes stored; the browser then completes. Any other outcome (network, CORS, 4xx/5xx) aborts the save with the file retained in the dialog (FR-008).

## POST /media-library/cloud/<sha>/complete/

Confirms the stored object's size against the identity. Bearer auth with the `completion_token` from begin; CSRF-exempt by design (the token is the credential).

- **200**: `{online: true, expires_at}` — share is `available` for seven days.
- **409**: `{error}` no pending upload, wrong token, or the stored object has the wrong size — the browser refuses the save (FR-003/FR-008).

## Order and idempotency

`register → begin → PUT → complete → entry form submit`. Re-running the whole sequence for the same bytes is safe: register reuses the identity, begin either resumes a pending share with a fresh URL or reports already-online, and pending shares abandoned mid-sequence are reclaimed by the existing daily cleanup.
