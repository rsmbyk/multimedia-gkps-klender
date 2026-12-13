# Contract: POST /media-library/cloud/<sha>/begin/ (as amended by spec 285)

Amends the spec 273 contract for the same endpoint. CSRF header (`X-CSRFToken`) and the
editors gate are unchanged. All responses are JSON.

**Request** — empty body (existing callers, e.g. spec 273's register-then-begin), or a
JSON body (`Content-Type: application/json`; other content types are treated as no-body)
with metadata when the caller knows the file:
`{"sha256": "<sha>", "size": <int>, "family": "<family>", "name": "<plain filename>"}` —
the same shape as `POST /editor/media/register/`. The URL's `<sha>` is authoritative; a
body `sha256` is overwritten with it.

**Processing** — editors gate → operation must be `begin` → if metadata is supplied,
validate and store/agree the identity (D1/D2) → issue the permission.

| Status | Body | When |
| --- | --- | --- |
| 200 | `{online: true, expires_at}` | a live share already exists (expiry not extended) |
| 200 | `{url, sha256, size, complete_url, completion_token}` | presigned one-hour PUT permission issued |
| 400 | `{error: "Invalid media metadata."}` | metadata body unparseable, not an object, or fails identity validation; nothing created |
| 403 | `{error: "Editing is restricted."}` | editors are login-gated and the caller is not staff |
| 404 | `{error: "This file is not registered on the server."}` | unknown sha and no metadata supplied |
| 404 | `{error: "Unknown operation."}` | `<operation>` is not `begin` |
| 405 | `{error: "Method not allowed."}` | non-POST |
| 409 | `{error: "Fingerprint metadata conflicts."}` | metadata size/family disagree with the stored identity |
| 503 | `{error: …}` | R2 unconfigured/unavailable (unchanged from spec 273) |

**Unchanged neighbours**: `POST /editor/media/register/` (same validation path now shared;
a reused identity's response names the stored filename), `POST …/<sha>/complete/`
(Bearer completion token, CSRF-exempt), `GET …/<sha>/download/`, `GET …/cloud/status/`,
`GET …/cloud/manifest/`.
