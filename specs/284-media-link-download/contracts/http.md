# Contracts: Add a media file from a link

**Spec**: `specs/284-media-link-download/spec.md`

All interfaces below live on the loopback companion (`http://127.0.0.1:63174`), keep its existing gates — exact app origin allowlist, loopback Host, and the `X-GKPS-Media-Token` session write token on every POST — and move no bytes through Django.

## Interfaces exposed by this slice

| Interface | Kind | Defined in | Consumed by |
| --- | --- | --- | --- |
| `POST /v1/link-downloads/parse` `{url}` → `{service, name, declared_type, size, estimated, fits, detail}` | Companion HTTP endpoint | `multimedia/local_link_downloads.py`, `multimedia/local_media.py` (handler) | Media Library page modal (`static/web/media-library.js`) |
| `POST /v1/link-downloads` `{url}` → `{job_id}` | Companion HTTP endpoint | `multimedia/local_transfers.py`, `multimedia/local_media.py` (handler) | Media Library page modal |
| `GET /v1/transfers` rows gain `source_url` and `service` | Companion HTTP endpoint (existing) | `multimedia/local_transfers.py` (`list`) | Transfers dialog/rail (`static/web/media-handoff.js`) |
| `DELETE /v1/transfers/{id}` cancels a link job like any manual download | Companion HTTP endpoint (existing) | `multimedia/local_transfers.py` (`cancel`) | Transfers dialog |

## Parse response

- `service`: `Google Drive`, `YouTube`, or `Direct link`.
- `name`: declared filename (Drive/direct) or title-derived filename (YouTube); already sanitized to a plain filename.
- `declared_type`: the server-declared content type, or for YouTube the chosen format's container/codec label. Display only — never trusted for acceptance.
- `size`: declared bytes (Drive/direct) or the chosen combination's estimated bytes (YouTube); `null` when unknown.
- `estimated`: `true` for YouTube sizes, `false` otherwise; the modal prefixes such sizes with `≈`.
- `fits`: `false` only when a known size exceeds 200 MB (Begin disabled with the reason shown); `true` when the size fits or is unknown.
- `supported`: `true`/`false` when the declared type is known to be a library family or known-unsupported (Begin disabled for `false`, reason shown); `null` when the type is unknown (`application/octet-stream` or missing) — the signature check after download still decides.
- `detail` (YouTube only): `{title, duration_seconds, quality}` for the preview line; stream URLs are never included.

Errors are `{error}` with status 400 for: malformed or non-HTTPS URL, embedded credentials, a destination resolving to a non-public address, a Drive folder link, a YouTube extraction failure (including yt-dlp absent from the image), or no YouTube combination estimating ≤ 200 MB.

## Start response

`{job_id}` names the `transfers` row. Beginning a URL that already has an active link job returns that job's id instead of starting a second download. The job resolves its own fresh download/stream URLs server-side; the client supplies only the pasted URL.

## Not exposed

- YouTube stream URLs, ffmpeg/yt-dlp internals, and resolved redirect addresses stay inside the companion; the browser learns only the preview fields above and the transfer rows it already polls.
- No Django endpoint, model, or API change: `MediaIdentity` registration happens later, unchanged, when an operator attaches the imported file to an entry.
